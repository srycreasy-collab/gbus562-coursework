"""Placeholders for future integrations. Nothing here is wired into app.py yet.

Two connections are planned:

  ScanSource  pulls new vulnerability scans automatically (instead of uploading a CSV by hand)
              and hands them to the same pipeline the upload uses:
              scan_parser.parse_scan -> scan_history -> analyzer.analyze.

  GRCClient   links to the organization's GRC tool: read the current POA&M items and
              post the analysis's poam_actions (create / update / close / reopen) back.

Credentials are never stored in the repo. Each connector reads its settings from
environment variables (names below) or from a git-ignored .env file, and keeps secrets
out of logs and error messages. Every method raises NotImplementedError until the real
API is chosen and built.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol


class IntegrationError(Exception):
    """An integration call failed; the message is safe to show the user."""


@dataclass
class ScanFile:
    """One scan fetched from a source, ready for scan_parser.parse_scan(csv_text, filename)."""
    filename: str
    csv_text: str
    system: str  # "ESC" or "OHNO"; see doc_loader.SYSTEMS


@dataclass
class PoamItem:
    """A POA&M record as the GRC tool holds it. Map the tool's fields onto these."""
    poam_id: str
    plugin_id: str
    status: str
    details: str = ""


class ScanSource(Protocol):
    def list_new_scans(self, system: str, since: str | None = None) -> list[str]:
        """Return IDs of scans for a system that are newer than `since` (ISO date) or not yet ingested."""

    def fetch_scan(self, scan_id: str, system: str) -> ScanFile:
        """Download one scan as CSV text."""


class GRCClient(Protocol):
    def get_poam_items(self, system: str) -> list[PoamItem]:
        """Read the system's open POA&M items (today these come from the ATO package xlsx files)."""

    def push_poam_actions(self, system: str, actions: list[dict]) -> None:
        """Send analysis["poam_actions"] to the GRC tool. Should be idempotent and reviewable before it applies."""


def _setting(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise IntegrationError(f"Set the {name} environment variable (or add it to the git-ignored .env file).")
    return value


class TenableScanSource:
    """Placeholder for pulling scans from the scanner's API.

    Settings: SCAN_API_URL, SCAN_API_ACCESS_KEY, SCAN_API_SECRET_KEY
    """

    def __init__(self) -> None:
        self.base_url = _setting("SCAN_API_URL")
        self._access_key = _setting("SCAN_API_ACCESS_KEY")
        self._secret_key = _setting("SCAN_API_SECRET_KEY")

    def list_new_scans(self, system: str, since: str | None = None) -> list[str]:
        raise NotImplementedError("TODO: list completed scans for the system's scan folder/tag.")

    def fetch_scan(self, scan_id: str, system: str) -> ScanFile:
        raise NotImplementedError("TODO: export the scan as CSV and return it as a ScanFile.")


class OrgGRCClient:
    """Placeholder for the organization's GRC tool.

    Settings: GRC_API_URL, GRC_API_TOKEN
    """

    def __init__(self) -> None:
        self.base_url = _setting("GRC_API_URL")
        self._token = _setting("GRC_API_TOKEN")

    def get_poam_items(self, system: str) -> list[PoamItem]:
        raise NotImplementedError("TODO: fetch open POA&M items and map them to PoamItem.")

    def push_poam_actions(self, system: str, actions: list[dict]) -> None:
        raise NotImplementedError("TODO: create/update/close/reopen POA&M items from the analysis.")


def ingest_new_scans(source: ScanSource, system: str, since: str | None = None) -> list[ScanFile]:
    """Placeholder for the automation loop: list new scans, fetch each, return them for ingestion.

    A later version would feed each ScanFile through the same steps as app.handle_analyze
    (upload_guard, scan_parser, scan_history, analyzer.analyze) and run on a schedule.
    """
    return [source.fetch_scan(scan_id, system) for scan_id in source.list_new_scans(system, since)]
