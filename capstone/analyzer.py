"""The two Claude calls: analyze a scan, and answer chat questions about it.

Both calls start with the same system block: the policies plus the chosen system's ATO
package (about 150k tokens), marked for prompt caching with a 1-hour lifetime, so repeat
requests read the documents from the cache instead of paying for them again.

The analysis asks for structured JSON output, and that format is part of the cached
prefix. The analysis and the chat therefore keep separate cache entries: each is written
once per system per hour of use (about $0.65 on Sonnet 5.5), and every later analysis or chat turn for
that system reads it (a few cents).

The API key is read from api-key.txt in the folder above the repository. It is only
passed to the Anthropic client and never logged or sent to the browser.
"""

from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

import anthropic

import doc_loader
import mcp_server
import request_log

CAPSTONE_DIR = Path(__file__).resolve().parent
KEY_PATH = CAPSTONE_DIR.parents[1] / "api-key.txt"
PROMPTS_DIR = CAPSTONE_DIR / "prompts"

MODEL = "claude-sonnet-5-5"
ANALYSIS_EFFORT = "high"   # thorough cross-referencing; an analysis takes a few minutes
CHAT_EFFORT = "medium"     # quicker answers (effort does not affect the cached documents)
MAX_TOOL_ROUNDS = 8        # most tool-use turns in one chat answer
CACHE = {"type": "ephemeral", "ttl": "1h"}
# If a safety classifier declines (security content can trip one), the server retries on a fallback model.
FALLBACK = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

CATEGORIES = ["critical", "remediate", "likely_false_positive", "accepted_risk"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
POAM_ACTIONS = ["create", "update", "close", "reopen"]

ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "priority_order": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"plugin_id": {"type": "string"}, "reason": {"type": "string"}},
                "required": ["plugin_id", "reason"],
                "additionalProperties": False,
            },
        },
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "plugin_id": {"type": "string"},
                    "name": {"type": "string"},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "priority": {"type": "string", "enum": PRIORITIES},
                    "assessment": {"type": "string"},
                    "remediation_steps": {"type": "array", "items": {"type": "string"}},
                    "mitigating_controls": {"type": "string"},
                    "control_gaps": {"type": "string"},
                    "owner": {"type": "string"},
                    "poam_reference": {"type": "string"},
                },
                "required": ["plugin_id", "name", "category", "priority", "assessment",
                             "remediation_steps", "mitigating_controls", "control_gaps",
                             "owner", "poam_reference"],
                "additionalProperties": False,
            },
        },
        "scan_quality_notes": {"type": "array", "items": {"type": "string"}},
        "poam_actions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": POAM_ACTIONS},
                    "poam_id": {"type": "string"},
                    "plugin_id": {"type": "string"},
                    "details": {"type": "string"},
                },
                "required": ["action", "poam_id", "plugin_id", "details"],
                "additionalProperties": False,
            },
        },
        "trend_observations": {"type": "array", "items": {"type": "string"}},
        "document_discrepancies": {"type": "array", "items": {"type": "string"}},
        "other_recommendations": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["summary", "priority_order", "findings", "scan_quality_notes", "poam_actions",
                 "trend_observations", "document_discrepancies", "other_recommendations"],
    "additionalProperties": False,
}


class AnalyzerError(Exception):
    """A Claude call failed; the message is safe to show the user."""


_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        if not KEY_PATH.exists():
            raise AnalyzerError(f"API key file not found. Expected {KEY_PATH.name} in {KEY_PATH.parent}.")
        key = KEY_PATH.read_text(encoding="utf-8-sig").strip()
        if not key:
            raise AnalyzerError(f"{KEY_PATH.name} is empty.")
        _client = anthropic.Anthropic(api_key=key)
    return _client


def read_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8").strip()


def reference_block(system: str) -> dict:
    return {"type": "text", "text": doc_loader.reference_text(system), "cache_control": CACHE}


def dumps(data) -> str:
    return json.dumps(data, indent=1, ensure_ascii=False)


def run(**request):
    """Stream one request and return the final message, turning API errors into AnalyzerError."""
    started = time.perf_counter()
    try:
        with client().beta.messages.stream(model=MODEL, **FALLBACK, **request) as stream:
            message = stream.get_final_message()
        request_log.record_call(message, time.perf_counter() - started)
    except anthropic.AuthenticationError:
        raise AnalyzerError("Claude rejected the API key. Check api-key.txt.")
    except anthropic.PermissionDeniedError:
        raise AnalyzerError(f"This API key doesn't have access to {MODEL}.")
    except anthropic.NotFoundError:
        raise AnalyzerError(f"Claude couldn't find the model {MODEL}.")
    except anthropic.RateLimitError:
        raise AnalyzerError("Claude's rate limit was reached. Wait a minute and try again.")
    except anthropic.APIStatusError as error:
        raise AnalyzerError(f"Claude returned an error ({error.status_code}): {error.message}")
    except anthropic.APIConnectionError:
        raise AnalyzerError("Couldn't reach Claude. Check your internet connection.")

    if message.stop_reason == "refusal":
        raise AnalyzerError("Claude declined to answer this request.")
    if message.stop_reason == "max_tokens":
        raise AnalyzerError("Claude's reply was cut off (max_tokens reached).")
    usage = message.usage
    print(f"  [{message.model}] input {usage.input_tokens:,} | cache read {usage.cache_read_input_tokens or 0:,}"
          f" | cache write {usage.cache_creation_input_tokens or 0:,} | output {usage.output_tokens:,}", flush=True)
    return message


