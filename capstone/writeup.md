# Capstone: FISMA Scan Analyzer

A local web page for vulnerability scan triage. The user uploads a Tenable Security Center CSV export and picks the system it belongs to (ESC or OHNO). Claude then compares the scan with that system's ATO package and the vulnerability management policies. The analysis covers:

- critical findings
- likely false positives
- remediation steps
- POA&M actions
- trends across earlier scans
- places where the scan and the documents disagree

An assistant panel answers follow-up questions about the analysis.

## Running it

```
gbus562-coursework\.venv\Scripts\python.exe -m pip install -r gbus562-coursework\capstone\requirements.txt
gbus562-coursework\.venv\Scripts\python.exe gbus562-coursework\capstone\app.py
```

The page opens at http://127.0.0.1:8562. Sample scans are in `sample-scans/`, made with the generators in `FISMA Docs/*/_generator/` (six weekly scans per system). Upload them in date order to build up history. An analysis takes a few minutes.

## How it works

| File | Role |
|---|---|
| `app.py` | Local web server (Python's built-in `http.server`). Serves the page and the JSON API, and listens only on 127.0.0.1. |
| `static/index.html` | The page: upload, results, and the assistant chat. |
| `upload_guard.py` | Input guardrail, enforced in code: an upload is rejected, before it is parsed, stored or sent to Claude, unless its name ends in `.csv`, its reported type is a CSV type, its content is text (not a renamed Excel, PDF or Word file), and its first line is a comma-separated header. |
| `doc_loader.py` | Reads the SSP (.docx), the four workbooks (.xlsx) and the policies (.docx/.pdf) into labeled text for Claude, and into rows for code. |
| `scan_parser.py` | Parses the Tenable CSV and cross-references it in code (details below). |
| `scan_history.py` | Stores every uploaded scan in `scan-history/<SYSTEM>/` and works out trends against earlier scans. |
| `analyzer.py` | The two Claude calls: a structured JSON analysis, and chat. |
| `prompts/analyst.txt`, `prompts/assistant.txt` | Instructions for the analysis and the assistant. |
| `evaluate.py`, `test-cases.csv` | Checks against the scenarios planted in the sample scans. |

`scan_parser.py` works out these facts in code:
- credential status per host
- coverage against the inventory
- POA&M entries that name the same plugin, CVE or asset
- the 4300 policy deadline for each finding
- hints that a finding may be a false positive

Claude receives these computed facts as well as the full documents. Code handles exact matching and dates, and Claude handles judgment: whether a weakly matched POA&M entry is really the same issue, what the SSP says about an asset's role, and which approved deviation applies.

**Trends.** Each upload is saved, and the next scan of the same system is compared with the stored scans dated before it. Each finding on each host is labeled *new*, *persisting* or *reappeared*. Findings that are gone are listed as resolved. Local checks can't be seen in an uncredentialed scan, so a local finding missing from such a scan is listed as *not observable*, not as fixed.

**Documents in context, not retrieval.** One system's documents plus the policies come to about 150k tokens. That fits in Claude's context, so the whole package goes in the system prompt with prompt caching instead of a vector search like Week 3's. Search would have broken the links the analysis depends on, between the scan, the inventory, the POA&M and the deviations.

**Model.** The tool runs on `claude-sonnet-5-5`. It started on `claude-opus-5-5` and was switched to cut cost after a side-by-side run on OHNO week 6 (see Evaluation). The two models matched on the category of all 13 findings and on every test case, at about half the price.

**Cost and caching.** Caching is per system with a 1-hour lifetime. The first analysis of a system in an hour writes the document cache (about $0.65 on Sonnet 5.5, about $1.30 on Opus 5.5). Later analyses and chat turns read it for a few cents. The analysis's JSON output format is part of the cached prefix, so the chat keeps its own cache entry, and the first chat turn of the hour also pays for a cache write. One analysis of OHNO week 6 cost about $1.09 on Sonnet 5.5: the cache write plus about 41k output tokens. The same analysis on Opus 5.5 cost about $1.90, with about 27k output tokens and before the ATO control fields were added.

## What was reused

- **Week 2 Prompt Lab:** the colors, the chat log (`addMessage`, `setBusy`) and the Markdown export. The API call moved to the server, so the page never holds the API key.
- **Week 3 RAG tool:** pdfplumber for the policy PDFs, and the friendly error messages for API failures.
- **Weeks 4–5:** prompts kept in text files.
- **Week 6:** JSON-schema structured output, refusal and max-tokens checks, the server-side fallback, and the evaluate-against-test-cases pattern.

## Evaluation

`python capstone/evaluate.py --no-ai` runs the free code checks: trends, POA&M matching, coverage. Without `--no-ai` it also analyzes five sample scans (about $4–6 on Opus 5.5; expect roughly half that on Sonnet 5.5) and checks the categories, POA&M references and the notes.

A live run on OHNO week 6, with weeks 1–5 stored, is in `runs/ohno-w6-analysis.json` (Opus 5.5) and `runs/ohno-w6-analysis-sonnet.json` (Sonnet 5.5). Both runs passed the week 6 test cases. They agreed on the category of all 13 findings and on 11 of 13 priorities. Sonnet's run also includes the per-finding ATO control comparison. The analysis:
- linked the Exchange and Catalyst findings to POA&M-002 and POA&M-003, which code could only match by asset
- flagged the ESXi, Veeam, service-path and certificate regressions
- caught the UPS network cards missing from the inventory
- noted that credentialed coverage (93.5%) is below the policy's 95%
