## What It Does
My capstone is a Scan Analyzer tool, built from an ongoing problem at my previous job where vulnerability scans were run regularly, but system compliance staff did not have the ability to do scan analysis, leaving systems vulnerable and system teams in the dark about their status. Scanalyzer is a local web app that analyzes weekly vulnerability scans with Claude that can be used by ISSOs or system teams to analyze scan results for quick action. You upload a Tenable Security Center CSV and pick a system (ESC or OHNO - both synthetic). The app parses and cross-references the scan in code, then asks Claude to categorize each finding (critical, remediate, likely false positive, accepted risk), prioritize it, and recommend POA&M actions. A chat panel answers follow-up questions about the same scan. This tool simplifies analysis and helps systems prioritize and resolve vulnerabilities efficiently. All scans, system documentation, and Vulnerability Management policy are synthetic and do not represent any actual systems.

## Demo
A link to a 3-5 minute recorded demo (a narrated screen recording of your tool at work; you don't need to appear on camera), such as an unlisted YouTube or Loom video, or the video file itself saved in your capstone folder. Also include at least one image: a screenshot of your tool, or a diagram of how it works, saved in your capstone folder and shown on the page.

## How to Run

From the `GBUS-562-Course` folder (PowerShell):

```powershell
gbus562-coursework\.venv\Scripts\python.exe gbus562-coursework\capstone\app.py
```

Then open http://127.0.0.1:8562 (it opens automatically; add `--no-browser` to stop that).
The server listens on 127.0.0.1 only. Install dependencies with
`gbus562-coursework\.venv\Scripts\python.exe -m pip install -r gbus562-coursework\capstone\requirements.txt`.


To run it from GitHub, clone the repo and start the server locally (PowerShell):

git clone https://github.com/srycreasy-collab/gbus562-coursework.git
cd gbus562-coursework
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r capstone\requirements.txt
.venv\Scripts\python.exe capstone\app.py

The last command opens http://127.0.0.1:8562.

