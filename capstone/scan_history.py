"""Keep every uploaded scan so later analyses can see trends.

Each scan is saved as one JSON file under scan-history/<SYSTEM>/. The file holds a
compact copy of the scan (which plugin was found on which host, and which hosts were
credentialed), plus the analysis and chat once they exist. Uploading the same scan
again (same scan name and date) replaces the earlier copy.

trends() compares a scan with the stored scans dated before it. It knows that a local
(credentialed) check cannot be seen in an uncredentialed scan, so a finding that
"disappears" in such a scan is reported as not observable, not as fixed.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parent / "scan-history"


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-")[:80] or "scan"


def observable(check_type: str, scan: dict, host: str) -> bool:
    """Could this scan have seen a finding of this check type on this host?"""
    if host not in scan["hosts"]:
        return False
    if check_type == "local":
        return host in scan["credentialed_hosts"]
    return True


class HistoryStore:
    def __init__(self, base_dir: Path = DEFAULT_DIR):
        self.base_dir = Path(base_dir)

    def folder(self, system: str) -> Path:
        path = self.base_dir / system
        path.mkdir(parents=True, exist_ok=True)
        return path

    def path(self, system: str, record_id: str) -> Path:
        if not re.fullmatch(r"[A-Za-z0-9._-]+", record_id or ""):
            raise KeyError(record_id)
        return self.folder(system) / f"{record_id}.json"

    # ------------------------------------------------------------------ save / load

    def save_scan(self, system: str, scan: dict) -> str:
        record_id = f"{scan['scan_date']}_{slug(scan['scan_name'])}"
        record = {
            "id": record_id,
            "system": system,
            "filename": scan["filename"],
            "uploaded_at": dt.datetime.now().isoformat(timespec="seconds"),
            "scan_name": scan["scan_name"],
            "scan_date": scan["scan_date"],
            "credentialed": scan["credentialed"],
            "hosts": sorted(h["host"] for h in scan["hosts"]),
            "credentialed_hosts": sorted(h["host"] for h in scan["hosts"] if h["credentialed"]),
            "severity_counts": scan.get("severity_counts", {}),
            "findings": [
                {
                    "plugin_id": f["plugin_id"],
                    "name": f["name"],
                    "severity": f["policy_severity"],
                    "check_type": f["check_type"],
                    "hosts": sorted({h["host"] for h in f["hosts"]}),
                }
                for f in scan["findings"]
            ],
            "context": None,
            "analysis": None,
            "chat": [],
        }
        self.write(system, record)
        return record_id

    def write(self, system: str, record: dict) -> None:
        path = self.path(system, record["id"])
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(record, indent=1), encoding="utf-8")
        tmp.replace(path)

    def load(self, system: str, record_id: str) -> dict:
        path = self.path(system, record_id)
        if not path.exists():
            raise KeyError(record_id)
        return json.loads(path.read_text(encoding="utf-8"))

    def update(self, system: str, record_id: str, **fields) -> dict:
        record = self.load(system, record_id)
        record.update(fields)
        self.write(system, record)
        return record

    def all(self, system: str) -> list[dict]:
        records = [json.loads(p.read_text(encoding="utf-8")) for p in self.folder(system).glob("*.json")]
        return sorted(records, key=lambda r: (r["scan_date"], r["id"]))

    def listing(self, system: str) -> list[dict]:
        return [
            {
                "id": r["id"],
                "scan_name": r["scan_name"],
                "scan_date": r["scan_date"],
                "credentialed": r["credentialed"],
                "severity_counts": r["severity_counts"],
                "analyzed": r["analysis"] is not None,
            }
            for r in self.all(system)
        ]

    # ------------------------------------------------------------------ trends

    def trends(self, system: str, record_id: str) -> dict:
        records = self.all(system)
        current = next(r for r in records if r["id"] == record_id)
        prior = [r for r in records if r["scan_date"] < current["scan_date"]]
        timeline = [
            {
                "scan_date": r["scan_date"],
                "scan_name": r["scan_name"],
                "credentialed": r["credentialed"],
                "hosts_scanned": len(r["hosts"]),
                "hosts_credentialed": len(r["credentialed_hosts"]),
                "severity_counts": r["severity_counts"],
                # "plugin severity xN hosts" for each finding in that scan
                "findings": [f"{f['plugin_id']} {f['severity']} x{len(f['hosts'])}" for f in r["findings"]],
            }
            for r in prior + [current]
        ]
        if not prior:
            return {
                "prior_scans": 0,
                "note": "No earlier scans of this system are stored, so there are no trends yet.",
                "timeline": timeline,
                "by_plugin": {},
                "resolved_since_last_scan": [],
                "not_observable_this_scan": [],
            }

        def found(record, plugin, host):
            return any(f["plugin_id"] == plugin and host in f["hosts"] for f in record["findings"])

        check_types = {}
        for r in prior + [current]:
            for f in r["findings"]:
                check_types.setdefault(f["plugin_id"], f["check_type"])

        by_plugin = {}
        for f in current["findings"]:
            plugin = f["plugin_id"]
            per_host = {}
            for host in f["hosts"]:
                looked = [r for r in prior if observable(f["check_type"], r, host)]
                seen = [r for r in looked if found(r, plugin, host)]
                # Rules, using only earlier scans that could have observed it on this host:
                #   new        - never seen before
                #   persisting - seen in the most recent such scan(s)
                #   reappeared - seen before, then absent (looked fixed), now back
                streak = 0
                for r in reversed(looked):
                    if not found(r, plugin, host):
                        break
                    streak += 1
                if not seen:
                    status, detail = "new", "not seen in any earlier stored scan that could observe it"
                elif streak:
                    status = "persisting"
                    detail = f"present in the last {streak} observing scan(s); first seen {seen[0]['scan_date']}"
                    earlier_gaps = [r["scan_date"] for r in looked[: len(looked) - streak] if not found(r, plugin, host)
                                    and r["scan_date"] > seen[0]["scan_date"]]
                    if earlier_gaps:
                        detail += f"; it was absent in {', '.join(earlier_gaps)} and came back before"
                else:
                    status = "reappeared"
                    absent = [r["scan_date"] for r in looked if r["scan_date"] > seen[-1]["scan_date"]]
                    detail = f"last seen {seen[-1]['scan_date']}, absent in {', '.join(absent)}, back now"
                per_host[host] = {"status": status, "detail": detail}
            statuses = {v["status"] for v in per_host.values()}
            summary = "reappeared" if "reappeared" in statuses else ("persisting" if "persisting" in statuses else "new")
            by_plugin[plugin] = {"status": summary, "hosts": per_host}

        # findings in the most recent earlier scan that are absent now
        last = prior[-1]
        resolved, unobservable = [], []
        current_ids = {f["plugin_id"]: set(f["hosts"]) for f in current["findings"]}
        for f in last["findings"]:
            gone = [h for h in f["hosts"] if h not in current_ids.get(f["plugin_id"], set())]
            if not gone:
                continue
            seen_gone = [h for h in gone if observable(f["check_type"], current, h)]
            blind = [h for h in gone if h not in seen_gone]
            if seen_gone:
                resolved.append({"plugin_id": f["plugin_id"], "name": f["name"], "severity": f["severity"], "hosts": seen_gone})
            if blind:
                unobservable.append({
                    "plugin_id": f["plugin_id"], "name": f["name"], "severity": f["severity"], "hosts": blind,
                    "reason": "local check, host not credentialed (or not scanned) this time - cannot count as fixed",
                })

        return {
            "prior_scans": len(prior),
            "compared_with": {"scan_date": last["scan_date"], "scan_name": last["scan_name"]},
            "timeline": timeline,
            "by_plugin": by_plugin,
            "resolved_since_last_scan": resolved,
            "not_observable_this_scan": unobservable,
        }
