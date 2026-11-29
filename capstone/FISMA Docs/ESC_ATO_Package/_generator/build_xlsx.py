import sys, os, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
import esc_data as D

OUT = sys.argv[1]
HDR = PatternFill("solid", fgColor="1F3A5F")
HFONT = Font(bold=True, color="FFFFFF", size=10)
WRAP = Alignment(wrap_text=True, vertical="top")
THIN = Side(style="thin", color="BFC7D1")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

def banner(ws, title, ncols):
    ws["A1"] = D.BANNER; ws["A1"].font = Font(bold=True, color="C53030", size=10)
    ws["A2"] = title; ws["A2"].font = Font(bold=True, size=14, color="1F3A5F")
    ws["A3"] = f"{D.SYSTEM['name']} ({D.SYSTEM['acronym']}) · {D.SYSTEM['uid']} · FIPS 199: MODERATE · AWS GovCloud (US) · Status date {D.TODAY:%Y-%m-%d}"
    ws["A3"].font = Font(italic=True, size=9, color="555555")
    for r in (1, 2, 3):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=min(ncols, 12))

def sheet(wb, name, title, headers, rows, widths, table_name, first=False):
    ws = wb.active if first else wb.create_sheet(name)
    ws.title = name
    banner(ws, title, len(headers))
    hr = 5
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=hr, column=i, value=h); c.fill = HDR; c.font = HFONT; c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = BOX
    for ri, row in enumerate(rows, hr + 1):
        for ci, v in enumerate(row, 1):
            c = ws.cell(row=ri, column=ci, value=v); c.alignment = WRAP; c.border = BOX; c.font = Font(size=9)
            if isinstance(v, dt.date): c.number_format = "yyyy-mm-dd"
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[hr].height = 32
    ws.freeze_panes = ws.cell(row=hr + 1, column=2)
    ref = f"A{hr}:{get_column_letter(len(headers))}{hr + len(rows)}"
    t = Table(displayName=table_name, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.sheet_view.zoomScale = 90
    return ws, hr

def readme(ws, title, lines):
    ws.title = "README"
    banner(ws, title, 6)
    for i, (k, v) in enumerate(lines, 5):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True, size=10)
        c = ws.cell(row=i, column=2, value=v); c.alignment = WRAP; c.font = Font(size=10)
    ws.column_dimensions["A"].width = 28; ws.column_dimensions["B"].width = 110

