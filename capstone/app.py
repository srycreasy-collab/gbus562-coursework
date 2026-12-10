"""FISMA Scan Analyzer: a local web page for analyzing vulnerability scans with Claude.

Run:
    gbus562-coursework\\.venv\\Scripts\\python.exe capstone\\app.py
then open http://127.0.0.1:8562 (it opens automatically unless --no-browser is given).

The page uploads a Tenable CSV and picks a system (ESC or OHNO). This server parses and
cross-references the scan (scan_parser.py), saves it to scan-history/ so later scans
show trends (scan_history.py), and asks Claude for an analysis (analyzer.py). Each
completed analysis is also copied to runs/<system>_<scan>_<timestamp>.json. The chat
panel asks follow-up questions about the same scan. The server only listens on
127.0.0.1, and the API key never leaves it.

Endpoints (JSON):
    GET  /api/systems                  systems and how many scans each has stored
    GET  /api/history?system=X         stored scans for a system
    GET  /api/record?system=X&id=Y     one stored scan with its analysis and chat
    POST /api/analyze  {system, filename, csv}
    POST /api/reanalyze {system, id}   rerun the analysis of a stored scan
    POST /api/chat     {system, id, message}
    POST /api/chat/reset {system, id}
"""

from __future__ import annotations

import argparse
import json
import threading
import traceback
import webbrowser
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import analyzer
import doc_loader
import mcp_server
import scan_history
import scan_parser
import upload_guard

CAPSTONE_DIR = Path(__file__).resolve().parent
PAGE = CAPSTONE_DIR / "static" / "index.html"
RUNS_DIR = CAPSTONE_DIR / "runs"  # a copy of every completed analysis
MAX_UPLOAD = 30 * 1024 * 1024  # bytes

store = scan_history.HistoryStore()
locks: dict[str, threading.Lock] = {}  # one lock per stored scan, so two chat turns don't interleave
locks_guard = threading.Lock()


class RequestError(Exception):
    def __init__(self, message: str, status: HTTPStatus = HTTPStatus.BAD_REQUEST):
        super().__init__(message)
        self.status = status


def lock_for(system: str, record_id: str) -> threading.Lock:
    with locks_guard:
        return locks.setdefault(f"{system}/{record_id}", threading.Lock())


def require_system(value) -> str:
    if value not in doc_loader.SYSTEMS:
        raise RequestError(f"Choose a system: {', '.join(doc_loader.SYSTEMS)}.")
    return value


def load_record(system: str, record_id) -> dict:
    try:
        return store.load(system, str(record_id))
    except KeyError:
        raise RequestError("That scan isn't in the history (it may have been deleted).", HTTPStatus.NOT_FOUND)


def page_record(record: dict) -> dict:
    """What the page needs from a stored record: no thinking blocks, just the visible chat."""
    chat = []
    for message in record.get("chat", []):
        if isinstance(message["content"], str):
            text = message["content"]
        else:
            text = "".join(b.get("text", "") for b in message["content"] if b.get("type") == "text")
        if text:  # skip tool calls and tool results; only visible turns go to the page
            chat.append({"role": message["role"], "text": text})
    return {
        "id": record["id"],
        "system": record["system"],
        "scan": record["context"]["scan"] if record.get("context") else {"scan_name": record["scan_name"], "scan_date": record["scan_date"]},
        "coverage": (record.get("context") or {}).get("coverage"),
        "severity_counts": record["severity_counts"],
        "findings": [
            {k: f.get(k) for k in ("plugin_id", "name", "policy_severity", "cvss_v3", "host_count", "hosts", "more_hosts",
                                   "first_discovered", "days_open", "policy_deadline", "past_deadline",
                                   "exploit_available", "check_type", "poam_matches", "false_positive_hints", "trend")}
            for f in (record.get("context") or {}).get("findings", [])
        ],
        "history": (record.get("context") or {}).get("history"),
        "analysis": record.get("analysis"),
        "chat": chat,
    }


