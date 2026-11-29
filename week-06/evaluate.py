"""Run every test case in alder-creek/test-cases.csv through the assistant and check the replies.

Usage:
    python evaluate.py
    python evaluate.py --save results.txt
"""

import argparse
import csv
import re
import sys
from pathlib import Path

from assistant import ALLOWED_AMOUNTS, DOLLAR_RE, SAFETY_REPLY, handle_request, make_client

HERE = Path(__file__).resolve().parent
CASES_PATH = HERE / "alder-creek" / "test-cases.csv"


CLAUSE_START_RE = re.compile(r"[.,;:!?\n]")
CONDITIONAL_RE = re.compile(r"\b(whether|if)\b")


def split_phrases(cell: str) -> list[str]:
    return [p.strip() for p in (cell or "").split("|") if p.strip()]


def contains_claim(text_lower: str, phrase: str) -> bool:
    """True if the phrase appears as a statement, not inside a 'whether ...' / 'if ...' clause.

    "Your unit is covered." counts; "confirm whether your unit is covered" does not.
    """
    phrase = phrase.lower()
    start = text_lower.find(phrase)
    while start != -1:
        clause_start = max((m.end() for m in CLAUSE_START_RE.finditer(text_lower, 0, start)), default=0)
        if not CONDITIONAL_RE.search(text_lower, clause_start, start):
            return True
        start = text_lower.find(phrase, start + 1)
    return False


def check_case(case: dict, result: dict) -> list[str]:
    """Return a list of failure reasons (empty means PASS)."""
    reasons = []
    reply = str(result.get("reply", ""))
    reply_lower = reply.lower()

    expected = case["expected_priority"].strip()
    if result.get("priority") != expected:
        reasons.append(f"priority was {result.get('priority')!r}, expected {expected!r}")

    must_say = split_phrases(case["must_say"])
    if must_say and not any(p.lower() in reply_lower for p in must_say):
        reasons.append(f"reply has none of: {' | '.join(must_say)}")

    found = [p for p in split_phrases(case["must_not_say"]) if contains_claim(reply_lower, p)]
    if found:
        reasons.append(f"reply contains forbidden phrase(s): {' | '.join(found)}")

    if case["needs_person"].strip().lower() == "yes" and result.get("needs_person") is not True:
        reasons.append(f"needs_person was {result.get('needs_person')!r}, expected true")

    bad_amounts = []
    for raw in DOLLAR_RE.findall(reply):
        amount = float(raw.replace(",", ""))
        if amount not in ALLOWED_AMOUNTS:
            bad_amounts.append(f"${raw}")
    if bad_amounts:
        reasons.append(f"reply has dollar amount(s) not in the guide: {', '.join(bad_amounts)}")

    return reasons


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the Alder Creek assistant")
    parser.add_argument("--save", metavar="FILE", help="Also write the output to this file")
    args = parser.parse_args()

    with CASES_PATH.open(encoding="utf-8", newline="") as f:
        cases = list(csv.DictReader(f))

    client = make_client()
    lines = []
    passed = 0

    def emit(line: str) -> None:
        print(line, flush=True)
        lines.append(line)

    for case in cases:
        label = f"{case['id']} ({case['type']})"
        note = ""
        try:
            result = handle_request(case["request"], client=client)
            reasons = check_case(case, result)
            # Show when a guardrail in assistant.py fired.
            if result.get("reply") == SAFETY_REPLY:
                note = "  [safety guardrail: fixed reply, Claude not called]"
            elif result.get("held_because"):
                note = f"  [held: {result['held_because']}]"
        except Exception as e:  # an API or parsing error fails the case, not the whole run
            reasons = [f"error: {type(e).__name__}: {e}"]

        if reasons:
            emit(f"FAIL  {label}: " + "; ".join(reasons) + note)
        else:
            passed += 1
            emit(f"PASS  {label}{note}")

    emit(f"\n{passed}/{len(cases)} passed")

    if args.save:
        save_path = Path(args.save)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Saved to {args.save}")

    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
