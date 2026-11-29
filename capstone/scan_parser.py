"""Read a Tenable Security Center vulnerability CSV and cross-reference it in code.

parse_scan() turns the CSV into one entry per vulnerability plugin, with the hosts it
was found on. enrich() then adds the facts that code can work out exactly, so Claude
does not have to:

  - whether the scan (and each host) was credentialed
  - which scanned hosts are or are not in the system's hardware inventory, and which
    inventory hosts the scan missed
  - which POA&M entries (open or closed) name the same plugin or CVE, or the same asset
  - the remediation deadline from the 4300 policy (days from first detection, by
    CVSS v3 severity) and whether it has passed
  - hints that a finding may be a false positive (for Claude to weigh, not a verdict)
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import re

import doc_loader

REQUIRED_COLUMNS = ["Plugin", "Plugin Name", "Severity", "IP Address", "DNS Name"]
SEVERITY_ORDER = ["Critical", "High", "Medium", "Low", "Info"]

# 4300 Vulnerability Management Policy, section 4 (days from the first scan that detects it)
DEADLINE_DAYS = {"Critical": 15, "High": 30, "Medium": 90, "Low": 180}

# Plugins that report on the scan itself rather than on a weakness
NO_CREDENTIALS_PLUGIN = "110723"
VALID_CREDENTIALS_PLUGIN = "141118"
SCAN_INFO_PLUGIN = "19506"
AUTH_FAILURE_PLUGINS = {"21745", "104410", "117885"}  # authentication failure / insufficient privilege

# Components Red Hat ships as OS packages (fixes are backported without a version bump)
OS_PACKAGED = re.compile(r"openssh|openssl|apache|httpd|\bphp\b|\bbind\b|nginx|samba|sudo|glibc|kernel|postgresql|python", re.I)

MAX_PLUGIN_OUTPUT = 600   # characters of plugin output kept per host
MAX_HOSTS_DETAILED = 25   # hosts listed with output per finding; the rest are named only


class ScanError(Exception):
    """The uploaded file is not a scan export this tool can read."""


def parse_date(text: str) -> dt.date | None:
    match = re.search(r"\d{4}-\d{2}-\d{2}", text or "")
    if match:
        return dt.date.fromisoformat(match.group(0))
    match = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", text or "")
    if match:
        month, day, year = map(int, match.groups())
        return dt.date(year, month, day)
    return None


def to_float(text: str) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def host_key(row: dict) -> str:
    name = (row.get("DNS Name") or "").strip().lower()
    return name.split(".")[0] if name else (row.get("IP Address") or "").strip()


def policy_severity(cvss3: float | None, scanner_severity: str) -> str:
    """Severity by CVSS v3.1 base score, as the policy requires; scanner severity if no score."""
    if cvss3 is not None:
        if cvss3 >= 9.0:
            return "Critical"
        if cvss3 >= 7.0:
            return "High"
        if cvss3 >= 4.0:
            return "Medium"
        if cvss3 > 0:
            return "Low"
    return scanner_severity if scanner_severity in DEADLINE_DAYS else "Low"


def trim(text: str, limit: int) -> str:
    text = re.sub(r"</?plugin_output>", "", text or "").strip()
    text = re.sub(r"\n\s*\n", "\n", text)
    return text if len(text) <= limit else text[:limit] + " …[trimmed]"


# --------------------------------------------------------------------------- parsing

def parse_scan(csv_text: str, filename: str = "") -> dict:
    csv_text = csv_text.lstrip("﻿")
    reader = csv.DictReader(io.StringIO(csv_text))
    columns = reader.fieldnames or []
    missing = [c for c in REQUIRED_COLUMNS if c not in columns]
    if missing:
        raise ScanError(
            "This doesn't look like a Tenable vulnerability-detail CSV export. "
            f"Missing columns: {', '.join(missing)}."
        )
    rows = list(reader)
    if not rows:
        raise ScanError("The CSV has a header row but no findings.")

    first = rows[0]
    scan_date = parse_date(first.get("Scan Date", "")) or max(
        (d for d in (parse_date(r.get("Last Observed", "")) for r in rows) if d), default=None
    )
    if scan_date is None:
        raise ScanError("Couldn't find the scan date (no 'Scan Date' or 'Last Observed' values).")

    hosts: dict[str, dict] = {}
    findings: dict[str, dict] = {}
    for row in rows:
        host = host_key(row)
        if not host:
            continue
        entry = hosts.setdefault(
            host,
            {"host": host, "ip": row.get("IP Address", ""), "dns": row.get("DNS Name", ""),
             "credentialed": None, "auth_problem": ""},
        )
        plugin = (row.get("Plugin") or "").strip()
        text = row.get("Plugin Text", "")
        if plugin == NO_CREDENTIALS_PLUGIN:
            entry["credentialed"] = False
        elif plugin == VALID_CREDENTIALS_PLUGIN and entry["credentialed"] is None:
            entry["credentialed"] = True
        elif plugin == SCAN_INFO_PLUGIN and entry["credentialed"] is None:
            match = re.search(r"Credentialed checks\s*:\s*(\w+)", text)
            if match:
                entry["credentialed"] = match.group(1).lower() == "yes"
        elif plugin in AUTH_FAILURE_PLUGINS:
            entry["credentialed"] = False
            entry["auth_problem"] = row.get("Plugin Name", "")

        severity = (row.get("Severity") or "").strip().title()
        if severity in ("Info", "None", ""):
            continue

        finding = findings.get(plugin)
        if finding is None:
            cvss3 = to_float(row.get("CVSS V3 Base Score", ""))
            finding = findings[plugin] = {
                "plugin_id": plugin,
                "name": row.get("Plugin Name", ""),
                "family": row.get("Family", ""),
                "scanner_severity": severity,
                "cvss_v3": cvss3,
                "cvss_v2": to_float(row.get("CVSS V2 Base Score", "")),
                "policy_severity": policy_severity(cvss3, severity),
                "exploit_available": (row.get("Exploit?", "") or "").strip().lower() == "yes",
                "check_type": (row.get("Check Type", "") or "").strip().lower(),
                "cves": [c.strip() for c in (row.get("CVE", "") or "").split(",") if c.strip()],
                "synopsis": row.get("Synopsis", ""),
                "description": row.get("Description", ""),
                "solution": row.get("Solution", ""),
                "see_also": row.get("See Also", ""),
                "vuln_published": row.get("Vuln Publication Date", ""),
                "patch_published": row.get("Patch Publication Date", ""),
                "hosts": [],
            }
        finding["hosts"].append(
            {
                "host": host,
                "ip": row.get("IP Address", ""),
                "port": f"{row.get('Port', '')}/{row.get('Protocol', '')}",
                "first_discovered": row.get("First Discovered", ""),
                "plugin_output": trim(text, MAX_PLUGIN_OUTPUT),
            }
        )

    scan_type = first.get("Scan Type", "")
    credentialed_hosts = [h for h in hosts.values() if h["credentialed"]]
    if "uncredentialed" in scan_type.lower():
        credentialed = False
    elif "credentialed" in scan_type.lower():
        credentialed = True
    else:
        credentialed = len(credentialed_hosts) > len(hosts) / 2

    ordered = sorted(
        findings.values(),
        key=lambda f: (SEVERITY_ORDER.index(f["policy_severity"]), -(f["cvss_v3"] or 0), f["plugin_id"]),
    )
    return {
        "filename": filename,
        "scan_name": first.get("Scan Name", "") or filename,
        "scan_date": scan_date.isoformat(),
        "scan_type": scan_type,
        "scanner": first.get("Scanner", ""),
        "credentialed": credentialed,
        "rows": len(rows),
        "hosts": sorted(hosts.values(), key=lambda h: h["host"]),
        "findings": ordered,
    }


# --------------------------------------------------------------------------- cross-referencing

def match_inventory(scan: dict, system: str) -> dict:
    inventory = doc_loader.inventory_hosts(system)
    by_name = {h["short_name"]: h for h in inventory if h["short_name"]}
    by_ip = {h["ip"]: h for h in inventory if h["ip"]}
    lookup = {}
    for host in scan["hosts"]:
        asset = by_name.get(host["host"]) or by_ip.get(host["ip"])
        lookup[host["host"]] = asset
    scanned = {a["short_name"] or a["ip"] for a in lookup.values() if a}
    missed = [h for h in inventory if (h["short_name"] or h["ip"]) not in scanned]
    return {"lookup": lookup, "missed": missed, "inventory_count": len(inventory)}


def poam_matches(finding: dict, assets: list[dict], items) -> list[dict]:
    plugin = finding["plugin_id"]
    cves = set(finding["cves"])
    asset_ids = {a["asset_id"] for a in assets if a and a["asset_id"]}
    host_names = {a["short_name"] for a in assets if a and a["short_name"]}
    matches = []
    for item in items:
        record = item["record"]
        text = " ".join(record.values())
        reasons = []
        if any("plugin" in v.lower() and re.search(rf"\b{re.escape(plugin)}\b", v) for v in record.values()):
            reasons.append(f"names plugin {plugin}")
        shared = sorted(c for c in cves if c in text)
        if shared:
            reasons.append("names " + ", ".join(shared[:5]))
        asset_field = record.get(doc_loader.find_key(record, "asset") or "", "")
        same_assets = sorted(a for a in asset_ids if re.search(rf"\b{re.escape(a)}\b", asset_field))
        same_assets += sorted(h for h in host_names if h in asset_field.lower())
        if same_assets and not reasons:
            reasons.append("same asset (" + ", ".join(same_assets[:5]) + ") - may be a different weakness")
        if reasons:
            def key(*words):
                return record.get(doc_loader.find_key(record, *words) or "", "")
            status = next((v for k, v in record.items() if k.strip().lower() == "status"), "")
            matches.append(
                {
                    "poam_id": item["id"],
                    "sheet": item["sheet"],
                    "status": status,
                    "weakness": key("weakness name"),
                    "scheduled_completion": key("scheduled completion"),
                    "completion_date": key("completion date"),
                    "match": "; ".join(reasons),
                    "strong": not reasons[0].startswith("same asset"),
                }
            )
    return matches


def false_positive_hints(finding: dict, scan: dict, assets: dict) -> list[str]:
    hints = []
    banner_only = re.search(r"self-reported version|relied only on|version number|banner", finding["description"], re.I)
    if finding["check_type"] == "remote" and banner_only:
        if not scan["credentialed"]:
            hints.append(
                "Remote version/banner check in an uncredentialed scan: the scanner could not see installed "
                "packages, so vendor backports (common on RHEL) would not be detected."
            )
        rhel = [h["host"] for h in finding["hosts"] if "red hat" in ((assets.get(h["host"]) or {}).get("os", "").lower())]
        if rhel and OS_PACKAGED.search(finding["name"]):
            hints.append(
                "Version-based check on Red Hat hosts (" + ", ".join(rhel[:6]) + "): Red Hat backports fixes "
                "without changing the upstream version string; confirm against the installed package/errata."
            )
    unknown = [h["host"] for h in finding["hosts"] if not assets.get(h["host"])]
    if unknown:
        hints.append("Hosts not in the hardware inventory: " + ", ".join(unknown[:10]) + " (scope or inventory gap).")
    if "certificate" in finding["name"].lower() and any("nessus" in h["plugin_output"].lower() for h in finding["hosts"]):
        hints.append("The certificate is the Nessus default self-signed certificate (scanner's own web UI); "
                     "a real weakness, but low risk if the UI is internal-only - check the SSP/deviations.")
    return hints


def enrich(scan: dict, system: str) -> dict:
    """Add inventory, POA&M, deadline and false-positive facts to a parsed scan."""
    scan_date = dt.date.fromisoformat(scan["scan_date"])
    inventory = match_inventory(scan, system)
    lookup = inventory["lookup"]
    items = doc_loader.poam_items(system)

    for host in scan["hosts"]:
        asset = lookup.get(host["host"])
        host["asset_id"] = asset["asset_id"] if asset else ""
        host["in_inventory"] = bool(asset)

    for finding in scan["findings"]:
        assets = [lookup.get(h["host"]) for h in finding["hosts"]]
        for h, asset in zip(finding["hosts"], assets):
            h["asset_id"] = asset["asset_id"] if asset else ""
            h["os"] = asset["os"] if asset else ""
        firsts = [d for d in (parse_date(h["first_discovered"]) for h in finding["hosts"]) if d]
        first = min(firsts) if firsts else scan_date
        days = DEADLINE_DAYS[finding["policy_severity"]]
        due = first + dt.timedelta(days=days)
        finding["first_discovered"] = first.isoformat()
        finding["days_open"] = (scan_date - first).days
        finding["policy_deadline"] = due.isoformat()
        finding["policy_deadline_days"] = days
        finding["past_deadline"] = scan_date > due
        finding["poam_matches"] = poam_matches(finding, assets, items)
        finding["false_positive_hints"] = false_positive_hints(finding, scan, lookup)
        finding["host_count"] = len(finding["hosts"])

    no_creds = [h["host"] for h in scan["hosts"] if h["credentialed"] is False]
    not_in_inventory = [h["host"] for h in scan["hosts"] if not h["in_inventory"]]
    covered = inventory["inventory_count"] - len(inventory["missed"])
    credentialed_ok = sum(1 for h in scan["hosts"] if h["credentialed"] and h["in_inventory"])
    scan["coverage"] = {
        "hosts_scanned": len(scan["hosts"]),
        "inventory_hosts": inventory["inventory_count"],
        "inventory_hosts_scanned": covered,
        "inventory_hosts_missed": [f"{h['short_name'] or h['ip']} ({h['asset_id']})" for h in inventory["missed"]],
        "hosts_without_credentials": no_creds,
        "hosts_not_in_inventory": not_in_inventory,
        "credentialed_coverage_pct": round(100 * credentialed_ok / inventory["inventory_count"], 1)
        if inventory["inventory_count"] else None,
        "policy_note": "4300 policy: weekly credentialed scans; uncredentialed scans don't count; "
                       "a host that fails authentication counts as not scanned; at least 95% credentialed coverage.",
    }
    counts = {s: 0 for s in SEVERITY_ORDER[:-1]}
    for finding in scan["findings"]:
        counts[finding["policy_severity"]] += 1
    scan["severity_counts"] = counts
    scan["system"] = system
    return scan


def context_for_claude(scan: dict, trends: dict) -> dict:
    """The scan facts Claude receives: everything above, with host lists kept to a sensible size."""
    findings = []
    for f in scan["findings"]:
        f = dict(f)
        hosts = f["hosts"]
        if len(hosts) > MAX_HOSTS_DETAILED:
            f["hosts"] = hosts[:MAX_HOSTS_DETAILED]
            f["more_hosts"] = [h["host"] for h in hosts[MAX_HOSTS_DETAILED:]]
        f["trend"] = trends.get("by_plugin", {}).get(f["plugin_id"], {})
        findings.append(f)
    return {
        "system": scan["system"],
        "scan": {k: scan[k] for k in ("filename", "scan_name", "scan_date", "scan_type", "scanner", "credentialed", "rows")},
        "coverage": scan["coverage"],
        "severity_counts_by_policy": scan["severity_counts"],
        "findings": findings,
        "history": {k: v for k, v in trends.items() if k != "by_plugin"},
    }
