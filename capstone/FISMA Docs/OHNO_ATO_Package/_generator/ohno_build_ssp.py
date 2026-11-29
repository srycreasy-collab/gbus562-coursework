import sys, os
from collections import Counter, defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import ohno_data as D

NAVY = RGBColor(0x1F, 0x3A, 0x5F)

def diagram(path):
    fig, ax = plt.subplots(figsize=(13, 8.6), dpi=160)
    ax.set_xlim(0, 130); ax.set_ylim(0, 86); ax.axis("off")
    def box(x, y, w, h, label, fc="#FFFFFF", ec="#1F3A5F", fs=6.8, bold=False, lw=1.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8", fc=fc, ec=ec, lw=lw))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")
    def arrow(x1, y1, x2, y2, label=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.0, label, fontsize=6.0, color="#444", ha="center", bbox=dict(fc="white", ec="none", pad=0.5))
    ax.text(65, 84.5, "OHNO Authorization Boundary – On-Premises Cisco Infrastructure – SYNTHETIC", ha="center", fontsize=12, weight="bold", color="#1F3A5F")
    # external
    box(1, 66, 20, 14, "Internet\nvia FEA TIC 3.0 / MTIPS\n(2× 10 Gbps)", fc="#EEF2F7")
    box(1, 47, 20, 15, "Microsoft 365 GCC High\n(FedRAMP High – leveraged)\nExchange Online · SharePoint\nTeams · OneDrive · Entra ID\nPurview", fc="#FFF6E5", ec="#B7791F")
    box(1, 29, 20, 14, "ESC (FEA-OCIO-ESC-0427)\nAWS GovCloud\nSplunk ES · CrowdStrike\nTenable SC (common controls)", fc="#FFF6E5", ec="#B7791F")
    box(1, 13, 20, 12, "ServiceNow ITSM\nFEA Facilities BMS\n(UPS / CRAC / leak telemetry)", fc="#EEF2F7")
    ax.add_patch(FancyBboxPatch((24, 2), 104, 79, boxstyle="round,pad=0.3,rounding_size=1.2", fc="none", ec="#C53030", lw=2.2, ls="--"))
    ax.text(26, 79.3, "OHNO Authorization Boundary", color="#C53030", fontsize=8.5, weight="bold")
    # PDC-1
    ax.add_patch(FancyBboxPatch((26, 22), 66, 55, boxstyle="round,pad=0.2", fc="#F7FAFC", ec="#2B6CB0", lw=1.2))
    ax.text(27.5, 75.5, "PDC-1 – FEA Primary Data Center, Data Hall A (FlexPod: Cisco UCS + Nexus + NetApp)", fontsize=7.3, color="#2B6CB0", weight="bold")
    box(28, 64, 18, 9, "Edge routers\nCatalyst 8500-12X ×2\n(TIC + MPLS, IPsec)", fc="#E6FFFA", ec="#2C7A7B")
    box(48, 64, 20, 9, "Cisco Secure Firewall 3130\nHA pair (FTD 7.4, FIPS/CC)\nFMC 1700 · Secure Client VPN", fc="#E6FFFA", ec="#2C7A7B")
    box(70, 64, 20, 9, "Nexus 9000 VXLAN EVPN fabric\nSpine 9332D-GX2B ×2\nLeaf 93180YC-FX3 ×4", fc="#E6FFFA", ec="#2C7A7B")
    box(28, 40, 30, 21, "Cisco UCS X-Series\nFabric Interconnect 6536 ×2\nX9508 chassis ×2 · X210c M7 ×16\n\nvSphere 8.0 U3\nOHNO-MGMT-CL01 (4 hosts)\nOHNO-PROD-CL01 (12 hosts)\nIntersight Private Virtual Appliance", fc="#EBF8FF")
    box(60, 51, 30, 10, "Core services VMs (Windows Server 2022)\nAD DS/DNS ×2 + physical DC (C220 M7)\nDHCP · AD CS · Entra Connect\nExchange hybrid mgmt · MECM · SQL AG", fc="#EBF8FF", fs=6.2)
    box(60, 40, 30, 9, "Ops & security tooling\nSolarWinds · Catalyst Center · ISE ×4 (SNS-3755)\nSecret Server · syslog→ESC · Nessus (ESC)", fc="#EBF8FF", fs=6.2)
    box(28, 25, 30, 12, "NetApp AFF A400 HA (NSE + NVE, FIPS)\nNFS datastores · CIFS SVM file shares\nSnapMirror → APS-2", fc="#F0FFF4", ec="#2F855A")
    box(60, 25, 30, 12, "Veeam B&R 12.3 + proxies\nUCS C240 M7 hardened immutable repos ×2\nOOB: C9300 · Opengear · GPS NTP ×2", fc="#F0FFF4", ec="#2F855A", fs=6.4)
    # HQ campus
    box(95, 52, 31, 25, "HQ Campus LAN / WLAN\n\nCatalyst 9500 core ×2\nCatalyst 9300 access ×24 (12 stacks)\nCatalyst 3850 ×4 (legacy – EoS)\nCatalyst 9800-40 WLC ×2\n228 access points (WPA3-Ent)\n802.1X / EAP-TLS via ISE\n≈ 6,200 users · 14 PAWs", fc="#FAF5FF", ec="#6B46C1")
    box(95, 22, 31, 26, "APS-2 – Alternate Processing Site\n(≈ 310 mi)\n\nUCS FI 6536 ×2 · X210c M7 ×6\nNetApp AFF C250 (SnapMirror dest.)\nVeeam repo (C240 M7) · VBR server\nNexus 93180YC-FX3 ×2\nSecure Firewall 3110 ×2\nCatalyst 8300 ×2 · DC03 · vCenter 02", fc="#FEFCBF", ec="#B7791F")
    box(26, 4, 100, 12, "Management plane: PAW VLAN → Secret Server session proxy → device/server mgmt VLANs · TACACS+ & RADIUS via ISE\nAuthenticated NTP · SNMPv3 · Syslog-TLS to collectors → ESC Splunk\nPhysical & environmental protection provided by FEA Office of Facilities (common control)", fc="#FFF5F5", ec="#C53030", fs=6.8)
    arrow(21, 73, 28, 69, "TIC / MTIPS")
    arrow(46, 68.5, 48, 68.5)
    arrow(68, 68.5, 70, 68.5)
    arrow(21, 55, 28, 66, "TLS 443")
    arrow(21, 36, 28, 50, "DX / TLS 9997")
    arrow(92, 64, 95, 64, "campus")
    arrow(92, 35, 95, 35, "MPLS+IPsec")
    arrow(21, 19, 28, 28, "MID / SNMPv3")
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor); tcPr.append(shd)

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trPr.append(el)

