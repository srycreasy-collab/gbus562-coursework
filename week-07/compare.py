"""Compare Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 on the capstone Scan Analyzer assistant.

Every row of week-06/test-cases.csv (or the test-cases.csv.xlsx copy) is asked as a new
question in the assistant chat, the same call the web page makes, once per model. Each
reply is checked in code only, with the week-06 checks:
  - must_say: every phrase separated by | must appear in the reply;
  - expected elements code can verify against the scan (uncredentialed IPs, plugin IDs,
    host names). Expected elements that only a person can judge are not scored here;
    they are listed at the end of the run.

For each case one JSON line is appended to week-07/runs/compare.jsonl.

Cost uses week-07/prices.csv (or prices.csv.xlsx): input and output dollars per million
tokens. The assistant caches its ~150k-token reference documents, so cached input is
priced with Anthropic's standard multipliers on the input price: cache reads 0.1x,
1-hour cache writes 2x. Monthly cost = average cost per order x --orders-per-month.

Haiku 5.5 has a second rate card for prompts over 100K tokens ($0.50 / $2.50 per million,
5x the short-prompt rate), and the assistant's prompt is about 196K tokens. The prices
sheet may give that rate card in optional columns input_per_million_over_100k and
output_per_million_over_100k; if it doesn't, the Haiku rates below are used.

Haiku 5.5 has no server-side refusal fallback, so its requests are sent without one.

Usage:
    python week-07/compare.py
    python week-07/compare.py --orders-per-month 2500
    python week-07/compare.py --models claude-haiku-5-5
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "week-06"))

import eval_scan_assistant as ev  # noqa: E402  (also puts capstone/ on sys.path)
import analyzer  # noqa: E402

MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
NO_FALLBACK = {"claude-haiku-5-5"}   # no server-side refusal fallback on this model
LONG_PROMPT_TOKENS = 100_000
# Prompts over 100K tokens on Haiku 5.5 are billed at this rate card (Anthropic pricing).
DEFAULT_LONG_RATES = {"claude-haiku-5-5": {"input": 0.50, "output": 2.50}}
PRICES_CSV = HERE / "prices.csv"
PRICES_XLSX = HERE / "prices.csv.xlsx"
RUNS_FILE = HERE / "runs" / "compare.jsonl"
CACHE_READ_MULT = 0.1    # cache reads cost 10% of the input price
CACHE_WRITE_MULT = 2.0   # 1-hour cache writes cost 2x the input price (analyzer uses ttl "1h")


# ---------------------------------------------------------------- prices

def model_key(name: str) -> str:
    """'claude-opus-5.5' and 'claude-opus-5-5' name the same model."""
    return name.strip().lower().replace(".", "-")


def load_prices() -> dict[str, dict[str, float]]:
    if PRICES_CSV.exists():
        with PRICES_CSV.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    elif PRICES_XLSX.exists():
        import openpyxl
        sheet = openpyxl.load_workbook(PRICES_XLSX, read_only=True, data_only=True).active
        values = [["" if v is None else str(v) for v in row] for row in sheet.iter_rows(values_only=True)]
        header = [c.strip().lower() for c in values[0]]
        rows = [dict(zip(header, r)) for r in values[1:] if any(c.strip() for c in r)]
    else:
        raise SystemExit(f"No prices found: expected {PRICES_CSV.name} or {PRICES_XLSX.name} in {HERE}")
    prices = {}
    for r in rows:
        key = model_key(r["model"])
        price = {"input": float(r["input_per_million"]), "output": float(r["output_per_million"])}
        long_in, long_out = r.get("input_per_million_over_100k"), r.get("output_per_million_over_100k")
        if long_in and long_out:
            price["long"] = {"input": float(long_in), "output": float(long_out)}
        elif key in DEFAULT_LONG_RATES:
            price["long"] = DEFAULT_LONG_RATES[key]
            price["long_from_default"] = True
        prices[key] = price
    missing = [m for m in MODELS if m not in prices]
    if missing:
        raise SystemExit(f"{PRICES_XLSX.name}: no price row for {', '.join(missing)}")
    return prices


def prompt_tokens(record: dict) -> int:
    return record["input_tokens"] + record["cache_read_input_tokens"] + record["cache_creation_input_tokens"]


def cost_of(record: dict, price: dict) -> float:
    if "long" in price and prompt_tokens(record) > LONG_PROMPT_TOKENS:
        price = price["long"]
    per_input = price["input"] / 1_000_000
    return (
        record["input_tokens"] * per_input
        + record["cache_read_input_tokens"] * per_input * CACHE_READ_MULT
        + record["cache_creation_input_tokens"] * per_input * CACHE_WRITE_MULT
        + record["output_tokens"] * price["output"] / 1_000_000
    )


# ---------------------------------------------------------------- running a case

_last_message = None
_original_run = analyzer.run
_original_fallback = analyzer.FALLBACK


def _capturing_run(**request):
    """analyzer.run, but keep the final message so we can read its token usage."""
    global _last_message
    # analyzer.run prints a usage line; send it to stderr so stdout stays one line per case.
    with contextlib.redirect_stdout(sys.stderr):
        _last_message = _original_run(**request)
    return _last_message


analyzer.run = _capturing_run


def run_case(model: str, case: dict, scan_context: tuple, facts: dict) -> dict:
    global _last_message
    _last_message = None
    analyzer.MODEL = model
    analyzer.FALLBACK = {} if model in NO_FALLBACK else _original_fallback
    _, context, analysis = scan_context
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": model,
        "case_id": case["id"],
        "input": case["request"],
        "output": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
        "seconds": 0.0,
        "result": "FAIL",
        "reason": "",
    }
    start = time.perf_counter()
    try:
        reply, _ = analyzer.chat(ev.SYSTEM, context, analysis, [], case["request"])
    except Exception as error:  # an API error fails this case, not the whole run
        reply, failures, not_checked = "", [f"error: {type(error).__name__}: {error}"], []
    else:
        checks = ev.code_checks(case, reply, facts)
        failures, not_checked = checks["failures"], checks["needs_human"]
    record["seconds"] = round(time.perf_counter() - start, 2)

    if _last_message is not None:
        usage = _last_message.usage
        record["input_tokens"] = usage.input_tokens
        record["output_tokens"] = usage.output_tokens
        record["cache_read_input_tokens"] = usage.cache_read_input_tokens or 0
        record["cache_creation_input_tokens"] = usage.cache_creation_input_tokens or 0
        if _last_message.model != model:  # a refusal fallback answered instead
            record["served_by"] = _last_message.model
    record["output"] = reply
    record["result"] = "FAIL" if failures else "PASS"
    record["reason"] = "; ".join(failures)
    record["not_checked_by_code"] = not_checked
    return record


# ---------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description="Compare Claude models on the Scan Analyzer assistant")
    parser.add_argument("--orders-per-month", type=int, default=1000,
                        help="Assistant questions per month, for the monthly cost (default 1000)")
    parser.add_argument("--models", nargs="+", choices=MODELS, default=MODELS, metavar="MODEL",
                        help=f"Models to run (default all: {' '.join(MODELS)})")
    args = parser.parse_args()
    models = [m for m in MODELS if m in args.models]

    prices = load_prices()
    cases = ev.load_cases()
    print(f"Loading the OHNO scan context for {len(cases)} cases...", file=sys.stderr, flush=True)
    scan_context = ev.build_context()
    facts = ev.scan_facts(scan_context[0])
    RUNS_FILE.parent.mkdir(parents=True, exist_ok=True)

    results: dict[str, list[dict]] = {}
    for model in models:
        print(f"\n{model}", flush=True)
        results[model] = []
        for case in cases:
            print(f"  asking {case['id']}...", file=sys.stderr, flush=True)
            record = run_case(model, case, scan_context, facts)
            with RUNS_FILE.open("a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
            results[model].append(record)
            line = f"{record['case_id']} {record['result']}"
            if record["result"] == "FAIL":
                line += f": {record['reason']}"
            print(line, flush=True)

    # Summary table
    header = f"{'Model':<20} {'Passed':>8} {'Avg cost/order':>15} {'Avg seconds':>12} {'Monthly cost':>14}"
    print(f"\n{header}\n{'-' * len(header)}")
    for model in models:
        records = results[model]
        n = len(records)
        passed = sum(r["result"] == "PASS" for r in records)
        avg_cost = sum(cost_of(r, prices[model]) for r in records) / n
        avg_seconds = sum(r["seconds"] for r in records) / n
        monthly = avg_cost * args.orders_per_month
        print(f"{model:<20} {f'{passed}/{n}':>8} {f'${avg_cost:.4f}':>15} {avg_seconds:>12.1f} {f'${monthly:,.2f}':>14}")
    print(f"\nMonthly cost assumes {args.orders_per_month:,} orders (assistant questions) per month.")

    for model in models:
        if prices[model].get("long_from_default") and any(prompt_tokens(r) > LONG_PROMPT_TOKENS for r in results[model]):
            rate = prices[model]["long"]
            print(f"{model}: prompts over 100K tokens priced at ${rate['input']:g} / ${rate['output']:g} per million "
                  f"(long-prompt rate card; not in {PRICES_XLSX.name})")

    not_checked = sorted({e for rs in results.values() for r in rs for e in r["not_checked_by_code"]})
    if not_checked:
        print("Not scored (needs a person to judge): " + " | ".join(not_checked))
    print(f"Run log appended to {RUNS_FILE.relative_to(REPO)}", file=sys.stderr)

    total = sum(len(rs) for rs in results.values())
    return 0 if sum(r["result"] == "PASS" for rs in results.values() for r in rs) == total else 1


if __name__ == "__main__":
    sys.exit(main())
