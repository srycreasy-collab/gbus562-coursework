import sys, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import esc_data as D

OUT = sys.argv[1]
NAVY = RGBColor(0x1F, 0x3A, 0x5F)

# ---------------------------------------------------------------- diagram
def diagram(path):
    fig, ax = plt.subplots(figsize=(13, 8.2), dpi=160)
    ax.set_xlim(0, 130); ax.set_ylim(0, 82); ax.axis("off")
    def box(x, y, w, h, label, fc="#FFFFFF", ec="#1F3A5F", fs=7.5, bold=False, ls="-", lw=1.2, va="center"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8", fc=fc, ec=ec, lw=lw, ls=ls))
        ty = y + h / 2 if va == "center" else y + h - 1.6
        ax.text(x + w / 2, ty, label, ha="center", va="center" if va == "center" else "top", fontsize=fs, weight="bold" if bold else "normal", wrap=True)
    def arrow(x1, y1, x2, y2, label="", color="#444"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="<->", color=color, lw=1.2))
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.2, label, fontsize=6.0, color=color, ha="center", bbox=dict(fc="white", ec="none", pad=0.6))

    ax.text(65, 80.5, "ESC Authorization Boundary – AWS GovCloud (US) – SYNTHETIC", ha="center", fontsize=12, weight="bold", color="#1F3A5F")
    # external
    box(1, 56, 19, 18, "FEA Enterprise Network\n(TIC 3.0 Access Point)\n\nSOC analysts on GFE\n(PIV, always-on VPN)\n\nAgency log sources\n(~38k endpoints, UF/syslog)", fc="#EEF2F7", fs=7)
    box(1, 32, 19, 18, "External FedRAMP SaaS\n(leveraged)\n\nCrowdStrike Falcon GovCloud\nWiz for Gov\nGitLab Dedicated\nServiceNow (agency)\nCISA AIS / CDM", fc="#FFF6E5", ec="#B7791F", fs=7)
    box(1, 8, 19, 18, "FEA Identity Services\n\nEntra ID (PIV CBA)\nSAML 2.0 / OIDC\nSCIM provisioning", fc="#EEF2F7", fs=7)
    # boundary
    ax.add_patch(FancyBboxPatch((24, 2), 104, 75, boxstyle="round,pad=0.3,rounding_size=1.2", fc="none", ec="#C53030", lw=2.2, ls="--"))
    ax.text(26, 75.3, "ESC Authorization Boundary", color="#C53030", fontsize=8.5, weight="bold")
    # region west
    ax.add_patch(FancyBboxPatch((26, 18), 76, 56, boxstyle="round,pad=0.2", fc="#F7FAFC", ec="#2B6CB0", lw=1.2))
    ax.text(27.5, 72.2, "us-gov-west-1 (primary) – AWS Organizations / Control Tower – 3 AZs", fontsize=7.5, color="#2B6CB0", weight="bold")
    # network account
    box(28, 55, 22, 15, "esc-network\nInspection VPC 10.10.0.0/22\n\nDirect Connect 2×10G (MACsec)\nTransit Gateway\nGWLB → Palo Alto VM-Series ×4\nNAT GW (egress FQDN filter)", fc="#E6FFFA", ec="#2C7A7B", fs=6.6)
    # prod account
    box(53, 22, 47, 48, "", fc="#FFFFFF", ec="#2B6CB0")
    ax.text(76.5, 68.5, "esc-prod – vpc-prod-sec 10.40.0.0/16", ha="center", fontsize=7.5, weight="bold", color="#2B6CB0")
    box(55, 55, 21, 11, "Splunk Enterprise 10.0 + ES 8.1\nSHC ×3, ES SH, IDX ×6\nCM, Deployer, HF ×2", fc="#EBF8FF", fs=6.6)
    box(78, 55, 20, 11, "Splunk SOAR 6.4\nInternal ALB + AWS WAF\nESC Portal on EKS 1.33", fc="#EBF8FF", fs=6.6)
    box(55, 41, 21, 11, "Tenable Security Center 6.6\nNessus scanners ×3\nNessus Network Monitor", fc="#EBF8FF", fs=6.6)
    box(78, 41, 20, 11, "CyberArk PAM 14.6\nVault, PVWA ×2, CPM ×2\nPSM ×2, PSMP", fc="#EBF8FF", fs=6.6)
    box(55, 25, 43, 13, "Data tier\nRDS PostgreSQL 16 (Multi-AZ) · S3 SmartStore (SSE-KMS)\nEBS (KMS CMK) · Interface VPC endpoints (FIPS)\nCrowdStrike sensor on every host · SSM · AWS Backup", fc="#F0FFF4", ec="#2F855A", fs=6.6)
    # security/shared
    box(28, 37, 22, 15, "esc-security (delegated admin)\nGuardDuty · Security Hub\nConfig · Inspector · Macie\nIAM Access Analyzer", fc="#FAF5FF", ec="#6B46C1", fs=6.6)
    box(28, 20, 22, 14, "esc-shared-svcs\nAWS Managed Microsoft AD\nPanorama · Image Builder\nECR · Secrets Manager", fc="#FAF5FF", ec="#6B46C1", fs=6.6)
    # log archive / mgmt / dev / DR
    box(104, 56, 22, 15, "esc-log-archive\nS3 Object Lock (compliance)\nCloudTrail org trail\nVPC Flow / Config / ALB logs", fc="#FFF5F5", ec="#C53030", fs=6.6)
    box(104, 38, 22, 15, "esc-org-mgmt\nIAM Identity Center\nSCPs / Control Tower\nKMS CMKs (FIPS 140-3 L3)", fc="#FFF5F5", ec="#C53030", fs=6.6)
    box(104, 21, 22, 14, "esc-devtest\nvpc 10.60.0.0/18\n(no production data)", fc="#F7FAFC", fs=6.6)
    box(26, 4, 100, 11, "us-gov-east-1 – esc-dr (warm standby): Splunk IDX ×2 + ES SH · CyberArk DR Vault · S3 CRR · AWS Backup cross-region copies · Terraform redeployable", fc="#FEFCBF", ec="#B7791F", fs=7)
    arrow(20, 65, 28, 63, "DX / IPsec")
    arrow(50, 62, 55, 62, "TGW")
    arrow(20, 41, 28, 58, "TLS 443 egress")
    arrow(20, 17, 28, 27, "SAML/SCIM")
    arrow(98, 62, 104, 63, "logs")
    arrow(76, 22, 76, 15, "CRR / backup copy")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)

