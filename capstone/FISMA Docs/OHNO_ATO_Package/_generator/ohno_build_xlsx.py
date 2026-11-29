import sys, os, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation
import ohno_data as D

OUT = sys.argv[1]
HDR = PatternFill("solid", fgColor="1F3A5F"); HFONT = Font(bold=True, color="FFFFFF", size=10)
WRAP = Alignment(wrap_text=True, vertical="top"); THIN = Side(style="thin", color="BFC7D1"); BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
RED = PatternFill("solid", fgColor="FDE2E1"); AMBER = PatternFill("solid", fgColor="FFF4D6"); GREEN = PatternFill("solid", fgColor="E6F4EA")

def banner(ws, title, ncols):
    ws["A1"] = D.BANNER; ws["A1"].font = Font(bold=True, color="C53030", size=10)
    ws["A2"] = title; ws["A2"].font = Font(bold=True, size=14, color="1F3A5F")
    ws["A3"] = f"{D.SYSTEM['name']} ({D.SYSTEM['acronym']}) · {D.SYSTEM['uid']} · FIPS 199: MODERATE · On-premises (PDC-1 / APS-2) · Status date {D.TODAY:%Y-%m-%d}"
    ws["A3"].font = Font(italic=True, size=9, color="555555")
    for r in (1, 2, 3): ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=min(max(ncols, 2), 12))

def sheet(wb, name, title, headers, rows, widths, tname, first=False):
    ws = wb.active if first else wb.create_sheet(name); ws.title = name
    banner(ws, title, len(headers)); hr = 5
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=hr, column=i, value=h); c.fill = HDR; c.font = HFONT; c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = BOX
    for ri, row in enumerate(rows, hr + 1):
        for ci, v in enumerate(row, 1):
            c = ws.cell(row=ri, column=ci, value=v); c.alignment = WRAP; c.border = BOX; c.font = Font(size=9)
            if isinstance(v, dt.date): c.number_format = "yyyy-mm-dd"
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[hr].height = 32; ws.freeze_panes = ws.cell(row=hr + 1, column=2)
    t = Table(displayName=tname, ref=f"A{hr}:{get_column_letter(len(headers))}{hr + len(rows)}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
    ws.sheet_view.zoomScale = 90
    return ws, hr

def readme(ws, title, lines):
    ws.title = "README"; banner(ws, title, 6)
    for i, (k, v) in enumerate(lines, 5):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True, size=10)
        c = ws.cell(row=i, column=2, value=v); c.alignment = WRAP; c.font = Font(size=10)
    ws.column_dimensions["A"].width = 28; ws.column_dimensions["B"].width = 110

def metrics(wb, title, lines):
    s = wb.create_sheet("Summary"); banner(s, title, 4)
    s["A5"], s["B5"] = "Metric", "Value"
    for c in (s["A5"], s["B5"]): c.fill = HDR; c.font = HFONT
    for i, (k, f) in enumerate(lines, 6):
        s.cell(row=i, column=1, value=k); c = s.cell(row=i, column=2, value=f)
        if isinstance(f, str) and "/" in f and f.startswith("=ROUND") is False and "%" in k: c.number_format = "0.0%"
    s.column_dimensions["A"].width = 42; s.column_dimensions["B"].width = 14
    return s