def table(doc, headers, rows, widths=None, fs=8.5):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(fs); r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1F3A5F")
    repeat_header(t.rows[0])
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; run = cells[i].paragraphs[0].add_run("" if v is None else str(v)); run.font.size = Pt(fs)
            if ri % 2: shade(cells[i], "F2F5F9")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    doc.add_paragraph(); return t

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

def bullets(doc, items):
    for t in items: doc.add_paragraph(t, style="List Bullet")

def header_footer(section):
    hp = section.header.paragraphs[0]; hp.text = ""
    r = hp.add_run(D.BANNER); r.font.size = Pt(8); r.bold = True; r.font.color.rgb = RGBColor(0xC5, 0x30, 0x30); hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp = section.footer.paragraphs[0]; fp.text = ""
    r = fp.add_run("OHNO System Security Plan v1.0 · SYNTHETIC · Page "); r.font.size = Pt(8)
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        run = fp.add_run(); run.font.size = Pt(8)
        if tag:
            f = OxmlElement("w:fldChar"); f.set(qn("w:fldCharType"), tag); run._r.append(f)
        else:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = txt; run._r.append(it)
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER

def build(out):
    img = os.path.join(os.path.dirname(out), "_ohno_boundary.png"); diagram(img)
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    for lvl, sz in ((1, 15), (2, 12.5), (3, 11)):
        h = doc.styles[f"Heading {lvl}"]; h.font.color.rgb = NAVY; h.font.size = Pt(sz); h.font.name = "Calibri"
    sec = doc.sections[0]; sec.left_margin = sec.right_margin = Inches(0.8); header_footer(sec)
    s = D.SYSTEM

    for _ in range(4): doc.add_paragraph()
    for text, kw in [("Federal Example Agency", dict(bold=True, size=14)), ("Office of the Chief Information Officer – Infrastructure Operations Division", dict(size=11)), ("", {}),
                     ("SYSTEM SECURITY PLAN", dict(bold=True, size=26)), ("Operational Hosts and Network Ops (OHNO)", dict(bold=True, size=18)),
                     (f"System ID {s['uid']}  ·  FIPS 199 Categorization: MODERATE", dict(size=11)),
                     ("On-premises Cisco UCS / Nexus / Catalyst infrastructure  ·  NIST SP 800-53 Rev. 5 Moderate Baseline", dict(size=11)), ("", {}),
                     (f"Version 1.0  ·  {D.TODAY:%B %d, %Y}", dict(size=11)), ("", {}),
                     ("Prepared in accordance with FISMA 2014 (44 U.S.C. § 3551 et seq.), OMB Circular A-130, NIST SP 800-18 Rev. 1, NIST SP 800-37 Rev. 2 and NIST SP 800-53 Rev. 5.", dict(italic=True, size=9)), ("", {}),
                     ("NOTICE: This entire document package is SYNTHETIC. The agency, system, people, serial numbers, IP addresses, findings and identifiers are fictional and were generated for training and demonstration purposes. Product names illustrate a realistic technology stack; versions are illustrative.", dict(bold=True, size=9))]:
        p = para(doc, text, **kw); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    doc.add_heading("Document Revision History", 1)
    table(doc, ["Date", "Version", "Description", "Author"], [
        ("2026-04-28", "0.1", "Initial draft; FIPS 199 categorization approved", "J. Whitfield (ISSO)"),
        ("2026-08-07", "0.8", "Control implementation statements complete; submitted for SCA", "J. Whitfield / A. L. Ferreira"),
        ("2026-10-20", "0.9", "Updated per Security Assessment Report findings", "J. Whitfield"),
        (f"{D.TODAY:%Y-%m-%d}", "1.0", "Final for authorization decision package", "J. Whitfield; reviewed by D. Brightwater (ISSM)")], widths=[1.0, 0.7, 3.6, 1.8])
    doc.add_heading("Approvals", 1)
    para(doc, "By signing below, the System Owner attests that the information in this plan is accurate and that the controls described are implemented as stated, except where identified in the Plan of Action and Milestones.")
    table(doc, ["Role", "Name", "Signature", "Date"], [("System Owner", "Theresa Vandermolen", "", ""), ("ISSM", "Daniel Brightwater", "", ""),
          ("CISO", "Helen Takahashi", "", ""), ("Authorizing Official", "Dr. Miriam Castellano", "", "")], widths=[1.6, 1.8, 2.3, 1.2])
    doc.add_heading("ATO Package Contents", 1)
    table(doc, ["Attachment", "Document", "File"], [
        ("A", "System Security Plan (this document)", "OHNO_01_System_Security_Plan.docx"),
        ("B", "Hardware Inventory (physical & virtual)", "OHNO_02_Hardware_Inventory.xlsx"),
        ("C", "Software Inventory", "OHNO_03_Software_Inventory.xlsx"),
        ("D", "Plan of Action & Milestones (POA&M)", "OHNO_04_POAM.xlsx"),
        ("E", "Security Control & Configuration Baseline", "OHNO_05_Security_Baseline.xlsx"),
        ("Ref.", "Referenced, not included: ISCP v1.2, IRP Annex v1.1, CMP v1.1, PKI CPS, PTA/PIA, SAP/SAR, ISAs/MOUs, M365 GCC High CRM, ScubaGear report", "Maintained in FEA GRC tool")], widths=[0.8, 3.9, 2.4])
    doc.add_page_break()

    doc.add_heading("1. Information System Name and Identifier", 1)
    kv(doc, [("System Name", f"{s['name']} ({s['acronym']})"), ("Unique Identifier", s["uid"]), ("Owning Organization", f"{s['agency']} – {s['component']}"),
             ("System Type", s["type"]), ("Hosting", s["hosting"]), ("Operational Status", s["status"]), ("Security Control Baseline", s["baseline"]),
             ("Digital Identity (SP 800-63)", s["eauth"]), ("User Population", s["users"])])

    doc.add_heading("2. Security Categorization (FIPS 199)", 1)
    para(doc, "OHNO was categorized using FIPS 199 and NIST SP 800-60 Vol. II. The high-water mark across information types is MODERATE for confidentiality, integrity and availability. Information owned by hosted tenant applications is categorized in each tenant's own SSP; OHNO provides the underlying infrastructure controls those systems inherit. Categorization was approved by the AO on 2026-04-28.")
    table(doc, ["SP 800-60 ID", "Information Type", "C", "I", "A", "Adjusted", "Rationale"], D.INFO_TYPES, widths=[0.7, 1.4, 0.7, 0.7, 0.7, 0.9, 2.3], fs=8)
    kv(doc, [("Confidentiality", "MODERATE"), ("Integrity", "MODERATE"), ("Availability", "MODERATE"), ("FIPS 199 Overall Impact", "MODERATE")])

    doc.add_heading("3. Information System Owner and Key Contacts", 1)
    table(doc, ["Role", "Name", "Title", "E-mail", "Phone"], D.CONTACTS, widths=[1.5, 1.4, 1.5, 1.9, 0.9], fs=7.5)
    doc.add_heading("4. Assignment of Security Responsibility", 1)
    para(doc, "The System Owner is accountable for the security of OHNO. The ISSO (Jamal Whitfield) manages day-to-day security operations, continuous monitoring and the POA&M. The ISSM provides programmatic oversight and reports to the CISO. The FEA Office of Facilities provides physical and environmental protection as a common control provider, and the Enterprise System Cybersecurity (ESC) system provides enterprise security monitoring, EDR and vulnerability scanning as common controls. The AO accepts residual risk on behalf of FEA.")

    doc.add_heading("5. Leveraged Authorizations, Common Control Providers and External Services", 1)
    table(doc, ["Provider / Service", "Authorization", "Use in OHNO", "Responsibility Model"], [
        ("Microsoft 365 GCC High (Exchange Online, SharePoint, Teams, OneDrive, Entra ID, Purview)", "FedRAMP High; FEA agency ATO FEA-OCIO-M365-0050", "Cloud mail, collaboration and identity for users whose on-prem identities OHNO manages", "Shared – Microsoft CRM; tenant configuration per CISA SCuBA baselines"),
        ("Enterprise System Cybersecurity (ESC)", "FEA ATO (FEA-OCIO-ESC-0427)", "SIEM (Splunk ES), EDR (CrowdStrike), vulnerability scanning (Tenable), SOC/IR", "Common controls: SI-3, SI-4, AU-6/7, RA-5 (hybrid), IR-4(1), IR-5"),
        ("FEA Office of Facilities", "Agency common control provider", "PDC-1 and APS-2 physical security, power, HVAC, fire suppression", "Common: PE family (hybrid for access authorization/monitoring)"),
        ("FEA OCIO enterprise programs", "Agency common controls", "Personnel security, awareness training, policy, C-SCRM", "Common: PS, AT-2/AT-4, PL-4, -1 policy controls"),
        ("Carrier MTIPS / MPLS", "Agency contracts", "Internet (TIC 3.0) and inter-site transport", "Carrier provides transport; OHNO encrypts (IPsec) and filters")], widths=[1.9, 1.5, 2.0, 1.8], fs=7.5)

    doc.add_heading("6. General System Description", 1)
    doc.add_heading("6.1 Purpose and Function", 2)
    para(doc, "OHNO is FEA's on-premises General Support System. It provides (1) data center hosting – a FlexPod platform of Cisco UCS X-Series compute, Cisco Nexus 9000 VXLAN EVPN networking and NetApp AFF storage running VMware vSphere – for 34 tenant applications; (2) enterprise identity and core infrastructure services – Active Directory, DNS, DHCP, PKI, Microsoft Entra Connect hybrid identity for Microsoft 365 GCC High, and endpoint management via Microsoft Configuration Manager; (3) enterprise network services – Internet/TIC edge, inter-site WAN, HQ campus LAN and WLAN with Cisco ISE network access control, and remote-access VPN; and (4) network operations center (NOC) monitoring, backup and recovery.")
    doc.add_heading("6.2 COTS Operational Software (including Microsoft 365)", 2)
    table(doc, ["Category", "Product", "Version", "Deployment"], [(r[3], f"{r[0]} – {r[1]}", r[2], r[6]) for r in D.OPS_COTS], widths=[1.5, 2.7, 1.2, 1.8], fs=7.5)
    doc.add_heading("6.3 User Types", 2)
    table(doc, ["Role", "Internal/External", "Privilege", "Authorized Functions", "Position Sensitivity", "Count"], D.USER_ROLES, widths=[1.4, 0.8, 1.0, 2.2, 1.1, 0.7], fs=7.5)

    doc.add_heading("7. System Environment and Architecture", 1)
    doc.add_heading("7.1 Authorization Boundary", 2)
    para(doc, "The OHNO boundary (Figure 1) includes all compute, storage, network, security and management hardware and software in OHNO racks at PDC-1 and APS-2, the HQ campus network equipment, PAWs, and the OHNO-administered configuration of the Microsoft 365 GCC High tenant (identity sync and tenant security settings). Tenant application VMs and their software are outside the boundary and covered by their own ATOs. Facility infrastructure (power, UPS, HVAC, fire suppression, PACS) belongs to FEA Facilities. ESC components in AWS GovCloud are a separate authorized system.")
    doc.add_picture(img, width=Inches(6.9))
    p = para(doc, "Figure 1 – OHNO Authorization Boundary and High-Level Architecture (synthetic)", italic=True, size=9); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_heading("7.2 Facilities", 2)
    table(doc, ["Site", "Location", "Role", "OHNO Footprint"], D.SITES, widths=[0.7, 2.6, 2.4, 1.4], fs=8)
    doc.add_heading("7.3 Compute, Storage and Virtualization", 2)
    para(doc, "PDC-1 hosts two Cisco UCS X9508 chassis with sixteen UCS X210c M7 compute nodes connected through a pair of UCS 6536 Fabric Interconnects in Intersight Managed Mode, managed by an on-premises Intersight Private Virtual Appliance (no cloud connectivity). The nodes run VMware ESXi 8.0 U3 in two clusters: OHNO-MGMT-CL01 (4 hosts – vCenter, Intersight, Veeam, SolarWinds, Secret Server) and OHNO-PROD-CL01 (12 hosts – core services and tenant workloads). Storage is a NetApp AFF A400 HA pair with self-encrypting NVMe drives (NSE) and NetApp Volume Encryption, presenting NFS v4.1 datastores on isolated storage VLANs and SMB 3.1.1 file shares from a CIFS SVM. A physical UCS C220 M7 hosts a non-virtualized domain controller to aid forest recovery. Veeam Backup & Replication writes to hardened immutable Linux repositories on UCS C240 M7 servers. APS-2 mirrors this design at reduced scale (6 nodes, AFF C250).")
    doc.add_heading("7.4 Network Architecture", 2)
    para(doc, "Internet access traverses the FEA TIC 3.0/MTIPS service to Catalyst 8500 edge routers and Cisco Secure Firewall 3130 HA pairs running Threat Defense in FIPS/CC mode with Snort 3 IPS, URL filtering and Malware Defense. The data center fabric is a Nexus 9000 VXLAN EVPN spine-leaf with VRFs separating core services, tenant, backup, security tools and management. MACsec protects spine-leaf links. The HQ campus uses a Catalyst 9500 core and Catalyst 9300 access with 802.1X/MAB through Cisco ISE, dynamic VLAN and TrustSec SGT assignment, and Catalyst 9800 wireless with WPA3-Enterprise. PDC-1 and APS-2 connect over dual MPLS circuits with an IPsec overlay. A physically separate out-of-band network (Catalyst 9300 OOB switches and Opengear console servers) carries device management.")
    table(doc, ["Site", "VLAN", "Name", "Subnet", "Purpose"], D.VLANS, widths=[0.6, 0.6, 1.3, 1.7, 2.9], fs=7.5)
    doc.add_heading("7.5 Data Flows", 2)
    bullets(doc, [
        "Identity: FEA HR → AD DS (ohno-dc01/02/03/05) → Entra Connect Sync (ohno-aadc01) → Entra ID GCC High; users authenticate with PIV to AD (Kerberos) and to M365 via Entra certificate-based authentication.",
        "Network access: endpoint → Catalyst 9300/9800 → RADIUS EAP-TLS to ISE PSN → AD lookup → authorization (VLAN/SGT/dACL); non-compliant endpoints to quarantine VLAN.",
        "Administration: admin on PAW (PIV) → Secret Server (check-out, recording) → RDP/SSH/HTTPS to management VLANs; network devices authorize via TACACS+ to ISE.",
        "Logging: Windows/Linux (Splunk UF) and devices (syslog-TLS to ohno-syslog01/02) → Splunk HF → ESC Splunk ES over FEA WAN/Direct Connect.",
        "Backup & replication: Veeam proxies → hardened repositories (PDC-1) → backup copy to APS-2; NetApp SnapMirror AFF A400 → AFF C250 over IPsec WAN.",
        "Patching: MECM SUP synchronizes from Microsoft Update through the TIC; Catalyst Center SWIM and Intersight stage vendor-signed images downloaded and hash-verified by administrators.",
    ])
    doc.add_heading("7.6 Ports, Protocols and Services", 2)
    table(doc, ["Port", "Proto", "Service", "Purpose", "Path", "Direction"], D.PPS, widths=[0.8, 0.5, 1.4, 2.0, 1.6, 0.8], fs=7.5)
    doc.add_heading("7.7 Cryptography", 2)
    para(doc, "OHNO uses FIPS 140-validated cryptographic modules for protection of federal information: Windows Server/Windows 11 enforce the FIPS algorithm policy (CNG); IOS XE, NX-OS and Secure Firewall Threat Defense run in FIPS/CC mode; ISE PAN/MnT nodes run FIPS mode (PSNs tracked in OHNO-POAM-2026-009); ESXi/vCenter 8.0 U3 operate in FIPS mode; ONTAP runs in FIPS mode with NSE drives and NVE; Veeam operates in FIPS-compliant mode. TLS 1.2 is the minimum protocol; SMB 3.1.1 encryption is required on file shares; SNMPv3 authPriv uses SHA/AES. Exceptions (end-of-support Catalyst 3850, Facilities UPS cards, Opengear console servers) are documented in POA&Ms and deviations.")

    doc.add_heading("8. Hardware and Software Summary", 1)
    phys = D.physical(); vms = D.vms()
    para(doc, f"The OHNO inventory comprises {sum(p['qty'] for p in phys)} physical devices in {len(phys)} inventory lines (including pooled access points and PAWs), {len(vms)} virtual machines/logical servers, and {len(D.SOFTWARE)} software products. Full detail is in Attachments B and C.")
    cnt = Counter()
    for p in phys: cnt[p["typ"]] += p["qty"]
    table(doc, ["Hardware category", "Qty"], sorted(cnt.items(), key=lambda x: -x[1]), widths=[5.5, 0.8], fs=8)

    doc.add_heading("9. System Interconnections", 1)
    table(doc, ["Connected System", "Identifier / Authorization", "Connection Method", "Direction", "Information Exchanged", "Agreement"], D.INTERCONNECTIONS, widths=[1.4, 1.1, 1.3, 0.8, 1.4, 1.1], fs=7.5)

    doc.add_heading("10. Applicable Laws, Regulations, Standards and Guidance", 1)
    bullets(doc, ["Federal Information Security Modernization Act of 2014 (FISMA)", "OMB Circular A-130", "OMB M-21-31 (event logging)", "OMB M-22-09 (Federal Zero Trust Strategy)",
                  "OMB M-19-26 / TIC 3.0", "CISA BOD 22-01 (KEV), BOD 23-01 (asset visibility), BOD 23-02 (networking management interfaces), BOD 25-01 (SCuBA cloud baselines)",
                  "FIPS 199, FIPS 200, FIPS 140-3, FIPS 201-3", "NIST SP 800-18, 800-30, 800-34, 800-37, 800-41, 800-53 Rev. 5, 800-53A, 800-53B, 800-60, 800-61 Rev. 3, 800-63-4, 800-88, 800-137, 800-161",
                  "DISA STIGs for Windows, RHEL, VMware vSphere 8, Cisco IOS XE/NX-OS/ISE, NetApp ONTAP", "NARA General Records Schedules 3.1 and 3.2", "FEA Directive 4300 series – fictional"])

    rows = D.control_rows()
    doc.add_heading("11. Minimum Security Controls", 1)
    para(doc, f"OHNO implements the NIST SP 800-53 Rev. 5 Moderate baseline as tailored ({len(rows)} controls and enhancements). Privacy (PT) controls are addressed by the FEA privacy program under the OHNO PTA/PIA; Program Management (PM) controls are FEA-wide. A family summary is followed by an implementation statement for every control.")
    fs = defaultdict(Counter)
    for r in rows:
        fs[r["fam"]][r["status"]] += 1; fs[r["fam"]]["total"] += 1
        fs[r["fam"]]["com"] += 1 if r["orig"].startswith("Common") else 0
    table(doc, ["Family", "Name", "Controls", "Implemented", "Partially Impl.", "Common (provider)"],
          [(f, D.FAMILIES[f], fs[f]["total"], fs[f]["Implemented"], fs[f]["Partially Implemented"], fs[f]["com"]) for f in D.FAMILIES]
          + [("Total", "", len(rows), sum(fs[f]["Implemented"] for f in fs), sum(fs[f]["Partially Implemented"] for f in fs), sum(fs[f]["com"] for f in fs))],
          widths=[0.6, 2.6, 0.8, 1.0, 1.0, 1.1], fs=8)
    for k, (fam, name) in enumerate(D.FAMILIES.items(), 1):
        doc.add_heading(f"11.{k} {name} ({fam})", 2)
        for r in [x for x in rows if x["fam"] == fam]:
            t = doc.add_table(rows=2, cols=3); t.style = "Table Grid"
            a, b, c = t.rows[0].cells
            for cell, txt in ((a, f"{r['cid']}  {r['title']}"), (b, f"Status: {r['status']}"), (c, f"Origination: {r['orig']}")):
                cell.text = ""; run = cell.paragraphs[0].add_run(txt); run.bold = True; run.font.size = Pt(8.5); shade(cell, "E8EEF5")
            a.width = Inches(2.6); b.width = Inches(1.9); c.width = Inches(2.6)
            m = t.rows[1].cells[0].merge(t.rows[1].cells[2]); m.text = ""
            run = m.paragraphs[0].add_run(r["narr"] + (f"  [POA&M: {r['poam']}]" if r["poam"] else "")); run.font.size = Pt(8.5)
            doc.add_paragraph().paragraph_format.space_after = Pt(0)

    doc.add_heading("Appendix A – Acronyms", 1)
    table(doc, ["Acronym", "Definition"], sorted([
        ("AO", "Authorizing Official"), ("APS", "Alternate Processing Site"), ("ATO", "Authorization to Operate"), ("CBA", "Certificate-Based Authentication"),
        ("CCB", "Change Control Board"), ("CIMC", "Cisco Integrated Management Controller"), ("EAP-TLS", "Extensible Authentication Protocol – Transport Layer Security"),
        ("ESC", "Enterprise System Cybersecurity (FEA system)"), ("FI", "Fabric Interconnect"), ("FMC", "Secure Firewall Management Center"), ("FTD", "Firewall Threat Defense"),
        ("GCC High", "Government Community Cloud High"), ("GSS", "General Support System"), ("ISE", "Identity Services Engine"), ("ISSM", "Information System Security Manager"),
        ("ISSO", "Information System Security Officer"), ("MECM", "Microsoft Endpoint Configuration Manager"), ("MTIPS", "Managed Trusted Internet Protocol Service"),
        ("NOC", "Network Operations Center"), ("NSE", "NetApp Storage Encryption"), ("NVE", "NetApp Volume Encryption"), ("OOB", "Out-of-Band"),
        ("PAW", "Privileged Access Workstation"), ("PDC", "Primary Data Center"), ("PIV", "Personal Identity Verification"), ("POA&M", "Plan of Action and Milestones"),
        ("PVA", "Private Virtual Appliance"), ("SCuBA", "Secure Cloud Business Applications (CISA)"), ("SGT", "Security Group Tag"), ("STIG", "Security Technical Implementation Guide"),
        ("TIC", "Trusted Internet Connections"), ("UCS", "Unified Computing System"), ("VXLAN EVPN", "Virtual Extensible LAN – Ethernet VPN")]), widths=[1.2, 5.9], fs=8)
    doc.save(out); os.remove(img)

if __name__ == "__main__":
    build(sys.argv[1])
