"""Check the analyzer against the scenarios planted in the sample scans.

The scan generators in FISMA Docs/*/_generator/ document what each week contains: a
finding that reappears after a snapshot restore, a likely false positive in the
uncredentialed week, findings already on the POA&M, and so on. test-cases.csv turns
those into checks.

Two kinds of check:
  - code checks (trend, not_observable, poam_match, coverage:*) test scan_parser.py and
    scan_history.py. They are free and need no API key.
  - analysis checks (category, poam_reference, mentions:*) test Claude's analysis. Each
    scan with such checks is analyzed once (roughly $0.30-1.00 per scan).

For each case the history is rebuilt in a temporary folder from every sample scan of
that system dated on or before the case's scan, so trends match what the app would see
after uploading the weeks in order. The real scan-history/ folder is not touched.

Usage:
    python capstone/evaluate.py             # all checks
    python capstone/evaluate.py --no-ai     # code checks only
    python capstone/evaluate.py --save      # also write the report to runs/eval-N.txt
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import analyzer
import scan_history
import scan_parser

CAPSTONE_DIR = Path(__file__).resolve().parent
SCANS_DIR = CAPSTONE_DIR / "sample-scans"
CASES = CAPSTONE_DIR / "test-cases.csv"
RUNS_DIR = CAPSTONE_DIR / "runs"
AI_CHECKS = ("category", "poam_reference", "mentions:")


def is_ai(check: str) -> bool:
    return check.startswith(AI_CHECKS)


def build(system: str, scan_file: str) -> tuple[dict, dict]:
    """Store every sample scan up to scan_file in a temp history; return (scan, context)."""
    target = scan_parser.parse_scan((SCANS_DIR / scan_file).read_text(encoding="utf-8"), scan_file)
    store = scan_history.HistoryStore(Path(tempfile.mkdtemp(prefix="scan-eval-")))
    record_id = None
    for path in sorted(SCANS_DIR.glob(f"{system}_*.csv")):
        scan = scan_parser.enrich(scan_parser.parse_scan(path.read_text(encoding="utf-8"), path.name), system)
        if scan["scan_date"] > target["scan_date"]:
            continue
        saved = store.save_scan(system, scan)
        if path.name == scan_file:
            record_id, kept = saved, scan
    trends = store.trends(system, record_id)
    return kept, scan_parser.context_for_claude(kept, trends)


def check_case(case: dict, scan: dict, context: dict, analysis: dict | None) -> tuple[bool, str]:
    check, plugin, expected = case["check"], case["plugin_id"], case["expected"]
    finding = next((f for f in context["findings"] if f["plugin_id"] == plugin), None)

    if check == "trend":
        got = finding["trend"].get("status") if finding else "(finding not in scan)"
        return got == expected, f"trend = {got}"
    if check == "not_observable":
        blind = {r["plugin_id"]: r["hosts"] for r in context["history"].get("not_observable_this_scan", [])}
        hosts = blind.get(plugin, [])
        return expected in hosts, f"not observable on {hosts or 'no hosts'}"
    if check == "poam_match":
        ids = [m["poam_id"] for m in finding["poam_matches"] if m["strong"]] if finding else []
        return expected in ids, f"strong matches = {ids}"
    if check.startswith("coverage:"):
        values = context["coverage"].get(check.split(":", 1)[1], [])
        return expected in values, f"{len(values)} value(s): {values[:5]}"

    if analysis is None:
        return False, "no analysis"
    ai = next((f for f in analysis["findings"] if f["plugin_id"] == plugin), None)
    if check == "category":
        got = ai["category"] if ai else "(missing from analysis)"
        return got == expected, f"category = {got}"
    if check == "poam_reference":
        got = ai["poam_reference"] if ai else "(missing from analysis)"
        return expected in got, f"poam_reference = {got}"
    if check.startswith("mentions:"):
        items = analysis.get(check.split(":", 1)[1], [])
        hit = next((t for t in items if expected.lower() in t.lower()), None)
        return hit is not None, (hit[:140] + "...") if hit else f"none of {len(items)} item(s) mention it"
    return False, f"unknown check type {check!r}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the scan analyzer against the planted scenarios")
    parser.add_argument("--no-ai", action="store_true", help="run only the code checks (no API calls)")
    parser.add_argument("--save", action="store_true", help="write the report to runs/eval-N.txt")
    args = parser.parse_args()

    cases = list(csv.DictReader(CASES.open(encoding="utf-8")))
    if args.no_ai:
        cases = [c for c in cases if not is_ai(c["check"])]

    report = io.StringIO()

    def say(text=""):
        print(text, flush=True)
        report.write(text + "\n")

    built, analyses = {}, {}
    passed = 0
    for case in cases:
        key = (case["system"], case["scan_file"])
        if key not in built:
            built[key] = build(*key)
        scan, context = built[key]
        analysis = None
        if is_ai(case["check"]):
            if key not in analyses:
                say(f"-- analyzing {case['scan_file']} ...")
                log = io.StringIO()
                try:
                    with redirect_stdout(log):
                        analyses[key] = analyzer.analyze(case["system"], context)
                except analyzer.AnalyzerError as error:
                    analyses[key] = None
                    say(f"   analysis failed: {error}")
                say("   " + log.getvalue().strip())
            analysis = analyses[key]
        ok, detail = check_case(case, scan, context, analysis)
        passed += ok
        kind = "ai  " if is_ai(case["check"]) else "code"
        say(f"{'PASS' if ok else 'FAIL'} [{kind}] #{case['case_id']} {case['system']} {case['scan_file'][:22]} "
            f"{case['check']} {case['plugin_id']} -> expected {case['expected']!r}: {detail}")
    say()
    say(f"{passed}/{len(cases)} checks passed")

    if args.save:
        RUNS_DIR.mkdir(exist_ok=True)
        n = 1
        while (RUNS_DIR / f"eval-{n}.txt").exists():
            n += 1
        (RUNS_DIR / f"eval-{n}.txt").write_text(report.getvalue(), encoding="utf-8")
        print(f"Saved runs/eval-{n}.txt")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