def hardware():
    wb = Workbook()
    readme(wb.active, "Attachment B – Hardware Inventory (Physical & Virtual)", [
        ("Purpose", "Integrated inventory of all OHNO physical hardware and virtual machines (CM-8), reconciled monthly against Cisco Intersight PVA, Catalyst Center, vCenter, ISE, MECM and the ServiceNow CMDB."),
        ("Scope", "OHNO racks at PDC-1 (Data Hall A) and APS-2, HQ campus network equipment, and privileged access workstations. Facility equipment (UPS, PDUs, CRAC, PACS) is owned by FEA Office of Facilities and is excluded."),
        ("Pooled lines", "Wireless APs and PAWs are inventoried as pooled lines with quantities; per-device serials are maintained in Catalyst Center and MECM respectively."),
        ("Tenant VMs", "Tenant application VMs on OHNO-PROD-CL01 are inventoried by each tenant system and are outside the OHNO boundary."),
        ("Sheets", "Physical Hardware · Virtual Machines · Summary"),
        ("Data", "ALL VALUES ARE SYNTHETIC. Serial numbers, asset tags and contract numbers are fabricated."),
    ])
    hdr = ["Unique Asset ID", "Hostname", "Asset Type", "Manufacturer", "Model", "Serial Number (synthetic)", "FEA Asset Tag", "Quantity", "Firmware / OS Version",
           "Management IP", "Site", "Location (Room / Rack / RU)", "Function", "FIPS 140 Mode", "Vendor Support Contract", "End of Support", "Authenticated Scan",
           "Baseline Configuration", "Owner / Admin Team"]
    def bl(p):
        m = p["model"]
        if "C3850" in m: return "Excluded – EoS (DR-OHNO-003)"
        if "UCS" in m or "UCSX" in m or "UCSC" in m: return "OHNO-BL-UCS-v1"
        if "N9K" in m: return "OHNO-BL-NXOS-v2"
        if "FPR" in m or "FMC" in m: return "OHNO-BL-FTD-v1"
        if "SNS" in m: return "OHNO-BL-ISE-v1"
        if "AFF" in m: return "OHNO-BL-ONTAP-v1"
        if p["mfr"] == "Cisco": return "OHNO-BL-IOSXE-v3"
        if p["mfr"] == "Dell": return "FEA PAW image v3 (Win11 STIG)"
        return "Vendor hardening guide"
    rows = [[p["uid"], p["host"], p["typ"], p["mfr"], p["model"], p["serial"] if p["qty"] == 1 else "Multiple – see Catalyst Center/MECM", p["tag"] if p["qty"] == 1 else "Multiple",
             p["qty"], p["fw"], p["ip"], p["site"], p["loc"], p["func"], p["fips"], p["support"], p["eos"],
             "Yes (SSH/API)" if p["mfr"] in ("Cisco", "NetApp") and "pool" not in p["host"] and "chx" not in p["host"] else ("Yes (agent/SMB)" if "paw" in p["host"] else "N/A"),
             bl(p), p["owner"]] for p in D.physical()]
    ws, hr = sheet(wb, "Physical Hardware", "Attachment B – Physical Hardware Inventory", hdr, rows,
                   [14, 20, 20, 12, 36, 20, 14, 9, 40, 18, 9, 26, 42, 18, 34, 20, 14, 26, 18], "HW_PHYS")
    n = hr + len(rows)
    ws.conditional_formatting.add(f"P{hr+1}:P{n}", CellIsRule(operator="equal", formula=['"LDoS 2025-10-31 (EXPIRED)"'], fill=RED, font=Font(bold=True, color="9B1C1C")))
    vhdr = ["Unique Asset ID", "Hostname / DNS Name", "Operating System", "Cluster / Platform", "IPv4 Address", "Function", "vCPU", "RAM (GB)", "Primary Software",
            "Baseline Configuration", "Power State", "Authenticated Scan", "CrowdStrike / Splunk UF", "Owner / Admin Team"]
    vrows = [[v["uid"], f"{v['host']}.fea.example.gov", v["os"], v["cl"], v["ip"], v["func"], v["cpu"] or "—", v["ram"] or "—", v["sw"], v["baseline"], v["status"],
              "Yes" if "SVM" not in v["os"] else "Yes (ONTAP API)", "Installed" if ("Windows" in v["os"] or "Red Hat" in v["os"]) else "N/A (appliance)", v["owner"]] for v in D.vms()]
    ws2, hr2 = sheet(wb, "Virtual Machines", "Attachment B – Virtual Machines & Logical Servers", vhdr, vrows,
                     [14, 32, 40, 18, 18, 52, 7, 9, 36, 36, 18, 14, 18, 22], "HW_VM")
    m = hr2 + len(vrows)
    metrics(wb, "Inventory Summary", [
        ("Physical inventory lines", f"=COUNTA('Physical Hardware'!A{hr+1}:A{n})"),
        ("Physical devices (sum of quantity)", f"=SUM('Physical Hardware'!H{hr+1}:H{n})"),
        ("Cisco devices (sum of quantity)", f"=SUMIF('Physical Hardware'!D{hr+1}:D{n},\"Cisco\",'Physical Hardware'!H{hr+1}:H{n})"),
        ("UCS compute nodes (X210c M7)", f"=COUNTIF('Physical Hardware'!C{hr+1}:C{n},\"Compute node\")"),
        ("Devices at PDC-1 (lines)", f"=COUNTIF('Physical Hardware'!K{hr+1}:K{n},\"PDC-1\")"),
        ("Devices at APS-2 (lines)", f"=COUNTIF('Physical Hardware'!K{hr+1}:K{n},\"APS-2\")"),
        ("HQ campus devices (sum of quantity)", f"=SUMIF('Physical Hardware'!K{hr+1}:K{n},\"HQ\",'Physical Hardware'!H{hr+1}:H{n})"),
        ("Devices past end of support (lines)", f"=COUNTIF('Physical Hardware'!P{hr+1}:P{n},\"*EXPIRED*\")"),
        ("Virtual machines / logical servers", f"=COUNTA('Virtual Machines'!A{hr2+1}:A{m})"),
        ("Windows Server VMs", f"=COUNTIF('Virtual Machines'!C{hr2+1}:C{m},\"Windows Server*\")"),
        ("RHEL VMs", f"=COUNTIF('Virtual Machines'!C{hr2+1}:C{m},\"Red Hat*\")"),
    ])
    wb.save(os.path.join(OUT, "OHNO_02_Hardware_Inventory.xlsx"))

