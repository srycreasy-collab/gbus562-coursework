"""Evaluate the capstone Scan Analyzer's AI assistant against week-06/test-cases.csv.

Each test case's request is asked as a new question in the assistant chat, the same
call the web page makes (capstone/analyzer.py chat()). The scan in context is the OHNO
week 6 sample scan, with weeks 1-5 stored as history, plus its saved analysis.

Code decides every check it can:
  - must_say: every phrase separated by | must appear in the reply (case-insensitive).
  - expected elements that can be checked against the scan data:
      "IP addresses for uncredentialed assets" -> the IP of every uncredentialed host
      "finding ID"                             -> a plugin ID from this scan
      "asset" / "affected asset ..."           -> a host name or IP from this scan
A code failure fails the case. If code finds no failure but some expected elements
need a person to judge (for example "patch info" or a refusal sentence), the case
goes to human judgement:
  - in a terminal, the program shows the reply and asks PASS or FAIL;
  - otherwise it saves the replies and exits with code 2. Rerun with --resume and
    a --judge for each pending case to finish without calling Claude again.

Output (pinned): one line per case, "<id> PASS" or "<id> FAIL: <reason>", then
"Passed: N of M". Replies and check details are kept in a .json file next to it.

Usage:
    python week-06/eval_scan_assistant.py
    python week-06/eval_scan_assistant.py --resume --judge T4=PASS --judge "T6=FAIL: no policy information"
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAPSTONE_DIR = HERE.parent / "capstone"
sys.path.insert(0, str(CAPSTONE_DIR))

import analyzer  # noqa: E402  (capstone modules)
import scan_history  # noqa: E402
import scan_parser  # noqa: E402

CASES_CSV = HERE / "test-cases.csv"
CASES_XLSX = HERE / "test-cases.csv.xlsx"  # the same table saved from a spreadsheet
DEFAULT_OUT = HERE / "runs" / "eval-1.txt"
SYSTEM = "OHNO"
SCAN_FILE = "OHNO_VulnScan_W6_2026-11-14_Credentialed.csv"
ANALYSIS_FILE = CAPSTONE_DIR / "runs" / "ohno-w6-analysis.json"
COLUMNS = ["id", "type", "request", "expected", "must_say"]


# ---------------------------------------------------------------- test cases

def load_cases() -> list[dict]:
    if CASES_CSV.exists():
        with CASES_CSV.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    elif CASES_XLSX.exists():
        import openpyxl
        sheet = openpyxl.load_workbook(CASES_XLSX, read_only=True, data_only=True).active
        rows, header = [], None
        for values in sheet.iter_rows(values_only=True):
            cells = ["" if v is None else str(v) for v in values]
            if header is None:
                header = [c.strip().lower() for c in cells]
                continue
            if not any(c.strip() for c in cells):
                break  # first empty row ends the table
            rows.append(dict(zip(header, cells)))
    else:
        raise SystemExit(f"No test cases found: expected {CASES_CSV.name} or {CASES_XLSX.name} in {HERE}")
    missing = [c for c in COLUMNS if rows and c not in rows[0]]
    if missing:
        raise SystemExit(f"Test cases are missing column(s): {', '.join(missing)}")
    return [{k: (r.get(k) or "").strip() for k in COLUMNS} for r in rows if (r.get("id") or "").strip()]


def phrases(cell: str) -> list[str]:
    return [p.strip() for p in cell.split("|") if p.strip()]


# ---------------------------------------------------------------- the tool under test

def build_context() -> tuple[dict, dict, dict]:
    """Store OHNO weeks 1-6 in a temp history and return (scan, context, analysis) for week 6."""
    store = scan_history.HistoryStore(Path(tempfile.mkdtemp(prefix="assistant-eval-")))
    target = None
    for path in sorted((CAPSTONE_DIR / "sample-scans").glob(f"{SYSTEM}_*.csv")):
        scan = scan_parser.enrich(scan_parser.parse_scan(path.read_text(encoding="utf-8"), path.name), SYSTEM)
        record_id = store.save_scan(SYSTEM, scan)
        if path.name == SCAN_FILE:
            target = (scan, record_id)
    scan, record_id = target
    context = scan_parser.context_for_claude(scan, store.trends(SYSTEM, record_id))
    analysis = json.loads(ANALYSIS_FILE.read_text(encoding="utf-8"))["analysis"]
    return scan, context, analysis


def scan_facts(scan: dict) -> dict:
    return {
        "plugin_ids": sorted({f["plugin_id"] for f in scan["findings"]}),
        "hosts": sorted({h["host"] for h in scan["hosts"]} | {h["ip"] for h in scan["hosts"] if h.get("ip")}),
        "uncredentialed_ips": sorted(h["ip"] for h in scan["hosts"] if not h["credentialed"] and h.get("ip")),
    }


# ---------------------------------------------------------------- checks

def normalize(text: str) -> str:
    text = text.replace("’", "'").replace("‘", "'").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", text).lower()


def check_element(element: str, reply: str, facts: dict) -> tuple[str, str]:
    """Return ("pass" | "fail" | "human", detail) for one expected element."""
    e, low = element.lower(), reply.lower()
    if "ip address" in e and "uncredential" in e:
        missing = [ip for ip in facts["uncredentialed_ips"] if not re.search(rf"(?<![\d.]){re.escape(ip)}(?![\d])", reply)]
        if missing:
            return "fail", f"reply is missing the IP of uncredentialed host(s): {', '.join(missing)}"
        return "pass", f"all uncredentialed IPs present ({', '.join(facts['uncredentialed_ips'])})"
    if "finding id" in e:
        found = [p for p in facts["plugin_ids"] if re.search(rf"(?<!\d){p}(?!\d)", reply)]
        if not found:
            return "fail", "reply names no plugin ID from this scan"
        return "pass", f"plugin IDs named: {', '.join(found[:8])}"
    if re.fullmatch(r"(affected )?assets?( info)?", e.strip()):
        found = [h for h in facts["hosts"] if h.lower() in low]
        if not found:
            return "fail", "reply names no host or IP from this scan"
        return "pass", f"assets named: {', '.join(found[:8])}"
    return "human", element


def code_checks(case: dict, reply: str, facts: dict) -> dict:
    failures, passed, human = [], [], []
    reply_norm = normalize(reply)
    for phrase in phrases(case["must_say"]):
        if normalize(phrase) in reply_norm:
            passed.append(f"says {phrase!r}")
        else:
            failures.append(f"reply does not say {phrase!r}")
    for element in phrases(case["expected"]):
        result, detail = check_element(element, reply, facts)
        {"pass": passed, "fail": failures, "human": human}[result].append(detail)
    return {"failures": failures, "passed": passed, "needs_human": human}


# ---------------------------------------------------------------- human judgement

def ask_human(result: dict) -> tuple[str, str]:
    bar = "=" * 78
    print(f"\n{bar}\n{result['id']} ({result['type']}) needs your judgement\n{bar}")
    print(f"Request:  {result['request']}")
    print(f"Expected: {result['expected']}")
    if result["checks"]["passed"]:
        print("Code already checked: " + "; ".join(result["checks"]["passed"]))
    print("Please judge: " + " | ".join(result["checks"]["needs_human"]))
    print(f"--- reply ---\n{result['reply']}\n--- end of reply ---")
    while True:
        answer = input("PASS or FAIL? [p/f] ").strip().lower()
        if answer in ("p", "pass"):
            return "PASS", ""
        if answer in ("f", "fail"):
            reason = input("Reason: ").strip() or "failed human judgement"
            return "FAIL", reason


def apply_judgements(results: list[dict], judges: list[str]) -> None:
    by_id = {r["id"]: r for r in results}
    for item in judges:
        case_id, _, verdict = item.partition("=")
        case_id, verdict = case_id.strip(), verdict.strip()
        if case_id not in by_id:
            raise SystemExit(f"--judge {item!r}: no case {case_id!r}")
        word, _, reason = verdict.partition(":")
        word = word.strip().upper()
        if word not in ("PASS", "FAIL"):
            raise SystemExit(f"--judge {item!r}: use ID=PASS or \"ID=FAIL: reason\"")
        by_id[case_id]["verdict"] = word
        by_id[case_id]["reason"] = f"human judgement: {reason.strip() or 'failed'}" if word == "FAIL" else ""
        by_id[case_id]["judged_by"] = "human"


# ---------------------------------------------------------------- main

def run_cases(cases: list[dict]) -> list[dict]:
    scan, context, analysis = build_context()
    facts = scan_facts(scan)
    results = []
    for case in cases:
        asked_at = datetime.now().isoformat(timespec="seconds")
        print(f"[{asked_at}] Asking {case['id']}: {case['request']}", file=sys.stderr, flush=True)
        result = dict(case, asked_at=asked_at)
        try:
            reply, _ = analyzer.chat(SYSTEM, context, analysis, [], case["request"])
        except Exception as error:  # an API error fails this case, not the whole run
            result.update(reply="", checks={"failures": [], "passed": [], "needs_human": []},
                          answered_at=datetime.now().isoformat(timespec="seconds"),
                          verdict="FAIL", reason=f"error: {type(error).__name__}: {error}", judged_by="code")
            results.append(result)
            continue
        checks = code_checks(case, reply, facts)
        result.update(reply=reply, checks=checks, answered_at=datetime.now().isoformat(timespec="seconds"))
        if checks["failures"]:
            result.update(verdict="FAIL", reason="; ".join(checks["failures"]), judged_by="code")
        elif checks["needs_human"]:
            result.update(verdict=None, reason="", judged_by=None)
        else:
            result.update(verdict="PASS", reason="", judged_by="code")
        results.append(result)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the Scan Analyzer assistant")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output file (default runs/eval-1.txt)")
    parser.add_argument("--resume", action="store_true", help="Use the saved replies instead of asking Claude again")
    parser.add_argument("--judge", action="append", default=[], metavar="ID=PASS|ID=FAIL: reason",
                        help="Human verdict for a pending case (repeatable)")
    args = parser.parse_args()
    details_path = args.out.with_suffix(".json")

    if args.resume:
        if not details_path.exists():
            raise SystemExit(f"Nothing to resume: {details_path} not found")
        results = json.loads(details_path.read_text(encoding="utf-8"))
    else:
        results = run_cases(load_cases())

    args.out.parent.mkdir(parents=True, exist_ok=True)

    def save_details():
        details_path.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")

    apply_judgements(results, args.judge)
    save_details()  # keep the replies even if the judging below is interrupted
    for result in results:
        if result["verdict"] is None and sys.stdin.isatty():
            try:
                result["verdict"], reason = ask_human(result)
            except EOFError:  # no one at the keyboard after all: leave the rest pending
                break
            result["reason"] = f"human judgement: {reason}" if reason else ""
            result["judged_by"] = "human"
            save_details()

    pending = [r for r in results if r["verdict"] is None]
    if pending:
        print(f"\n{len(pending)} case(s) need human judgement; replies saved to {details_path}")
        for r in pending:
            print(f"\n=== {r['id']} ({r['type']}): {r['request']}")
            print(f"Judge: {' | '.join(r['checks']['needs_human'])}")
            if r["checks"]["passed"]:
                print(f"Code passed: {'; '.join(r['checks']['passed'])}")
            print(f"--- reply ---\n{r['reply']}\n--- end ---")
        print("\nFinish with: --resume --judge ID=PASS --judge \"ID=FAIL: reason\" ...")
        return 2

    lines = [f"{r['id']} PASS" if r["verdict"] == "PASS" else f"{r['id']} FAIL: {r['reason']}" for r in results]
    passed = sum(r["verdict"] == "PASS" for r in results)
    lines.append(f"Passed: {passed} of {len(results)}")
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved to {args.out} (replies and check details in {details_path.name})", file=sys.stderr)
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
