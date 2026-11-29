"""Read the FISMA documents and policies into text for Claude, and into rows for code.

Each system (ESC, OHNO) has an ATO package folder under "FISMA Docs/" with a System
Security Plan (.docx) and four workbooks (.xlsx): hardware inventory, software
inventory, POA&M and security baseline. The policy folder holds the documents that
apply to every system.

Two kinds of output:
  - reference_text(system): every document as labeled text, used as Claude's system
    prompt. It is built the same way each time, so the prompt cache keeps working.
  - inventory_hosts(system), poam_items(system): spreadsheet rows as dicts, used by
    scan_parser.py to match scan findings to assets and POA&M entries in code.
"""

from __future__ import annotations

import datetime as dt
import re
from functools import lru_cache
from pathlib import Path

import docx
import openpyxl
import pdfplumber
from docx.table import Table
from docx.text.paragraph import Paragraph

CAPSTONE_DIR = Path(__file__).resolve().parent
FISMA_DIR = CAPSTONE_DIR / "FISMA Docs"
POLICY_DIR = CAPSTONE_DIR / "policy"

SYSTEMS = {
    "ESC": {"name": "Enterprise System Cybersecurity", "folder": "ESC_ATO_Package"},
    "OHNO": {"name": "Operational Hosts and Network Ops", "folder": "OHNO_ATO_Package"},
}


class DocError(Exception):
    """A document could not be found or read."""


def system_info(system: str) -> dict:
    if system not in SYSTEMS:
        raise DocError(f"Unknown system {system!r}. Choose one of: {', '.join(SYSTEMS)}.")
    return SYSTEMS[system]


def package_dir(system: str) -> Path:
    return FISMA_DIR / system_info(system)["folder"]


def package_files(system: str) -> list[Path]:
    """The system's .docx and .xlsx files in name order (skips _generator and Office lock files)."""
    folder = package_dir(system)
    if not folder.is_dir():
        raise DocError(f"ATO package folder not found: {folder}")
    files = [p for p in folder.iterdir() if p.suffix.lower() in (".docx", ".xlsx") and not p.name.startswith("~$")]
    return sorted(files, key=lambda p: p.name)


def policy_files() -> list[Path]:
    files = [p for p in POLICY_DIR.iterdir() if p.suffix.lower() in (".docx", ".pdf") and not p.name.startswith("~$")]
    return sorted(files, key=lambda p: p.name)


# --------------------------------------------------------------------------- text extraction

def clean(text: str) -> str:
    return re.sub(r"[ \t ]+", " ", text).strip()


def cell_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, dt.datetime):
        return value.date().isoformat() if value.time() == dt.time() else value.isoformat(sep=" ")
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return clean(str(value)).replace("\n", " ")


def table_lines(table: Table) -> list[str]:
    lines = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            text = clean(cell.text).replace("\n", " ")
            if not cells or cells[-1] != text:  # merged cells repeat; keep one copy
                cells.append(text)
        if any(cells):
            lines.append(" | ".join(cells))
    return lines


def docx_text(path: Path) -> str:
    document = docx.Document(str(path))
    lines = []
    for block in document.iter_inner_content():
        if isinstance(block, Paragraph):
            text = clean(block.text)
            if not text:
                continue
            style = (block.style.name if block.style is not None else "") or ""
            level = re.match(r"Heading (\d)", style)
            if level:
                text = "#" * int(level.group(1)) + " " + text
            elif style.lower() == "title":
                text = "# " + text
            lines.append(text)
        elif isinstance(block, Table):
            lines.append("")
            lines.extend(table_lines(block))
            lines.append("")
    return "\n".join(lines).strip()


def xlsx_text(path: Path) -> str:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    parts = []
    try:
        for sheet in workbook.worksheets:
            parts.append(f"## Sheet: {sheet.title}")
            for row in sheet.iter_rows(values_only=True):
                cells = [cell_text(v) for v in row]
                while cells and not cells[-1]:
                    cells.pop()
                if any(cells):
                    parts.append(" | ".join(cells))
            parts.append("")
    finally:
        workbook.close()
    return "\n".join(parts).strip()


def pdf_text(path: Path) -> str:
    pages = []
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"[page {number}]\n{text.strip()}")
    if not pages:
        raise DocError(f"{path.name} has no selectable text (it may be a scanned image).")
    return "\n\n".join(pages)