# -------------------------------------------------------------- Hardware
def hardware():
    wb = Workbook()
    readme(wb.active, "Attachment B – Hardware & Virtual Asset Inventory", [
        ("Purpose", "Integrated inventory of all ESC compute, network appliance and managed-service components (CM-8). Format aligned with the FedRAMP Integrated Inventory Workbook."),
        ("Physical hardware", "ESC owns no physical servers or network hardware. All physical infrastructure is provided by AWS GovCloud (US) under its FedRAMP High P-ATO (PE/MA inherited). The only physical items are FIPS hardware authenticators (ESC-SVC-022)."),
        ("Reconciliation", "Reconciled monthly against AWS Config, SSM Inventory, CrowdStrike Falcon host list and Tenable SC asset lists. Last reconciliation: 2026-11-03 (see ESC-POAM-2026-013, closed)."),
        ("Required tags", "ESC:AssetID, ESC:Owner, ESC:Environment (prod/devtest/dr), ESC:DataClass, ESC:Backup"),
        ("Sheets", "EC2 & Appliances · Managed Services · Summary"),
        ("Data", "ALL VALUES ARE SYNTHETIC. Instance IDs, MAC addresses and account IDs are fabricated."),
    ])
    hdr = ["Unique Asset ID", "Hostname / DNS Name", "Instance ID (synthetic)", "IPv4 Address", "Virtual", "Public", "Asset Type", "Function",
           "Instance Type", "OS Name & Version", "AWS Account", "Location (Region / AZ)", "Environment", "Baseline Configuration",
           "Authenticated Scan", "In Latest Scan", "Primary Software", "CrowdStrike Sensor", "Splunk UF", "Patch Level (SSM)", "System Owner / Admin Team", "Comments"]
    rows = []
    for i, h in enumerate(D.hardware()):
        env = "Production" if h["acct"] in ("esc-prod", "esc-network", "esc-shared-svcs") else ("Dev/Test" if h["acct"] == "esc-devtest" else "DR (warm standby)")
        appliance = "PAN-OS" in h["os"] or "Panorama" in h["os"]
        dns = f"{h['host']}.esc.fea.example.gov"
        iid = f"i-0{(0x3fa9c1 * (i + 7)) & 0xffffffffffff:012x}"[:19]
        rows.append([h["uid"], dns, iid, h["ip"], "Yes", h["public"], h["cat"], h["func"], h["itype"], h["os"], h["acct"], h["az"], env,
                     h["baseline"], "Yes" if not appliance else "Yes (SSH/API audit)", "Yes", h["sw"],
                     "N/A (appliance)" if appliance else "Installed – 7.27 (N-1)", "N/A (syslog to HF)" if appliance else "10.0.2",
                     "N/A" if appliance else "Compliant – 2026-11 baseline", h["owner"],
                     "Rebuild pending (POA&M-004)" if h["uid"] in ("ESC-HW-028",) else ""])
    ws, hr = sheet(wb, "EC2 & Appliances", "Attachment B – Hardware & Virtual Asset Inventory", hdr, rows,
                   [14, 34, 21, 13, 8, 8, 20, 40, 13, 34, 15, 15, 14, 34, 14, 10, 32, 20, 16, 24, 22, 26], "HW_EC2")
    mrows = [list(m) + ["Yes", "N/A", "AWS-managed (inherited patching)"] for m in D.MANAGED]
    sheet(wb, "Managed Services", "Attachment B – Managed AWS Services & Other Components",
          ["Unique Asset ID", "Resource Name", "Description / Configuration", "AWS Service", "AWS Account", "Location", "Monitored by Security Hub/Config", "Authenticated Scan", "Patch Responsibility"],
          mrows, [14, 26, 70, 26, 16, 26, 16, 12, 28], "HW_SVC")
    s = wb.create_sheet("Summary"); banner(s, "Inventory Summary", 4)
    s["A5"], s["B5"] = "Metric", "Value"
    for c in (s["A5"], s["B5"]): c.fill = HDR; c.font = HFONT
    n = hr + len(rows)
    metrics = [("Total EC2 / virtual appliances", f"=COUNTA('EC2 & Appliances'!A{hr+1}:A{n})"),
               ("Production", f"=COUNTIF('EC2 & Appliances'!M{hr+1}:M{n},\"Production\")"),
               ("Dev/Test", f"=COUNTIF('EC2 & Appliances'!M{hr+1}:M{n},\"Dev/Test\")"),
               ("DR (warm standby)", f"=COUNTIF('EC2 & Appliances'!M{hr+1}:M{n},\"DR*\")"),
               ("Network appliances (virtual)", f"=COUNTIF('EC2 & Appliances'!G{hr+1}:G{n},\"Network Appliance*\")"),
               ("Hosts with public IP", f"=COUNTIF('EC2 & Appliances'!F{hr+1}:F{n},\"Yes\")"),
               ("Managed services / other items", f"=COUNTA('Managed Services'!A6:A{5+len(mrows)})")]
    for i, (k, f) in enumerate(metrics, 6):
        s.cell(row=i, column=1, value=k); s.cell(row=i, column=2, value=f)
    s.column_dimensions["A"].width = 38; s.column_dimensions["B"].width = 14
    wb.save(os.path.join(OUT, "ESC_02_Hardware_Inventory.xlsx"))