def text_of(message) -> str:
    return "".join(block.text for block in message.content if block.type == "text").strip()


_tool_server = None
_tool_defs: list[dict] | None = None


def tool_server():
    """The read-only MCP server (mcp_server.py), used in-process: same tools, no subprocess."""
    global _tool_server, _tool_defs
    if _tool_server is None:
        _tool_server = mcp_server.build_server()
        listed = asyncio.run(_tool_server.list_tools())
        _tool_defs = [{"name": t.name, "description": t.description, "input_schema": t.input_schema} for t in listed]
    return _tool_server


def tool_definitions() -> list[dict]:
    tool_server()
    return _tool_defs


def run_tool(name: str, arguments: dict) -> tuple[str, bool]:
    """Run one MCP tool. Returns (text, is_error); a tool failure goes back to Claude, not the user."""
    try:
        result = asyncio.run(tool_server().call_tool(name, arguments))
    except Exception as error:  # bad arguments, unknown system, unknown tool ...
        return f"Tool error: {error}", True
    text = "".join(getattr(block, "text", "") for block in result.content)
    return text, bool(getattr(result, "is_error", False))


def analyze(system: str, context: dict) -> dict:
    """Return the structured analysis of one scan (see ANALYSIS_SCHEMA)."""
    scan_name = (context.get("scan") or {}).get("scan_name", "")
    with request_log.track(f"Analyze {system} scan {scan_name}") as tracked:
        message = run(
            max_tokens=64000,
            system=[reference_block(system), {"type": "text", "text": read_prompt("analyst.txt")}],
            messages=[{
                "role": "user",
                "content": f"<scan_context>\n{dumps(context)}\n</scan_context>\n\nAnalyze this scan.",
            }],
            output_config={"effort": ANALYSIS_EFFORT, "format": {"type": "json_schema", "schema": ANALYSIS_SCHEMA}},
        )
        tracked.output = text_of(message)
        try:
            return json.loads(tracked.output)
        except json.JSONDecodeError as error:
            raise AnalyzerError(f"Claude's analysis was not valid JSON ({error}).")


def chat(system: str, context: dict, analysis: dict | None, history: list[dict], question: str) -> tuple[str, list[dict]]:
    """Answer one question. Returns the reply text and the updated history.

    history keeps each assistant turn's full content (including thinking blocks), because
    those must be sent back unchanged on later turns.
    """
    scan_block = (
        f"<scan_context>\n{dumps(context)}\n</scan_context>\n\n"
        f"<analysis_shown_to_user>\n{dumps(analysis) if analysis else 'No analysis has been run yet.'}\n</analysis_shown_to_user>"
    )
    messages = history + [{"role": "user", "content": question}]
    system_blocks = [
        reference_block(system),
        {"type": "text", "text": read_prompt("assistant.txt")},
        {"type": "text", "text": scan_block, "cache_control": CACHE},
    ]
    with request_log.track(question) as tracked:
        for _ in range(MAX_TOOL_ROUNDS + 1):
            # Cache breakpoint on the newest message, so the next call reuses the conversation so far.
            request_messages = [dict(m) for m in messages]
            last = request_messages[-1]
            blocks = [{"type": "text", "text": last["content"]}] if isinstance(last["content"], str)                 else [dict(b) for b in last["content"]]
            blocks[-1]["cache_control"] = CACHE
            request_messages[-1] = {"role": last["role"], "content": blocks}
            message = run(
                max_tokens=16000,
                system=system_blocks,
                messages=request_messages,
                tools=tool_definitions(),
                output_config={"effort": CHAT_EFFORT},
            )
            # Stored unchanged (thinking blocks included), as the API requires on later turns.
            content = [block.model_dump(mode="json", exclude_none=True) for block in message.content]
            messages = messages + [{"role": "assistant", "content": content}]
            if message.stop_reason != "tool_use":
                break
            results = []
            for block in message.content:
                if block.type == "tool_use":
                    text, is_error = run_tool(block.name, block.input)
                    print(f"  tool {block.name}({json.dumps(block.input, ensure_ascii=False)})"
                          f"{' -> error' if is_error else ''}", flush=True)
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": text,
                                    **({"is_error": True} if is_error else {})})
            messages = messages + [{"role": "user", "content": results}]
        else:
            raise AnalyzerError("Claude kept calling tools without answering. Try rephrasing the question.")
        tracked.output = text_of(message)
    return tracked.output, messages