def file_text(path: Path) -> str:
    suffix = path.suffix.lower()
    try:
        if suffix == ".docx":
            return docx_text(path)
        if suffix == ".xlsx":
            return xlsx_text(path)
        if suffix == ".pdf":
            return pdf_text(path)
    except DocError:
        raise
    except Exception as error:  # a damaged or locked file
        raise DocError(f"Could not read {path.name}: {error}") from error
    raise DocError(f"Unsupported document type: {path.name}")


# --------------------------------------------------------------------------- reference text for Claude

def wrap(path: Path, text: str) -> str:
    return f'<document file="{path.name}">\n{text}\n</document>'


@lru_cache(maxsize=1)
def policy_text() -> str:
    return "\n\n".join(wrap(p, file_text(p)) for p in policy_files())


@lru_cache(maxsize=None)
def reference_text(system: str) -> str:
    """Policies plus the chosen system's ATO package, as one block of labeled text."""
    info = system_info(system)
    package = "\n\n".join(wrap(p, file_text(p)) for p in package_files(system))
    return (
        "<policies>\n"
        "These policies apply to every system. The 4300 Vulnerability Management Policy names a fictitious "
        f"company (\"Meridian\"); treat it as the policy that governs {system}.\n\n"
        f"{policy_text()}\n"
        "</policies>\n\n"
        f'<ato_package system="{system}" name="{info["name"]}">\n{package}\n</ato_package>'
    )


# --------------------------------------------------------------------------- rows for code

def sheet_rows(sheet) -> list[dict]:
    """Rows below the header row as dicts. The header is the first row with 3+ filled cells."""
    rows = list(sheet.iter_rows(values_only=True))
    header_index = next((i for i, r in enumerate(rows) if sum(1 for c in r if c not in (None, "")) >= 3), None)
    if header_index is None:
        return []
    header = [cell_text(c) for c in rows[header_index]]
    records = []
    for row in rows[header_index + 1:]:
        record = {h: cell_text(v) for h, v in zip(header, row) if h}
        if any(record.values()):
            records.append(record)
    return records


def find_key(record: dict, *words: str) -> str | None:
    for key in record:
        lower = key.lower()
        if all(w in lower for w in words):
            return key
    return None


def workbook_path(system: str, keyword: str) -> Path:
    for path in package_files(system):
        if path.suffix.lower() == ".xlsx" and keyword.lower() in path.name.lower():
            return path
    raise DocError(f"No {keyword} workbook found in {package_dir(system)}")


@lru_cache(maxsize=None)
def inventory_hosts(system: str) -> tuple[dict, ...]:
    """Assets from the hardware inventory that have a hostname or an IP address."""
    path = workbook_path(system, "Hardware_Inventory")
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    hosts = []
    try:
        for sheet in workbook.worksheets:
            for record in sheet_rows(sheet):
                name_key = find_key(record, "hostname")
                ip_key = next((k for k in record if re.search(r"\bip(v4)?\b", k.lower())), None)
                id_key = find_key(record, "asset id")
                os_key = next((k for k in record if k.lower().startswith("os ") or "operating system" in k.lower()
                               or "firmware" in k.lower()), None)
                hostname = record.get(name_key, "") if name_key else ""
                ip = record.get(ip_key, "") if ip_key else ""
                if not hostname and not ip:
                    continue
                hosts.append(
                    {
                        "asset_id": record.get(id_key, "") if id_key else "",
                        "short_name": hostname.split(".")[0].lower(),
                        "hostname": hostname,
                        "ip": ip,
                        "os": record.get(os_key, "") if os_key else "",
                        "sheet": sheet.title,
                        "record": record,
                    }
                )
    finally:
        workbook.close()
    return tuple(hosts)


@lru_cache(maxsize=None)
def poam_items(system: str) -> tuple[dict, ...]:
    """Open and closed POA&M entries, each with the sheet it came from."""
    path = workbook_path(system, "POAM")
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    items = []
    try:
        for sheet in workbook.worksheets:
            title = sheet.title.lower()
            if "open" not in title and "closed" not in title:
                continue
            for record in sheet_rows(sheet):
                id_key = find_key(record, "poa&m id") or find_key(record, "poam id")
                if not id_key or not record.get(id_key):
                    continue
                items.append({"id": record[id_key], "sheet": sheet.title, "record": record})
    finally:
        workbook.close()
    return tuple(items)


if __name__ == "__main__":
    # Quick check: print how much text each system's reference block holds.
    for name in SYSTEMS:
        text = reference_text(name)
        print(f"{name}: {len(text):,} characters, {len(inventory_hosts(name))} inventory hosts, {len(poam_items(name))} POA&M items")