# ---------------------------------------------------------------- docx helpers
def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trPr.append(el)

def table(doc, headers, rows, widths=None, fs=8.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(fs); r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, "1F3A5F")
    repeat_header(t.rows[0])
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run("" if v is None else str(v)); run.font.size = Pt(fs)
            if ri % 2: shade(cells[i], "F2F5F9")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t

def kv(doc, pairs, w=(2.2, 4.8)):
    t = doc.add_table(rows=0, cols=2); t.style = "Table Grid"
    for k, v in pairs:
        c = t.add_row().cells
        c[0].text = ""; r = c[0].paragraphs[0].add_run(k); r.bold = True; r.font.size = Pt(9); shade(c[0], "E8EEF5")
        c[1].text = ""; r = c[1].paragraphs[0].add_run(v); r.font.size = Pt(9)
        c[0].width = Inches(w[0]); c[1].width = Inches(w[1])
    doc.add_paragraph()

def para(doc, text, bold=False, italic=False, size=10):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size); return p

def header_footer(section):
    hp = section.header.paragraphs[0]; hp.text = ""
    r = hp.add_run(D.BANNER); r.font.size = Pt(8); r.bold = True; r.font.color.rgb = RGBColor(0xC5, 0x30, 0x30)
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp = section.footer.paragraphs[0]; fp.text = ""
    r = fp.add_run("ESC System Security Plan v1.0 · SYNTHETIC · Page ")
    r.font.size = Pt(8)
    # page field
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        run = fp.add_run(); run.font.size = Pt(8)
        if tag:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), tag); run._r.append(f)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------------------------------------------------------------- build