def save_run(system: str, record: dict) -> None:
    """Keep a copy of a completed analysis in runs/, one timestamped file per run."""
    now = datetime.now()
    path = RUNS_DIR / f"{system}_{record['id']}_{now:%Y%m%d-%H%M%S}.json"
    run = {
        "system": system,
        "model": analyzer.MODEL,
        "analyzed_at": now.isoformat(timespec="seconds"),
        "scan": record["context"]["scan"],
        "severity_counts": record["severity_counts"],
        "analysis": record["analysis"],
    }
    try:
        RUNS_DIR.mkdir(exist_ok=True)
        path.write_text(json.dumps(run, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  saved runs/{path.name}", flush=True)
    except OSError as error:  # the analysis is already stored in scan-history; don't fail the request
        print(f"  could not save runs/{path.name}: {error}", flush=True)


def run_analysis(system: str, record_id: str) -> dict:
    record = store.load(system, record_id)
    print(f"Analyzing {system} {record_id} ...", flush=True)
    analysis = analyzer.analyze(system, record["context"])
    record = store.update(system, record_id, analysis=analysis)
    save_run(system, record)
    return record


# --------------------------------------------------------------------------- handlers

def handle_analyze(body: dict) -> dict:
    system = require_system(body.get("system"))
    # Input guardrail: a non-CSV upload stops here. Nothing is parsed, stored, or sent to Claude.
    filename, text = body.get("filename"), body.get("csv")
    try:
        upload_guard.check_csv_upload(filename, text, body.get("content_type", ""))
    except upload_guard.UploadRejected as error:
        print(f"  upload rejected: {error}", flush=True)
        raise RequestError(str(error))
    filename = filename.strip()
    try:
        scan = scan_parser.enrich(scan_parser.parse_scan(text, filename), system)
    except scan_parser.ScanError as error:
        raise RequestError(str(error))

    expected = system.lower()
    names = " ".join(h["dns"].lower() + " " + h["host"] for h in scan["hosts"][:50]) + " " + scan["scan_name"].lower()
    if expected not in names:
        other = [s for s in doc_loader.SYSTEMS if s != system and s.lower() in names]
        if other:
            raise RequestError(f"This scan looks like it belongs to {other[0]}, not {system}. Check the system selection.")

    record_id = store.save_scan(system, scan)
    trends = store.trends(system, record_id)
    context = scan_parser.context_for_claude(scan, trends)
    store.update(system, record_id, context=context, analysis=None, chat=[])
    return page_record(run_analysis(system, record_id))


def handle_reanalyze(body: dict) -> dict:
    system = require_system(body.get("system"))
    load_record(system, body.get("id"))
    with lock_for(system, body["id"]):
        return page_record(run_analysis(system, body["id"]))


def handle_chat(body: dict) -> dict:
    system = require_system(body.get("system"))
    question = str(body.get("message") or "").strip()
    if not question:
        raise RequestError("Type a question first.")
    record = load_record(system, body.get("id"))
    with lock_for(system, record["id"]):
        record = store.load(system, record["id"])
        reply, history = analyzer.chat(system, record["context"], record.get("analysis"), record.get("chat", []), question)
        store.update(system, record["id"], chat=history)
    return {"reply": reply}


def handle_chat_reset(body: dict) -> dict:
    system = require_system(body.get("system"))
    record = load_record(system, body.get("id"))
    with lock_for(system, record["id"]):
        store.update(system, record["id"], chat=[])
    return {"ok": True}


POST_ROUTES = {
    "/api/analyze": handle_analyze,
    "/api/reanalyze": handle_reanalyze,
    "/api/chat": handle_chat,
    "/api/chat/reset": handle_chat_reset,
}


class Handler(BaseHTTPRequestHandler):
    server_version = "ScanAnalyzer/1.0"

    def log_message(self, fmt, *args):  # keep the console readable: requests only, no bodies
        print(f"{self.command} {self.path.split('?')[0]} -> {args[1] if len(args) > 1 else ''}", flush=True)

    def send_json(self, data, status=HTTPStatus.OK):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def guarded(self, action):
        try:
            self.send_json(action())
        except RequestError as error:
            self.send_json({"error": str(error)}, error.status)
        except analyzer.AnalyzerError as error:
            self.send_json({"error": str(error)}, HTTPStatus.BAD_GATEWAY)
        except doc_loader.DocError as error:
            self.send_json({"error": str(error)}, HTTPStatus.INTERNAL_SERVER_ERROR)
        except Exception:
            traceback.print_exc()
            self.send_json({"error": "Unexpected server error; see the terminal for details."}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_GET(self):
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path in ("/", "/index.html"):
            payload = PAGE.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        elif url.path == "/api/systems":
            self.guarded(lambda: {
                "model": analyzer.MODEL,
                "systems": [{"id": k, "name": v["name"], "stored_scans": len(store.listing(k))}
                            for k, v in doc_loader.SYSTEMS.items()],
            })
        elif url.path == "/api/history":
            self.guarded(lambda: {"scans": store.listing(require_system(query.get("system")))})
        elif url.path == "/api/record":
            self.guarded(lambda: page_record(load_record(require_system(query.get("system")), query.get("id"))))
        else:
            self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self):
        route = POST_ROUTES.get(urlparse(self.path).path)
        if route is None:
            self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_UPLOAD:
            self.send_json({"error": f"File too large (limit {MAX_UPLOAD // 1024 // 1024} MB)."}, HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            return

        def action():
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                raise RequestError("Request body was not valid JSON.")
            return route(body)

        self.guarded(action)


def main() -> int:
    parser = argparse.ArgumentParser(description="FISMA Scan Analyzer (local web app)")
    parser.add_argument("--port", type=int, default=8562)
    parser.add_argument("--no-browser", action="store_true", help="don't open the page automatically")
    parser.add_argument("--history-dir", type=Path, default=scan_history.DEFAULT_DIR,
                        help="where uploaded scans are stored (default: capstone/scan-history)")
    args = parser.parse_args()

    global store
    store = scan_history.HistoryStore(args.history_dir)
    mcp_server.store = store  # chat's lookup tools read the same stored scans

    print("Loading FISMA documents and policies ...", flush=True)
    for system in doc_loader.SYSTEMS:
        doc_loader.reference_text(system)
        doc_loader.inventory_hosts(system)
        doc_loader.poam_items(system)
        print(f"  {system}: {len(doc_loader.reference_text(system)):,} characters", flush=True)
    analyzer.client()  # fail early if the key file is missing

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}"
    print(f"Scan Analyzer running at {url}  (Ctrl+C to stop)", flush=True)
    if not args.no_browser:
        threading.Timer(1.0, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