def software():
    wb = Workbook()
    readme(wb.active, "Attachment C – Software Inventory", [
        ("Purpose", "Authorized software list for OHNO (CM-7(5), CM-8, CM-10). Only CCB-approved software listed here may be installed on OHNO components."),
        ("COTS operational software", f"{len(D.OPS_COTS)} items flagged as COTS operational software, of which {len(D.MS365)} are Microsoft 365 / Microsoft messaging components."),
        ("Common-control software", "CrowdStrike Falcon, Splunk forwarders and the Nessus scanner are provided and licensed by ESC (FEA-OCIO-ESC-0427)."),
        ("FIPS", "CMVP certificate numbers are intentionally omitted in this synthetic package – verify against the NIST CMVP list for any real use."),
        ("Versions", "Versions are illustrative for a late-2026 baseline and are not vendor statements."),
    ])
    hdr = ["Software ID", "Vendor", "Product", "Version", "Category", "Function in OHNO", "COTS Operational", "Microsoft 365 / Messaging", "License / Quantity",
           "Deployed On", "FIPS 140 / Crypto", "Vendor Support End (est.)", "CCB Approval"]
    rows = [[s["uid"], s["vendor"], s["product"], s["version"], s["category"], s["func"], "Yes" if s["ops"] else "No", "Yes" if s["ms365"] else "No",
             s["license"], s["deployed"], s["fips"], s["eol"], s["ccb"]] for s in D.software()]
    ws, hr = sheet(wb, "Software Inventory", "Attachment C – Software Inventory", hdr, rows, [12, 20, 42, 24, 22, 46, 11, 12, 30, 32, 30, 22, 16], "SW_INV")
    n = hr + len(rows)
    for col in "GH":
        ws.conditional_formatting.add(f"{col}{hr+1}:{col}{n}", CellIsRule(operator="equal", formula=['"Yes"'], fill=GREEN, font=Font(bold=True, color="1E6B34")))
    ws.conditional_formatting.add(f"L{hr+1}:L{n}", CellIsRule(operator="equal", formula=['"2025-10-14 (ENDED)"'], fill=RED))
    ws.conditional_formatting.add(f"L{hr+1}:L{n}", CellIsRule(operator="equal", formula=['"2025-10-31 (ENDED)"'], fill=RED))
    wb.save(os.path.join(OUT, "OHNO_03_Software_Inventory.xlsx"))