def build():
    img = os.path.join(os.path.dirname(OUT), "_esc_boundary.png")
    diagram(img)
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    for lvl, sz in ((1, 15), (2, 12.5), (3, 11)):
        h = doc.styles[f"Heading {lvl}"]; h.font.color.rgb = NAVY; h.font.size = Pt(sz); h.font.name = "Calibri"
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Inches(0.8)
    header_footer(sec)

    # Cover
    for _ in range(4): doc.add_paragraph()
    p = para(doc, "Federal Example Agency", bold=True, size=14); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(doc, "Office of the Chief Information Officer – Cybersecurity Operations Division", size=11); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    p = para(doc, "SYSTEM SECURITY PLAN", bold=True, size=26); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(doc, "Enterprise System Cybersecurity (ESC)", bold=True, size=18); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(doc, f"System ID {D.SYSTEM['uid']}  ·  FIPS 199 Categorization: MODERATE", size=11); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = para(doc, "Hosted in AWS GovCloud (US)  ·  NIST SP 800-53 Rev. 5 Moderate Baseline", size=11); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    p = para(doc, f"Version 1.0  ·  {D.TODAY:%B %d, %Y}", size=11); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    p = para(doc, "Prepared in accordance with FISMA 2014 (44 U.S.C. § 3551 et seq.), OMB Circular A-130, NIST SP 800-18 Rev. 1, NIST SP 800-37 Rev. 2 and NIST SP 800-53 Rev. 5.", italic=True, size=9); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    p = para(doc, "NOTICE: This entire document package is SYNTHETIC. The agency, system, people, account numbers, IP addresses, findings and identifiers are fictional and were generated for training and demonstration purposes. Product names are used only to illustrate a realistic technology stack; versions are illustrative.", bold=True, size=9)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    # Document control
    doc.add_heading("Document Revision History", 1)
    table(doc, ["Date", "Version", "Description", "Author"], [
        ("2026-04-14", "0.1", "Initial draft; FIPS 199 categorization approved", "P. Natarajan (ISSO)"),
        ("2026-07-31", "0.8", "Control implementation statements complete; submitted for SCA", "P. Natarajan / M. Lindqvist"),
        ("2026-10-16", "0.9", "Updated per Security Assessment Report findings", "P. Natarajan"),
        (f"{D.TODAY:%Y-%m-%d}", "1.0", "Final for authorization decision package", "P. Natarajan; reviewed by D. Brightwater (ISSM)"),
    ], widths=[1.0, 0.7, 3.6, 1.8])
    doc.add_heading("Approvals", 1)
    para(doc, "By signing below, the System Owner attests that the information in this plan is accurate and that the controls described are implemented as stated, except where identified in the Plan of Action and Milestones.")
    table(doc, ["Role", "Name", "Signature", "Date"], [
        ("System Owner", "Raymond Okafor", "", ""), ("ISSM", "Daniel Brightwater", "", ""),
        ("CISO", "Helen Takahashi", "", ""), ("Authorizing Official", "Dr. Miriam Castellano", "", "")], widths=[1.6, 1.8, 2.3, 1.2])
    doc.add_heading("ATO Package Contents", 1)
    table(doc, ["Attachment", "Document", "File"], [
        ("A", "System Security Plan (this document)", "ESC_01_System_Security_Plan.docx"),
        ("B", "Hardware & Virtual Asset Inventory", "ESC_02_Hardware_Inventory.xlsx"),
        ("C", "Software Inventory", "ESC_03_Software_Inventory.xlsx"),
        ("D", "Plan of Action & Milestones (POA&M)", "ESC_04_POAM.xlsx"),
        ("E", "Security Control & Configuration Baseline", "ESC_05_Security_Baseline.xlsx"),
        ("Ref.", "Referenced, not included: ISCP v1.1, IRP v2.0, CMP v1.2, PTA/PIA, SAP/SAR (Northwind Assurance Group), ISAs", "Maintained in FEA GRC tool"),
    ], widths=[0.8, 3.9, 2.4])
    doc.add_page_break()

    # 1 System identification
    doc.add_heading("1. Information System Name and Identifier", 1)
    s = D.SYSTEM
    kv(doc, [("System Name", f"{s['name']} ({s['acronym']})"), ("Unique Identifier", s["uid"]), ("Owning Organization", f"{s['agency']} – {s['component']}"),
             ("System Type", s["type"]), ("Hosting", s["cloud"]), ("Operational Status", s["status"]),
             ("Security Control Baseline", s["baseline"]), ("Digital Identity (SP 800-63)", s["eauth"]), ("User Population", s["users"])])

    doc.add_heading("2. Security Categorization (FIPS 199)", 1)
    para(doc, "ESC was categorized using FIPS 199 and NIST SP 800-60 Vol. II. The high-water mark across all information types is MODERATE for confidentiality, integrity and availability; the overall system categorization is MODERATE. Categorization was approved by the AO on 2026-04-14.")
    rows = []
    for code, name, c, i, a, adj, just in D.INFO_TYPES:
        rows.append((code, name, c, i, a if not adj else f"{a} → {adj}", just))
    table(doc, ["SP 800-60 ID", "Information Type", "C", "I", "A", "Adjustment Rationale"], rows, widths=[0.8, 1.5, 0.75, 0.75, 1.0, 2.6], fs=8)
    kv(doc, [("Confidentiality", "MODERATE"), ("Integrity", "MODERATE"), ("Availability", "MODERATE"), ("FIPS 199 Overall Impact", "MODERATE")])

    doc.add_heading("3. Information System Owner and Key Contacts", 1)
    table(doc, ["Role", "Name", "Title", "E-mail", "Phone"], D.CONTACTS, widths=[1.5, 1.4, 1.5, 1.9, 0.9], fs=7.5)
    doc.add_heading("4. Assignment of Security Responsibility", 1)
    para(doc, "The System Owner is accountable for the security of ESC. The ISSO (Priya Natarajan) is responsible for day-to-day security operations, continuous monitoring, POA&M management and coordination with the ISSM. The ISSM (Daniel Brightwater) provides programmatic oversight for all CSOD systems and reports to the CISO. The AO accepts residual risk on behalf of FEA.")

    doc.add_heading("5. Leveraged Authorizations and External Services", 1)
    table(doc, ["Service", "Provider", "Authorization", "Use in ESC", "Responsibility Model"], [
        ("AWS GovCloud (US) IaaS/PaaS", "Amazon Web Services", "FedRAMP High P-ATO (JAB)", "All compute, storage, network, KMS, security services", "Shared – see AWS Customer Responsibility Matrix"),
        ("CrowdStrike Falcon (GovCloud)", "CrowdStrike, Inc.", "FedRAMP High (agency ATO leveraged)", "EDR/NGAV, Spotlight, Discover, Identity Protection", "Customer configures prevention policies, RBAC, API clients"),
        ("Wiz for Gov", "Wiz, Inc.", "FedRAMP authorized (Moderate or higher)", "CNAPP/CSPM via read-only cross-account role", "Customer manages roles, projects, policies"),
        ("GitLab Dedicated for Government", "GitLab Inc.", "FedRAMP authorized (Moderate)", "Source control, detection-as-code, CI/CD", "Customer manages users, protected branches, runners"),
        ("ServiceNow ITSM/SecOps", "FEA OCIO (agency tenant)", "Separate FEA ATO (FEA-OCIO-ITSM-0012)", "Incident, change, vulnerability ticketing", "Governed by ISA-ESC-004"),
    ], widths=[1.5, 1.2, 1.4, 1.6, 1.5], fs=7.5)

    doc.add_heading("6. General System Description", 1)
    doc.add_heading("6.1 Purpose and Function", 2)
    para(doc, "ESC is FEA's enterprise cybersecurity monitoring and operations platform. It provides the 24×7 Security Operations Center (SOC) with centralized security information and event management (SIEM), security orchestration, automation and response (SOAR), endpoint detection and response (EDR), vulnerability management, network threat prevention, cloud security posture management and privileged access management. ESC ingests approximately 2.4 TB/day of security telemetry from ~38,000 FEA endpoints and 140 agency applications, supports FEA compliance with OMB M-21-31 (event logging maturity), BOD 22-01 (KEV remediation), BOD 23-01 (asset visibility) and CISA CDM reporting, and supports the FEA zero-trust strategy (OMB M-22-09).")
    doc.add_heading("6.2 COTS Cybersecurity Monitoring Capabilities", 2)
    table(doc, ["Capability", "COTS Product", "Version", "Deployment"], [
        (r[3], f"{r[0]} – {r[1]}", r[2], r[6]) for r in D.COTS_MONITORING], widths=[1.5, 2.6, 1.0, 2.1], fs=8)
    doc.add_heading("6.3 User Types", 2)
    table(doc, ["Role", "Internal/External", "Privilege", "Authorized Functions", "Position Sensitivity", "Count"], D.USER_ROLES, widths=[1.4, 0.8, 1.0, 2.2, 1.2, 0.6], fs=7.5)

    doc.add_heading("7. System Environment and Architecture", 1)
    doc.add_heading("7.1 Authorization Boundary", 2)
    para(doc, "The ESC authorization boundary (Figure 1) includes eight AWS accounts in a dedicated AWS Organization within AWS GovCloud (US), the virtual machines, containers, managed services and data stores within them, and the ESC-managed configuration of leveraged SaaS tenants. The FEA enterprise network, FEA identity services, ServiceNow and the underlying AWS and SaaS provider infrastructure are outside the boundary and are connected via documented interconnections (Section 9).")
    doc.add_picture(img, width=Inches(6.9))
    p = para(doc, "Figure 1 – ESC Authorization Boundary and High-Level Architecture (synthetic)", italic=True, size=9); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_heading("7.2 AWS Account Structure", 2)
    table(doc, ["Account", "Account ID (synthetic)", "Purpose"], D.ACCOUNTS, widths=[1.4, 1.4, 4.3], fs=8)
    doc.add_heading("7.3 Network Architecture", 2)
    para(doc, "ESC uses a hub-and-spoke design. AWS Transit Gateway in the esc-network account connects workload VPCs, the shared-services VPC, and the FEA enterprise network over two dedicated 10 Gbps Direct Connect circuits (MACsec) with IPsec VPN backup. Route-table segmentation isolates production from dev/test. All north-south and east-west traffic between VPCs is steered (appliance mode) through a Gateway Load Balancer to four Palo Alto VM-Series firewalls across two Availability Zones. No workload VPC has an Internet Gateway; outbound Internet access for vendor feeds traverses the inspection VPC NAT gateways with FQDN allow-listing. Analyst access arrives only from the FEA network to an internal Application Load Balancer protected by AWS WAF.")
    table(doc, ["VPC", "Account", "Region", "CIDR", "Purpose"], D.VPCS, widths=[1.1, 1.1, 1.0, 1.0, 2.9], fs=8)
    table(doc, ["VPC", "Subnets", "CIDRs", "Purpose"], D.SUBNETS, widths=[1.0, 1.6, 2.0, 2.5], fs=8)
    doc.add_heading("7.4 Data Flows", 2)
    for t in [
        "Log ingestion: FEA endpoints (Splunk UF, mTLS 9997) and network devices (syslog-TLS 6514) → Direct Connect → TGW → Palo Alto inspection → Splunk heavy forwarders/indexers → SmartStore S3 (SSE-KMS).",
        "Cloud telemetry: CloudTrail, VPC Flow, GuardDuty, Security Hub and Config → log-archive S3 / EventBridge → SQS → Splunk Add-on for AWS on heavy forwarders.",
        "EDR: CrowdStrike sensors → Falcon GovCloud (TLS 443 egress); detections returned through Falcon Event Streams API → Splunk HF.",
        "Vulnerability: Tenable SC orchestrates Nessus credentialed scans (credentials checked out from CyberArk at run time); results → Splunk asset framework and CISA CDM feed.",
        "Response: Splunk ES notable events → SOAR playbooks → CrowdStrike containment, Entra ID disablement, ServiceNow tickets.",
        "Privileged administration: Admin (PIV) → PVWA → PSM/PSMP (recorded) → target hosts; AWS console/CLI via IAM Identity Center short-lived credentials; SSM Session Manager for break-fix.",
    ]:
        doc.add_paragraph(t, style="List Bullet")
    doc.add_heading("7.5 Ports, Protocols and Services", 2)
    table(doc, ["Port", "Proto", "Service", "Purpose", "Path", "Direction"], D.PPS, widths=[0.6, 0.5, 1.4, 2.1, 1.7, 0.8], fs=7.5)
    doc.add_heading("7.6 Cryptography", 2)
    para(doc, "ESC uses FIPS 140-validated cryptographic modules for all protection of federal information: RHEL 9 and Amazon Linux 2023 run in FIPS mode; Windows Server 2022 enforces the FIPS algorithm policy; PAN-OS and Panorama run in FIPS-CC mode; Splunk, Tenable and CyberArk are configured in FIPS mode; AWS service API calls use FIPS endpoints (e.g., kms-fips.us-gov-west-1.amazonaws.com); AWS KMS keys reside in FIPS 140-3 Level 3 validated HSMs. TLS 1.2 is the minimum protocol; TLS 1.0/1.1 and non-approved ciphers are disabled.")

    doc.add_heading("8. Hardware and Software Summary", 1)
    hw = D.hardware()
    para(doc, f"The ESC inventory comprises {len(hw)} EC2 instances/virtual appliances, {len(D.MANAGED)} managed AWS services or physical authenticator items, and {len(D.SOFTWARE)} software products. Full detail is in Attachments B and C.")
    from collections import Counter
    cnt = Counter(h["func"].split(" (")[0].split(" –")[0] for h in hw)
    table(doc, ["Component (summary)", "Qty"], sorted(cnt.items(), key=lambda x: -x[1]), widths=[5.5, 0.8], fs=8)

    doc.add_heading("9. System Interconnections", 1)
    table(doc, ["Connected System", "Identifier / Authorization", "Connection Method", "Direction", "Information Exchanged", "Agreement"], D.INTERCONNECTIONS, widths=[1.3, 1.1, 1.3, 0.8, 1.4, 1.2], fs=7.5)

    doc.add_heading("10. Applicable Laws, Regulations, Standards and Guidance", 1)
    for t in ["Federal Information Security Modernization Act of 2014 (FISMA)", "OMB Circular A-130, Managing Information as a Strategic Resource",
              "OMB M-21-31, Improving the Federal Government's Investigative and Remediation Capabilities", "OMB M-22-09, Federal Zero Trust Strategy",
              "OMB M-22-18 / M-23-16, Secure Software Development Attestation", "CISA BOD 22-01 (KEV), BOD 23-01 (Asset Visibility), BOD 25-01 (Cloud Secure Configuration Baselines – as applicable)",
              "FIPS 199, FIPS 200, FIPS 140-3, FIPS 201-3", "NIST SP 800-18 Rev. 1, 800-30 Rev. 1, 800-34 Rev. 1, 800-37 Rev. 2, 800-53 Rev. 5, 800-53A Rev. 5, 800-53B, 800-60 Rev. 1, 800-61 Rev. 3, 800-63-4, 800-88 Rev. 1, 800-137, 800-161 Rev. 1",
              "NARA General Records Schedule 3.2", "FEA Directive 4300 series (Information Security Program) – fictional"]:
        doc.add_paragraph(t, style="List Bullet")

    # 11 controls
    rows = D.control_rows()
    doc.add_heading("11. Minimum Security Controls", 1)
    para(doc, f"ESC implements the NIST SP 800-53 Rev. 5 Moderate baseline as tailored ({len(rows)} controls and enhancements). Privacy (PT) controls are addressed by the FEA privacy program under the ESC PTA/PIA; Program Management (PM) controls are FEA-wide common controls. The summary below is followed by an implementation statement for every control.")
    from collections import Counter, defaultdict
    fam_stats = defaultdict(Counter)
    for r in rows:
        fam_stats[r["fam"]][r["status"]] += 1; fam_stats[r["fam"]]["total"] += 1
        fam_stats[r["fam"]]["inh"] += 1 if r["orig"].startswith(("Inherited", "Common")) else 0
    table(doc, ["Family", "Name", "Controls", "Implemented", "Partially Impl.", "Inherited/Common"],
          [(f, D.FAMILIES[f], fam_stats[f]["total"], fam_stats[f]["Implemented"], fam_stats[f]["Partially Implemented"], fam_stats[f]["inh"]) for f in D.FAMILIES]
          + [("Total", "", len(rows), sum(1 for r in rows if r["status"] == "Implemented"), sum(1 for r in rows if r["status"] != "Implemented"), sum(1 for r in rows if r["orig"].startswith(("Inherited", "Common"))))],
          widths=[0.6, 2.6, 0.8, 1.0, 1.0, 1.1], fs=8)
    for fam, name in D.FAMILIES.items():
        doc.add_heading(f"11.{list(D.FAMILIES).index(fam)+1} {name} ({fam})", 2)
        for r in [x for x in rows if x["fam"] == fam]:
            t = doc.add_table(rows=2, cols=3); t.style = "Table Grid"
            a, b, c = t.rows[0].cells
            for cell, txt in ((a, f"{r['cid']}  {r['title']}"), (b, f"Status: {r['status']}"), (c, f"Origination: {r['orig']}")):
                cell.text = ""; run = cell.paragraphs[0].add_run(txt); run.bold = True; run.font.size = Pt(8.5); shade(cell, "E8EEF5")
            a.width = Inches(2.8); b.width = Inches(1.9); c.width = Inches(2.4)
            m = t.rows[1].cells[0].merge(t.rows[1].cells[2]); m.text = ""
            txt = r["narr"] + (f"  [POA&M: {r['poam']}]" if r["poam"] else "")
            run = m.paragraphs[0].add_run(txt); run.font.size = Pt(8.5)
            doc.add_paragraph().paragraph_format.space_after = Pt(0)

    doc.add_heading("Appendix A – Acronyms", 1)
    table(doc, ["Acronym", "Definition"], sorted([
        ("AO", "Authorizing Official"), ("ATO", "Authorization to Operate"), ("CBA", "Certificate-Based Authentication"), ("CCB", "Change Control Board"),
        ("CDM", "Continuous Diagnostics and Mitigation"), ("CMK", "Customer Managed Key"), ("CNAPP", "Cloud-Native Application Protection Platform"),
        ("ConMon", "Continuous Monitoring"), ("CSPM", "Cloud Security Posture Management"), ("DX", "AWS Direct Connect"), ("EDR", "Endpoint Detection and Response"),
        ("ES", "Splunk Enterprise Security"), ("GWLB", "Gateway Load Balancer"), ("ISA", "Interconnection Security Agreement"), ("ISCP", "Information System Contingency Plan"),
        ("ISSM", "Information System Security Manager"), ("ISSO", "Information System Security Officer"), ("KEV", "Known Exploited Vulnerabilities"),
        ("KMS", "Key Management Service"), ("NGFW", "Next-Generation Firewall"), ("PAM", "Privileged Access Management"), ("PIV", "Personal Identity Verification"),
        ("POA&M", "Plan of Action and Milestones"), ("PSM", "Privileged Session Manager"), ("SAR", "Security Assessment Report"), ("SCA", "Security Control Assessor"),
        ("SCP", "Service Control Policy"), ("SIEM", "Security Information and Event Management"), ("SOAR", "Security Orchestration, Automation and Response"),
        ("SOC", "Security Operations Center"), ("STIG", "Security Technical Implementation Guide"), ("TGW", "Transit Gateway"), ("TIC", "Trusted Internet Connections")]),
        widths=[1.2, 5.9], fs=8)
    doc.save(OUT)
    os.remove(img)

if __name__ == "__main__":
    build()
