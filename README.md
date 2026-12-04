# gbus562-coursework
Coursework for GBUS562

## About
This repository holds coursework for GBUS 562, a course on AI language models. It includes assignments, notes and projects on how large language models work and how they can be used in business.

## Weekly Work
1. Week 1: An AI coded connect 4 game
2. Week 1: Dots and boxes games
3. Week 2: a Prompt Lab web app for testing prompts against Claude, built with Claude Code
4. Week 3: a RAG tool that answers questions from any folder of documents, tested on Copperline Manufacturing's and Larkfield Credit Union's documents, built with Claude
5. Week 4: an AI agent that prepares replies to HR emails using tools from an MCP server, built with Claude Code
   - Works for any organization: `--org` names a folder with `hr-docs/`, `employees.csv`, and `system_prompt.txt` (default `week-04/hartwell-hr`), tested on Hartwell Foods and Ridgeline Hotels
6. Week 5: a team of AI agents that prepares a company's response to supplier emails, built with Claude Code
   - Works for any company: `--org` names a folder with the supply CSVs, `prompts/`, and `supplier-emails/` (default `week-05/brookfield-bikes`), tested on Brookfield Bicycle Company and Copperline Coffee Machines
7. Week 6: a service desk assistant for Alder Creek Heating & Cooling that gives a customer's service request a priority and drafts a JSON reply, built with Claude Code
   - Run `python week-06/assistant.py --request "..."`; it uses `alder-creek/assistant-prompt.txt` and `alder-creek/service-guide.md` as the system prompt
   - Evaluation tool: `python week-06/eval_scan_assistant.py` runs every case in `week-06/test-cases.csv` through the capstone Scan Analyzer's AI assistant and marks each PASS or FAIL. Code decides every check it can (required phrases, IP addresses, plugin IDs, assets), and asks a person to judge the rest. Output is one line per case and a final `Passed: N of M`, saved in `week-06/runs/` (`eval-3task.txt`: 6 of 6 after the assistant prompt update)
8. Week 7: a cost comparison of Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5 on the capstone Scan Analyzer's AI assistant, built with Claude Code
   - Run `python week-07/compare.py [--orders-per-month N] [--models ...]`; it runs every case in `week-06/test-cases.csv` on each model, checks each reply in code, appends one JSON line per case to `week-07/runs/compare.jsonl`, and ends with a table of passed cases, average cost per order (from `week-07/prices.csv`, with cache reads/writes and Haiku's over-100K-token rate card), average seconds and monthly cost
   - Result: all three passed 6 of 6 code checks; average cost per question was $0.38 (Opus), $0.18 (Sonnet) and $0.05 (Haiku), or $0.14 / $0.06 / $0.02 once the reference documents are cached
9. Capstone: a FISMA Scan Analyzer web page that compares a Tenable vulnerability scan with a system's ATO package (SSP, inventories, POA&M, baseline) and the vulnerability management policies, then suggests critical findings, likely false positives, remediation steps and POA&M actions, with an AI assistant for follow-up questions, built with Claude Code
   - Run `python capstone/app.py` and open http://127.0.0.1:8562; pick ESC or OHNO and upload a CSV from `capstone/sample-scans/`. Uploaded scans are stored in `capstone/scan-history/` so later analyses show trends