# -------------------------------------------------------------- Software
def software():
    wb = Workbook()
    readme(wb.active, "Attachment C – Software Inventory", [
        ("Purpose", "Authorized software list for ESC (CM-7(5), CM-8, CM-10). Only software listed here and approved by the ESC CCB may be installed."),
        ("COTS monitoring", f"{len(D.COTS_MONITORING)} items are flagged as COTS cybersecurity monitoring products (column 'COTS Security Monitoring')."),
        ("FIPS", "FIPS column describes how the product meets SC-13. CMVP certificate numbers are intentionally omitted in this synthetic package – verify against the NIST CMVP list for any real use."),
        ("Versions", "Versions are illustrative for a late-2026 baseline and are not vendor statements."),
    ])
    hdr = ["Software ID", "Vendor", "Product", "Version", "Category", "Function in ESC", "COTS Security Monitoring", "License / Quantity", "Deployed On",
           "FIPS 140 / Crypto", "Vendor Support End (est.)", "CCB Approval", "SSDF Attestation on File", "Owner"]
    rows = []
    for s in D.software():
        own = "Cloud Platform Team" if s["category"] in ("Operating system", "Infrastructure as Code", "Image build", "Management agent", "Monitoring agent", "Container orchestration") else "SOC Platform Team"
        if "Tenable" in s["vendor"]: own = "Vulnerability Mgmt Team"
        if "CyberArk" in s["vendor"] or "Yubico" in s["vendor"]: own = "IAM / PAM Team"
        if "Palo Alto" in s["vendor"]: own = "Network Security Team"
        ssdf = "N/A (open source / gov-owned)" if any(x in s["license"] for x in ("Open source", "Government", "PSF", "GPL")) else "Yes"
        rows.append([s["uid"], s["vendor"], s["product"], s["version"], s["category"], s["func"], "Yes" if s["cots"] else "No", s["license"], s["deployed"],
                     s["fips"], s["eol"], s["ccb"], ssdf, own])
    ws, hr = sheet(wb, "Software Inventory", "Attachment C – Software Inventory", hdr, rows,
                   [12, 22, 40, 20, 22, 44, 12, 30, 30, 32, 18, 14, 16, 22], "SW_INV")
    green = PatternFill("solid", fgColor="E6F4EA")
    ws.conditional_formatting.add(f"G{hr+1}:G{hr+len(rows)}", CellIsRule(operator="equal", formula=['"Yes"'], fill=green, font=Font(bold=True, color="1E6B34")))
    wb.save(os.path.join(OUT, "ESC_03_Software_Inventory.xlsx"))

