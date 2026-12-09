"""Append one line of JSON to runs/log.jsonl for every request that calls Claude.

Fields: timestamp, model, input, output, input_tokens, output_tokens, seconds.
Tokens and seconds are totals over every Claude call made for the request.
input_tokens counts all input the model read: uncached, cache reads, and cache writes.

analyzer.run() reports each call with record_call(); app.py wraps a request in track().
Each request runs in its own server thread, so the tracker is thread-local.
"""

from __future__ import annotations

import json
import threading
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parent / "runs" / "log.jsonl"

_local = threading.local()
_write_lock = threading.Lock()


class Tracker:
    def __init__(self, input_text: str):
        self.input = input_text
        self.output = ""
        self.models: list[str] = []
        self.input_tokens = 0
        self.output_tokens = 0
        self.seconds = 0.0
        self.calls = 0


def record_call(message, seconds: float) -> None:
    """Add one finished Claude call to the current request's totals (no-op outside track())."""
    tracker = getattr(_local, "tracker", None)
    if tracker is None:
        return
    usage = message.usage
    tracker.calls += 1
    if message.model not in tracker.models:
        tracker.models.append(message.model)
    tracker.input_tokens += (usage.input_tokens or 0) + (usage.cache_read_input_tokens or 0) \
        + (usage.cache_creation_input_tokens or 0)
    tracker.output_tokens += usage.output_tokens or 0
    tracker.seconds += seconds


@contextmanager
def track(input_text: str):
    """Wrap one request. Set tracker.output before leaving; the line is written even if the request fails."""
    tracker = Tracker(input_text)
    _local.tracker = tracker
    try:
        yield tracker
    finally:
        _local.tracker = None
        if tracker.calls:  # requests that never reached Claude cost nothing and aren't logged
            _write(tracker)


def _write(tracker: Tracker) -> None:
    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "model": ", ".join(tracker.models),
        "input": tracker.input,
        "output": tracker.output,
        "input_tokens": tracker.input_tokens,
        "output_tokens": tracker.output_tokens,
        "seconds": round(tracker.seconds, 2),
    }
    try:
        with _write_lock:
            LOG_PATH.parent.mkdir(exist_ok=True)
            with LOG_PATH.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as error:  # logging must never fail the request
        print(f"  could not write runs/log.jsonl: {error}", flush=True)