def poam():
    wb = Workbook()
    readme(wb.active, "Attachment D – Plan of Action & Milestones", [
        ("Purpose", "POA&M for OHNO per OMB A-130 and NIST SP 800-37 (CA-5). Column structure modeled on the FedRAMP POA&M template."),
        ("Status date", f"{D.TODAY:%Y-%m-%d}"),
        ("Remediation SLAs", "Critical: 15 days · High: 30 days · Moderate: 90 days · Low: 180 days (KEV per BOD 22-01)"),
        ("Sheets", "Open POA&M Items · Closed POA&M Items · Dashboard"),
        ("Identifiers", "Finding IDs prefixed 'SYN' are synthetic. CVE-2025-23120 (Veeam) is a real, publicly disclosed vulnerability used for realism."),
    ])
    hdr = ["POA&M ID", "Controls", "Weakness Name", "Weakness Description", "Detector Source", "Weakness Source Identifier", "Asset Identifier", "Point of Contact",
           "Resources Required", "Overall Remediation Plan", "Original Detection Date", "Scheduled Completion Date", "Planned Milestones", "Milestone Changes",
           "Status Date", "Vendor Dependency", "Original Risk Rating", "Adjusted Risk Rating", "Risk Adjustment / Justification", "Operational Requirement",
           "Days Open / to Close", "Overdue?", "Status", "Completion Date", "Comments"]
    widths = [19, 14, 40, 52, 26, 24, 28, 24, 26, 48, 13, 13, 52, 32, 12, 18, 11, 11, 40, 12, 11, 10, 24, 13, 32]
    def rowsfor(items):
        out = []
        for k, p in enumerate(items):
            r = 6 + k
            out.append([p["id"], p["controls"], p["weakness"], p["desc"], p["source"], p["srcid"], p["assets"], p["poc"], p["resources"], p["plan"],
                        p["detected"], p["due"], p["milestones"], p["changes"], D.TODAY, p["vendor"], p["risk"], p["adj"], p.get("adjust", ""), p.get("oprq", "No"),
                        f'=IF(X{r}<>"",X{r}-K{r},O{r}-K{r})', f'=IF(AND(X{r}="",L{r}<O{r}),"YES","No")', p["status"], p["closed"], p["comments"]])
        return out
    op = [p for p in D.POAM if not p["status"].startswith("Closed")]; cl = [p for p in D.POAM if p["status"].startswith("Closed")]
    ws, hr = sheet(wb, "Open POA&M Items", "Attachment D – POA&M – Open Items", hdr, rowsfor(op), widths, "POAM_OPEN")
    n = hr + len(op)
    for col in ("Q", "R"):
        rng = f"{col}{hr+1}:{col}{n}"
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Critical"'], fill=PatternFill("solid", fgColor="F8B4B4"), font=Font(bold=True)))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"High"'], fill=RED))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Moderate"'], fill=AMBER))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Low"'], fill=GREEN))
    ws.conditional_formatting.add(f"V{hr+1}:V{n}", CellIsRule(operator="equal", formula=['"YES"'], fill=RED, font=Font(bold=True, color="9B1C1C")))
    dv = DataValidation(type="list", formula1='"Critical,High,Moderate,Low"', allow_blank=True); ws.add_data_validation(dv); dv.add(f"Q{hr+1}:R{n+50}")
    ws2, hr2 = sheet(wb, "Closed POA&M Items", "Attachment D – POA&M – Closed Items", hdr, rowsfor(cl), widths, "POAM_CLOSED")
    d = wb.create_sheet("Dashboard"); banner(d, "POA&M Dashboard", 5)
    O = "'Open POA&M Items'"
    lines = [("Open items", f"=COUNTA({O}!A{hr+1}:A{n})"), ("Closed items (this period)", f"=COUNTA('Closed POA&M Items'!A{hr2+1}:A{hr2+len(cl)})"),
             ("Open – Critical (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"Critical")'), ("Open – High (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"High")'),
             ("Open – Moderate (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"Moderate")'), ("Open – Low (adjusted)", f'=COUNTIF({O}!R{hr+1}:R{n},"Low")'),
             ("Overdue", f'=COUNTIF({O}!V{hr+1}:V{n},"YES")'), ("With vendor dependency", f'=COUNTIF({O}!P{hr+1}:P{n},"Yes*")'),
             ("Risk adjustments requested", f'=COUNTIF({O}!S{hr+1}:S{n},"?*")'), ("Average days open (open items)", f"=ROUND(AVERAGE({O}!U{hr+1}:U{n}),0)")]
    d["A5"], d["B5"] = "Metric", "Value"
    for c in (d["A5"], d["B5"]): c.fill = HDR; c.font = HFONT
    for i, (k, f) in enumerate(lines, 6): d.cell(row=i, column=1, value=k); d.cell(row=i, column=2, value=f)
    d.column_dimensions["A"].width = 36; d.column_dimensions["B"].width = 12
    wb.save(os.path.join(OUT, "OHNO_04_POAM.xlsx"))

def baseline():
    wb = Workbook(); rows = D.control_rows()
    readme(wb.active, "Attachment E – Security Control & Configuration Baseline", [
        ("Control baseline", f"NIST SP 800-53 Rev. 5 Moderate baseline (SP 800-53B) as tailored for OHNO: {len(rows)} controls/enhancements."),
        ("Common control providers", "FEA Office of Facilities (PE), FEA OCIO enterprise programs (PS, AT, PL-4, policy), ESC – FEA-OCIO-ESC-0427 (SIEM, EDR, vulnerability scanning). Microsoft 365 GCC High provides inherited controls for the SaaS portion of collaboration and identity."),
        ("Tailoring", "PT (privacy) family managed via FEA Privacy Program PTA/PIA; PM family is FEA program-level."),
        ("Configuration baselines", "Per-platform hardening benchmarks (DISA STIG / CISA SCuBA / vendor), enforcement, scan tooling and compliance."),
        ("Sheets", "Control Baseline · Family Summary · Configuration Baselines · Deviations"),
    ])
    hdr = ["Control ID", "Control Name", "Family", "Family Name", "Base / Enhancement", "Origination / Responsibility", "Implementation Status", "Related POA&M",
           "Implementation Summary", "Assessment Method (SP 800-53A)", "Last Assessed"]
    data = [[r["cid"], r["title"], r["fam"], r["famname"], r["enh"], r["orig"], r["status"], r["poam"], r["narr"],
             "Examine / Interview" if r["orig"].startswith("Common") else "Examine / Interview / Test", dt.date(2026, 9, 29)] for r in rows]
    ws, hr = sheet(wb, "Control Baseline", "Attachment E – NIST SP 800-53 Rev. 5 Moderate Control Baseline (Tailored)", hdr, data,
                   [12, 40, 8, 28, 13, 34, 18, 26, 90, 22, 14], "CTL_BASE")
    n = hr + len(data)
    ws.conditional_formatting.add(f"G{hr+1}:G{n}", CellIsRule(operator="equal", formula=['"Partially Implemented"'], fill=AMBER))
    s = wb.create_sheet("Family Summary"); banner(s, "Control Family Summary", 8)
    heads = ["Family", "Family Name", "Total", "Implemented", "Partially Implemented", "Common (provider)", "Hybrid", "% Implemented"]
    for i, h in enumerate(heads, 1):
        c = s.cell(row=5, column=i, value=h); c.fill = HDR; c.font = HFONT; c.alignment = Alignment(wrap_text=True)
    CB = "'Control Baseline'"
    for i, (f, name) in enumerate(D.FAMILIES.items(), 6):
        s.cell(row=i, column=1, value=f); s.cell(row=i, column=2, value=name)
        s.cell(row=i, column=3, value=f'=COUNTIF({CB}!C${hr+1}:C${n},A{i})')
        s.cell(row=i, column=4, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!G${hr+1}:G${n},"Implemented")')
        s.cell(row=i, column=5, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!G${hr+1}:G${n},"Partially Implemented")')
        s.cell(row=i, column=6, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!F${hr+1}:F${n},"Common*")')
        s.cell(row=i, column=7, value=f'=COUNTIFS({CB}!C${hr+1}:C${n},A{i},{CB}!F${hr+1}:F${n},"Hybrid*")')
        c = s.cell(row=i, column=8, value=f"=IF(C{i}=0,0,D{i}/C{i})"); c.number_format = "0.0%"
    t = 6 + len(D.FAMILIES); s.cell(row=t, column=1, value="Total").font = Font(bold=True)
    for col in "CDEFG": s[f"{col}{t}"] = f"=SUM({col}6:{col}{t-1})"; s[f"{col}{t}"].font = Font(bold=True)
    s[f"H{t}"] = f"=D{t}/C{t}"; s[f"H{t}"].number_format = "0.0%"; s[f"H{t}"].font = Font(bold=True)
    for col, w in zip("ABCDEFGH", (8, 40, 9, 13, 13, 14, 10, 13)): s.column_dimensions[col].width = w
    cfg = [[a, b, c, d, e, f, g / 100, h, i] for a, b, c, d, e, f, g, h, i in D.CONFIG_BASELINES]
    ws3, hr3 = sheet(wb, "Configuration Baselines", "Attachment E – Configuration (Hardening) Baselines",
                     ["Baseline ID", "Platform", "Benchmark / Standard", "Enforcement Mechanism", "Compliance Scan Tool & Frequency", "Assets Covered", "Compliance Score", "Open Findings / Notes", "Last Scan"],
                     cfg, [18, 32, 46, 36, 36, 10, 12, 44, 10], "CFG_BASE")
    for r in range(hr3 + 1, hr3 + 1 + len(cfg)): ws3[f"G{r}"].number_format = "0.0%"
    sheet(wb, "Deviations", "Attachment E – Configuration Deviations", ["Deviation ID", "Baseline", "Setting / Rule", "Rationale", "Compensating Controls", "Approval"],
          [list(x) for x in D.DEVIATIONS], [13, 18, 42, 55, 45, 30], "CFG_DEV")
    wb.save(os.path.join(OUT, "OHNO_05_Security_Baseline.xlsx"))

if __name__ == "__main__":
    hardware(); software(); poam(); baseline()
