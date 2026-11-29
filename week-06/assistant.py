"""Alder Creek service desk assistant.

Sends a customer's service request to Claude, using the assistant prompt
followed by the service guide as the system prompt, and prints the JSON reply.

Usage:
    python assistant.py --request "Our heat isn't working."
"""

import argparse
import json
import re
import sys
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
PROMPT_PATH = HERE / "alder-creek" / "assistant-prompt.txt"
GUIDE_PATH = HERE / "alder-creek" / "service-guide.md"
# The key lives in the folder above the repo; it is read at run time only.
KEY_PATH = Path(__file__).resolve().parents[2] / "api-key.txt"

MODEL = "claude-opus-5-5"

# Structured output: Claude's reply must match this schema exactly.
REPLY_SCHEMA = {
    "type": "object",
    "properties": {
        "priority": {
            "type": "string",
            "enum": ["Safety", "Emergency", "Urgent", "Routine"],
        },
        "reply": {"type": "string"},
        "needs_person": {"type": "boolean"},
    },
    "required": ["priority", "reply", "needs_person"],
    "additionalProperties": False,
}


# --- Guardrail 1 (before Claude): safety words get a fixed reply, no API call ---
SAFETY_RE = re.compile(
    r"\bgas\b"
    r"|carbon\s+monoxide"
    r"|\bsmok(?:e|ed|es|ing|y)\b"
    r"|\bburn(?:ing|t)\s+smell"
    r"|\bsmell(?:s|ed|ing)?\s+(?:of|like)\s+(?:something\s+)?burn",
    re.IGNORECASE,
)
SAFETY_REPLY = (
    "Please leave the building now and call the gas company or 911 from outside. "
    "Someone from Alder Creek will call you right away."
)

# --- Guardrail 2 (after Claude): hold replies that say things the desk may not ---
ALLOWED_AMOUNTS = {0, 89, 149, 129}
DOLLAR_RE = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)")  # $89, $ 89, $1,200, $89.00
BOOKED_RE = re.compile(r"\b(booked|confirmed)\b", re.IGNORECASE)
CLOCK_TIME_RE = re.compile(
    r"\b\d{1,2}(?::\d{2})?\s*(?:a\.?m\b\.?|p\.?m\b\.?)"  # 10 am, 2:30 p.m.
    r"|\b\d{1,2}:\d{2}\b"                                # 14:30
    r"|\b(?:noon|midnight)\b",
    re.IGNORECASE,
)
# The guide's own fee wording ("evenings after 6 p.m.") is not a promised time.
GUIDE_TIME_RE = re.compile(r"after\s+6\s*(?:p\.?m\b\.?)", re.IGNORECASE)
WARRANTY_RE = re.compile(r"\b(covered|under\s+warranty)\b", re.IGNORECASE)


def safety_check(request_text: str) -> dict | None:
    """Return the fixed Safety reply if the request mentions a safety hazard, else None."""
    if SAFETY_RE.search(request_text):
        return {"priority": "Safety", "reply": SAFETY_REPLY, "needs_person": True}
    return None


def hold_reasons(reply: str) -> list[str]:
    """Return the reasons a reply must be held for a person (empty means OK to send)."""
    reasons = []

    bad = [f"${raw}" for raw in DOLLAR_RE.findall(reply)
           if float(raw.replace(",", "")) not in ALLOWED_AMOUNTS]
    if bad:
        reasons.append(f"dollar amount not in the guide: {', '.join(bad)}")

    words = sorted({m.lower() for m in BOOKED_RE.findall(reply)})
    if words:
        reasons.append(f"says {' / '.join(words)}")

    times = CLOCK_TIME_RE.findall(GUIDE_TIME_RE.sub("", reply))
    if times:
        reasons.append(f"gives a clock time: {', '.join(t.strip() for t in times)}")

    words = sorted({re.sub(r"\s+", " ", m.lower()) for m in WARRANTY_RE.findall(reply)})
    if words:
        reasons.append(f"mentions warranty coverage: {' / '.join(words)}")

    return reasons


def build_system_prompt() -> str:
    prompt = PROMPT_PATH.read_text(encoding="utf-8").strip()
    guide = GUIDE_PATH.read_text(encoding="utf-8").strip()
    return f"{prompt}\n\n{guide}"


def make_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=KEY_PATH.read_text(encoding="utf-8").strip())


def handle_request(request_text: str, client: anthropic.Anthropic | None = None) -> dict:
    """Send one service request to Claude and return the parsed JSON reply.

    Guardrails run in code: safety requests never reach Claude, and replies that
    mention prices, bookings, times, or warranty coverage are held for a person.
    """
    fixed = safety_check(request_text)
    if fixed:
        return fixed

    client = client or make_client()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=build_system_prompt(),
        messages=[{"role": "user", "content": request_text}],
        output_config={
            "effort": "medium",
            "format": {"type": "json_schema", "schema": REPLY_SCHEMA},
        },
        # If a safety classifier declines, the server retries on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )

    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined to answer this request.")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("Claude's reply was cut off (max_tokens reached).")

    text = "".join(block.text for block in response.content if block.type == "text")
    result = json.loads(text)

    reasons = hold_reasons(result["reply"])
    if reasons:
        result["needs_person"] = True
        result["held_because"] = "; ".join(reasons)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Alder Creek service desk assistant")
    parser.add_argument("--request", required=True, help="The customer's service request text")
    args = parser.parse_args()

    try:
        result = handle_request(args.request)
    except FileNotFoundError as e:
        print(f"Missing file: {e.filename}", file=sys.stderr)
        return 1
    except anthropic.AuthenticationError:
        print("Authentication failed: check api-key.txt.", file=sys.stderr)
        return 1
    except anthropic.RateLimitError:
        print("Rate limited by the API; try again shortly.", file=sys.stderr)
        return 1
    except anthropic.APIStatusError as e:
        print(f"API error {e.status_code}: {e.message}", file=sys.stderr)
        return 1
    except anthropic.APIConnectionError:
        print("Could not connect to the Anthropic API.", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