# -------------------------------------------------------------- POA&M
def poam():
    wb = Workbook()
    readme(wb.active, "Attachment D – Plan of Action & Milestones", [
        ("Purpose", "POA&M for ESC per OMB A-130, NIST SP 800-37 (CA-5) and FEA ConMon requirements. Column structure modeled on the FedRAMP POA&M template."),
        ("Status date", f"{D.TODAY:%Y-%m-%d}"),
        ("Remediation SLAs", "High: 30 days · Moderate: 90 days · Low: 180 days (Critical/KEV: 15 days or BOD 22-01 due date, whichever is sooner)"),
        ("Sheets", "Open POA&M Items · Closed POA&M Items · Dashboard"),
        ("Identifiers", "Scanner plugin IDs and finding IDs prefixed 'SYN' are synthetic and do not correspond to real CVEs or vendor plugins."),
    ])
    hdr = ["POA&M ID", "Controls", "Weakness Name", "Weakness Description", "Detector Source", "Weakness Source Identifier", "Asset Identifier",
           "Point of Contact", "Resources Required", "Overall Remediation Plan", "Original Detection Date", "Scheduled Completion Date",
           "Planned Milestones", "Milestone Changes", "Status Date", "Vendor Dependency", "Original Risk Rating", "Adjusted Risk Rating",
           "Risk Adjustment / Justification", "Operational Requirement", "Days Open / to Close", "Overdue?", "Status", "Completion Date", "Comments"]
    widths = [18, 14, 38, 52, 24, 22, 26, 22, 24, 48, 13, 13, 52, 30, 12, 18, 11, 11, 40, 12, 11, 10, 22, 13, 30]
    def rowsfor(items, start):
        out = []
        for k, p in enumerate(items):
            r = start + k
            days = f'=IF(X{r}<>"",X{r}-K{r},O{r}-K{r})'
            overdue = f'=IF(AND(X{r}="",L{r}<O{r}),"YES","No")'
            out.append([p["id"], p["controls"], p["weakness"], p["desc"], p["source"], p["srcid"], p["assets"], p["poc"], p["resources"], p["plan"],
                        p["detected"], p["due"], p["milestones"], p["changes"], D.TODAY, p["vendor"], p["risk"], p["adj"], p.get("adjust", ""),
                        p.get("oprq", "No"), days, overdue, p["status"], p["closed"], p["comments"]])
        return out
    open_items = [p for p in D.POAM if not p["status"].startswith("Closed")]
    closed_items = [p for p in D.POAM if p["status"].startswith("Closed")]
    ws, hr = sheet(wb, "Open POA&M Items", "Attachment D – POA&M – Open Items", hdr, rowsfor(open_items, 6), widths, "POAM_OPEN")
    n = hr + len(open_items)
    red = PatternFill("solid", fgColor="FDE2E1"); amber = PatternFill("solid", fgColor="FFF4D6"); grn = PatternFill("solid", fgColor="E6F4EA")
    for col in ("Q", "R"):
        rng = f"{col}{hr+1}:{col}{n}"
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"High"'], fill=red))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Moderate"'], fill=amber))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Low"'], fill=grn))
    ws.conditional_formatting.add(f"V{hr+1}:V{n}", CellIsRule(operator="equal", formula=['"YES"'], fill=red, font=Font(bold=True, color="9B1C1C")))
    dv = DataValidation(type="list", formula1='"High,Moderate,Low"', allow_blank=True); ws.add_data_validation(dv); dv.add(f"Q{hr+1}:R{n+50}")
    ws2, hr2 = sheet(wb, "Closed POA&M Items", "Attachment D – POA&M – Closed Items", hdr, rowsfor(closed_items, 6), widths, "POAM_CLOSED")
    # dashboard
    d = wb.create_sheet("Dashboard"); banner(d, "POA&M Dashboard", 5)
    O = "'Open POA&M Items'"
    lines = [("Open items", f"=COUNTA({O}!A{hr+1}:A{n})"),
             ("Closed items (this period)", f"=COUNTA('Closed POA&M Items'!A{hr2+1}:A{hr2+len(closed_items)})"),
             ("Open – High (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"High")'),
             ("Open – Moderate (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"Moderate")'),
             ("Open – Low (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"Low")'),
             ("Overdue", f'=COUNTIF({O}!V{hr+1}:V{n},"YES")'),
             ("With vendor dependency", f'=COUNTIF({O}!P{hr+1}:P{n},"Yes*")'),
             ("Operational requirements", f'=COUNTIF({O}!T{hr+1}:T{n},"Yes")'),
             ("Average days open (open items)", f"=ROUND(AVERAGE({O}!U{hr+1}:U{n}),0)")]
    d["A5"], d["B5"] = "Metric", "Value"
    for c in (d["A5"], d["B5"]): c.fill = HDR; c.font = HFONT
    for i, (k, f) in enumerate(lines, 6):
        d.cell(row=i, column=1, value=k); d.cell(row=i, column=2, value=f)
    d.column_dimensions["A"].width = 36; d.column_dimensions["B"].width = 12
    wb.save(os.path.join(OUT, "ESC_04_POAM.xlsx"))

# -------------------------------------------------------------- Baseline
def baseline():
    wb = Workbook()
    rows = D.control_rows()
    readme(wb.active, "Attachment E – Security Control & Configuration Baseline", [
        ("Control baseline", f"NIST SP 800-53 Rev. 5 Moderate baseline (SP 800-53B) as tailored for ESC: {len(rows)} controls/enhancements."),
        ("Tailoring", "PE controls fully inherited from AWS GovCloud (FedRAMP High). AT/PS and AC-18/AC-19 provided as FEA common controls. PT (privacy) family managed via FEA Privacy Program PTA/PIA. PM family is an FEA program-level common control set."),
        ("Configuration baselines", "Per-platform hardening benchmarks (DISA STIG / CIS), automation, scan tooling and current compliance."),
        ("Deviations", "Approved/pending configuration deviations and false positives."),
        ("Sheets", "Control Baseline · Family Summary · Configuration Baselines · Deviations"),
    ])
    hdr = ["Control ID", "Control Name", "Family", "Family Name", "Base / Enhancement", "Origination / Responsibility", "Implementation Status", "Related POA&M", "Implementation Summary", "Assessment Method (SP 800-53A)", "Last Assessed"]
    data = [[r["cid"], r["title"], r["fam"], r["famname"], r["enh"], r["orig"], r["status"], r["poam"], r["narr"],
             "Examine / Interview" if r["orig"].startswith(("Inherited", "Common")) else "Examine / Interview / Test",
             dt.date(2026, 9, 26) if not r["orig"].startswith("Inherited") else "Leveraged (AWS P-ATO)"] for r in rows]
    ws, hr = sheet(wb, "Control Baseline", "Attachment E – NIST SP 800-53 Rev. 5 Moderate Control Baseline (Tailored)", hdr, data,
                   [12, 40, 8, 28, 13, 30, 18, 24, 90, 22, 14], "CTL_BASE")
    n = hr + len(data)
    ws.conditional_formatting.add(f"G{hr+1}:G{n}", CellIsRule(operator="equal", formula=['"Partially Implemented"'], fill=PatternFill("solid", fgColor="FFF4D6")))
    # family summary
    s = wb.create_sheet("Family Summary"); banner(s, "Control Family Summary", 7)
    heads = ["Family", "Family Name", "Total", "Implemented", "Partially Implemented", "Inherited (AWS)", "Common (FEA)", "% Implemented"]
    for i, h in enumerate(heads, 1):
        c = s.cell(row=5, column=i, value=h); c.fill = HDR; c.font = HFONT; c.alignment = Alignment(wrap_text=True)
    CB = "'Control Baseline'"
    for i, (f, name) in enumerate(D.FAMILIES.items(), 6):
        s.cell(row=i, column=1, value=f); s.cell(row=i, column=2, value=name)
        s.cell(row=i, column=3, value=f'=COUNTIF({CB}!C${hr+1}:C${n},A{i})')
        s.cell(row=i, column=4, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!G${hr+1}:G${n},"Implemented")')
        s.cell(row=i, column=5, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!G${hr+1}:G${n},"Partially Implemented")')
        s.cell(row=i, column=6, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!F${hr+1}:F${n},"Inherited*")')
        s.cell(row=i, column=7, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!F${hr+1}:F${n},"Common*")')
        c = s.cell(row=i, column=8, value=f"=IF(C{i}=0,0,D{i}/C{i})"); c.number_format = "0.0%"
    t = 6 + len(D.FAMILIES)
    s.cell(row=t, column=1, value="Total").font = Font(bold=True)
    for col in "CDEFG":
        s[f"{col}{t}"] = f"=SUM({col}6:{col}{t-1})"; s[f"{col}{t}"].font = Font(bold=True)
    s[f"H{t}"] = f"=D{t}/C{t}"; s[f"H{t}"].number_format = "0.0%"; s[f"H{t}"].font = Font(bold=True)
    for col, w in zip("ABCDEFGH", (8, 40, 9, 13, 13, 13, 13, 13)): s.column_dimensions[col].width = w
    cfg_rows = [[a, b, c, d, e, f, g / 100, h, i] for a, b, c, d, e, f, g, h, i in D.CONFIG_BASELINES]
    ws3, hr3 = sheet(wb, "Configuration Baselines", "Attachment E – Configuration (Hardening) Baselines",
                     ["Baseline ID", "Platform", "Benchmark / Standard", "Enforcement Mechanism", "Compliance Scan Tool & Frequency", "Assets Covered", "Compliance Score", "Open Findings / Notes", "Last Scan"],
                     cfg_rows, [18, 30, 44, 36, 36, 10, 12, 44, 10], "CFG_BASE")
    for r in range(hr3 + 1, hr3 + 1 + len(cfg_rows)): ws3[f"G{r}"].number_format = "0.0%"
    sheet(wb, "Deviations", "Attachment E – Configuration Deviations",
          ["Deviation ID", "Baseline", "Setting / Rule", "Rationale", "Compensating Controls", "Approval"], [list(x) for x in D.DEVIATIONS],
          [12, 18, 40, 55, 45, 26], "CFG_DEV")
    wb.save(os.path.join(OUT, "ESC_05_Security_Baseline.xlsx"))

if __name__ == "__main__":
    hardware(); software(); poam(); baseline()
