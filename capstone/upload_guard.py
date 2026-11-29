"""Input guardrail: only CSV files are accepted for analysis.

check_csv_upload() runs in app.py before anything else happens to an upload. A file
that fails is rejected with a message: it is not parsed, not stored, and never sent
to Claude. This is enforced here in code, not left to the prompt, and it does not
trust the browser: the page's own .csv check is only for convenience.

A file must pass every check:
  1. its name ends in .csv
  2. the browser's reported file type, if any, is one that CSV files get
  3. its content is text, not a binary file renamed to .csv (Excel, PDF, Word, zip ...)
  4. its first line is a comma-separated header row
"""

from __future__ import annotations

import csv
import io

# What browsers report for .csv files. Windows with Excel installed reports
# application/vnd.ms-excel, so that has to be allowed; check 3 still catches a real
# Excel file renamed to .csv.
CSV_CONTENT_TYPES = {
    "", "text/csv", "application/csv", "text/comma-separated-values",
    "application/vnd.ms-excel", "text/plain", "text/x-csv", "application/x-csv",
}

# File signatures of common binary formats, as they look after the browser reads the
# file as UTF-8 text (bytes that aren't valid UTF-8 become U+FFFD).
BINARY_SIGNATURES = {
    "PK\x03\x04": "an Excel/Word workbook or zip archive",
    "%PDF": "a PDF",
    "��\x11�": "an old-format Office file (.xls/.doc)",
    "{\\rtf": "an RTF document",
}

MIN_COLUMNS = 2


class UploadRejected(Exception):
    """The upload is not a CSV file. The message is safe to show to the user."""


def check_csv_upload(filename, text, content_type="") -> None:
    """Raise UploadRejected unless the upload is a CSV file."""
    name = filename.strip() if isinstance(filename, str) else ""
    if not name:
        raise UploadRejected("The upload has no file name. Only .csv files are accepted.")
    if not name.lower().endswith(".csv"):
        raise UploadRejected(f"'{name}' is not a .csv file. Only CSV scan exports are accepted.")

    kind = (content_type or "").split(";")[0].strip().lower() if isinstance(content_type, str) else ""
    if kind not in CSV_CONTENT_TYPES:
        raise UploadRejected(f"'{name}' was sent as {kind}, not CSV. Only CSV scan exports are accepted.")

    if not isinstance(text, str) or not text.strip():
        raise UploadRejected(f"'{name}' is empty.")

    start = text.lstrip("﻿")
    for signature, what in BINARY_SIGNATURES.items():
        if start.startswith(signature):
            raise UploadRejected(f"'{name}' is {what} renamed to .csv. Export the scan from Tenable as CSV.")
    if "\x00" in text or text.count("�") > max(10, len(text) // 100):
        raise UploadRejected(f"'{name}' is a binary file, not a CSV text file.")

    try:
        header = next(csv.reader(io.StringIO(start)), [])
    except csv.Error as error:
        raise UploadRejected(f"'{name}' could not be read as CSV ({error}).")
    if len([c for c in header if c.strip()]) < MIN_COLUMNS:
        raise UploadRejected(f"'{name}' does not start with a comma-separated header row, so it isn't a CSV file.")
