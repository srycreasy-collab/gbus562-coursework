"""Synthetic data model for the OHNO ATO package. ALL DATA IS FICTIONAL.
The NIST SP 800-53 Rev 5 Moderate control catalog is reused from esc_data.py."""
import datetime as dt
from esc_data import CONTROLS, FAMILIES, BANNER

TODAY = dt.date(2026, 11, 21)
D = dt.date

SYSTEM = {
    "name": "Operational Hosts and Network Ops",
    "acronym": "OHNO",
    "uid": "FEA-OCIO-OHNO-0311",
    "agency": "Federal Example Agency (FEA)",
    "component": "Office of the Chief Information Officer (OCIO), Infrastructure Operations Division (IOD)",
    "version": "1.0",
    "status": "Operational (Initial ATO request)",
    "type": "General Support System (GSS) – on-premises data center, enterprise network and hybrid Microsoft 365 services",
    "hosting": "On-premises: FEA Primary Data Center (PDC-1, Data Hall A) and FEA Alternate Processing Site (APS-2, ≈ 310 mi away); Cisco UCS / FlexPod",
    "fips199": {"C": "Moderate", "I": "Moderate", "A": "Moderate", "Overall": "Moderate"},
    "baseline": "NIST SP 800-53 Rev. 5 Moderate (SP 800-53B), tailored",
    "eauth": "IAL2 / AAL2 / FAL2 (privileged users AAL3 via PIV)",
    "users": "≈ 6,200 FEA users consume OHNO services; ≈ 70 privileged administrators; 34 tenant applications hosted",
}

CONTACTS = [
    ("Authorizing Official (AO)", "Dr. Miriam Castellano", "Chief Information Officer, FEA", "miriam.castellano@fea.example.gov", "(555) 010-1100"),
    ("System Owner (SO)", "Theresa Vandermolen", "Director, Infrastructure Operations Division", "theresa.vandermolen@fea.example.gov", "(555) 010-1310"),
    ("Chief Information Security Officer (CISO)", "Helen Takahashi", "CISO, FEA OCIO", "helen.takahashi@fea.example.gov", "(555) 010-1150"),
    ("Information System Security Manager (ISSM)", "Daniel Brightwater", "ISSM, OCIO Infrastructure & Security", "daniel.brightwater@fea.example.gov", "(555) 010-1233"),
    ("Information System Security Officer (ISSO)", "Jamal Whitfield", "ISSO, OHNO", "jamal.whitfield@fea.example.gov", "(555) 010-1342"),
    ("Alternate ISSO", "Ana Lucía Ferreira", "Senior Systems Security Engineer, IOD", "analucia.ferreira@fea.example.gov", "(555) 010-1343"),
    ("Network Operations Manager", "Kenji Morrow", "NOC Manager, IOD", "kenji.morrow@fea.example.gov", "(555) 010-1350"),
    ("Data Center Facilities Manager", "Rosa Delacroix", "FEA Office of Facilities (common control provider)", "rosa.delacroix@fea.example.gov", "(555) 010-1400"),
    ("Senior Agency Official for Privacy (SAOP)", "Gerald Achebe", "Chief Privacy Officer, FEA", "gerald.achebe@fea.example.gov", "(555) 010-1105"),
    ("Independent Assessor (SCA)", "Northwind Assurance Group", "Lead Assessor: Carla Mendes", "carla.mendes@northwind-assure.example.com", "(555) 010-2400"),
]

INFO_TYPES = [
    ("C.3.5.4", "IT Infrastructure Maintenance", "Low", "Low", "Low", "Moderate (I, A)",
     "Integrity and Availability raised to Moderate: OHNO hosts 34 tenant applications and enterprise identity; an outage >12 h would seriously degrade agency operations."),
    ("C.3.5.8", "System and Network Monitoring", "Moderate", "Moderate", "Low", "Moderate (A)",
     "Availability raised: NOC monitoring outages blind operators to network/compute failures."),
    ("C.2.8.12", "Personal Identity and Authentication", "Moderate", "Moderate", "Moderate", None,
     "Active Directory and Entra Connect hold identity, group and authentication data for all FEA users (PII – moderate)."),
    ("C.3.5.7", "Information Management", "Low", "Moderate", "Low", None, "File shares, DFS namespaces and SharePoint/OneDrive (GCC High) metadata."),
    ("C.3.5.6", "Record Retention", "Low", "Low", "Low", None, "Backup and log retention per NARA GRS 3.1/3.2."),
]

# --------------------------------------------------------------------------------------------
# Sites / network
# --------------------------------------------------------------------------------------------
SITES = [
    ("PDC-1", "FEA Primary Data Center, Building C, Data Hall A (fictional campus)", "Primary production; Tier III-equivalent facility operated by FEA Office of Facilities", "Racks A01–A10"),
    ("APS-2", "FEA Alternate Processing Site, Building 2, Room 2-118 (≈ 310 mi from PDC-1)", "Warm-standby compute/storage; backup copy target", "Racks R01–R04"),
    ("HQ", "FEA Headquarters campus – Buildings A & B, 14 IDF closets, 2 MDF rooms", "Campus LAN/WLAN served by OHNO network services", "MDF-A, MDF-B, IDF-A1..B7"),
]

VLANS = [  # (site, VLAN, name, subnet, purpose)
    ("PDC-1", "10", "OOB-MGMT", "10.110.0.0/24", "Out-of-band management: CIMC, FI mgmt, console servers, PDUs (FEA Facilities read-only)"),
    ("PDC-1", "11", "INFRA-MGMT", "10.110.2.0/24", "ESXi management, vCenter, Intersight PVA, NetApp cluster mgmt"),
    ("PDC-1", "12", "vMOTION", "10.110.1.0/24 (non-routed)", "vMotion – isolated, no gateway"),
    ("PDC-1", "20–23", "SRV-CORE", "10.110.20.0/22", "Identity & core services: AD DS, DHCP, PKI, Entra Connect, MECM, SQL"),
    ("PDC-1", "30–39", "SRV-TENANT", "10.110.32.0/20", "Tenant application VLANs (per-tenant EPG/ACL segmentation)"),
    ("PDC-1", "40", "BACKUP", "10.110.40.0/24", "Veeam proxies and hardened repositories"),
    ("PDC-1", "50–51", "STORAGE-NFS / iSCSI", "10.110.50.0/24, 10.110.51.0/24 (non-routed)", "NFS datastores and iSCSI boot – isolated"),
    ("PDC-1", "60", "SEC-TOOLS", "10.110.60.0/24", "Syslog collectors, Nessus scanner (ESC-managed), Secret Server"),
    ("HQ", "100–199", "CAMPUS-DATA", "10.120.0.0/17", "User data VLANs (802.1X via ISE, dynamic VLAN assignment)"),
    ("HQ", "200–209", "CAMPUS-VOICE / IOT", "10.120.128.0/20", "VoIP phones, printers, building IoT (MAB with ISE profiling)"),
    ("HQ", "300", "WLAN-FEA", "10.120.160.0/19", "Corporate WLAN – WPA3-Enterprise (EAP-TLS)"),
    ("HQ", "999", "ISE-QUARANTINE", "10.120.250.0/24", "Remediation VLAN for non-compliant endpoints"),
    ("APS-2", "10–60", "APS mirrored VLANs", "10.130.0.0/16", "Mirrors PDC-1 VLAN scheme for failover"),
]

PPS = [
    ("443", "TCP", "HTTPS (TLS 1.2/1.3)", "Web admin consoles (vCenter, Intersight PVA, FMC, ISE, Catalyst Center, ONTAP System Manager), MECM MP, M365 egress", "PAW VLAN → mgmt VLANs; servers → TIC", "Internal / Outbound"),
    ("22", "TCP", "SSH v2 (FIPS)", "Network device & Linux administration via Secret Server session proxy", "PAW / Secret Server → devices", "Internal"),
    ("3389", "TCP", "RDP (TLS/NLA)", "Windows server administration from PAWs only", "PAW VLAN → SRV-CORE", "Internal"),
    ("49", "TCP", "TACACS+", "Network device administration AAA (ISE device admin)", "Network devices → ISE PSN", "Internal"),
    ("1812/1813", "UDP", "RADIUS (EAP-TLS / MAB)", "802.1X and wireless authentication", "Switches/WLC → ISE PSN", "Internal"),
    ("88 / 464", "TCP/UDP", "Kerberos", "Domain authentication", "Clients/servers → DCs", "Internal"),
    ("389 / 636 / 3268-3269", "TCP", "LDAP signing+channel binding / LDAPS / GC", "Directory queries", "Clients/servers → DCs", "Internal"),
    ("135, 49152-65535", "TCP", "MS-RPC (dynamic)", "AD replication, DHCP failover, MECM", "DC ↔ DC; servers ↔ DCs", "Internal"),
    ("445", "TCP", "SMB 3.1.1 (signing required; SMB1 disabled)", "SYSVOL/NETLOGON, DFS, file shares on NetApp CIFS SVM, print", "Clients → servers/SVM", "Internal"),
    ("53", "TCP/UDP", "DNS", "AD-integrated DNS; forwarders to FEA protective DNS (CISA)", "All → DCs", "Internal / Outbound"),
    ("67/68", "UDP", "DHCP (relay)", "Campus/client addressing", "C9300/C9500 relay → DHCP servers", "Internal"),
    ("123", "UDP", "NTP (authenticated)", "Stratum-1 time from GPS SyncServers", "All → ohno-ntp01/02", "Internal"),
    ("161 / 162", "UDP", "SNMPv3 (authPriv, SHA/AES)", "Device monitoring by SolarWinds and Catalyst Center", "Pollers → devices", "Internal"),
    ("6514", "TCP", "Syslog over TLS", "Network/compute/storage logs to OHNO syslog collectors", "Devices → ohno-syslog01/02", "Internal"),
    ("9997", "TCP", "Splunk forwarding (mTLS)", "Logs forwarded to ESC Splunk (FEA-OCIO-ESC-0427)", "Syslog collectors / UFs → ESC via DX", "Outbound (to ESC)"),
    ("2049", "TCP", "NFS v4.1", "vSphere datastores on NetApp", "ESXi → AFF (storage VLAN, non-routed)", "Internal"),
    ("8530 / 8531", "TCP", "WSUS (HTTPS 8531 only)", "MECM software update point", "Clients → ohno-sup01", "Internal"),
    ("9392 / 9401 / 6162", "TCP", "Veeam B&R services", "Backup console, mount, data mover", "VBR ↔ proxies ↔ repos (BACKUP VLAN)", "Internal"),
    ("587", "TCP", "SMTP with STARTTLS (authenticated relay)", "Application/scan-to-email relay to Exchange Online GCC High", "Relay connector → EXO", "Outbound"),
    ("500 / 4500", "UDP", "IKEv2 / IPsec (AES-256-GCM)", "PDC-1 ↔ APS-2 WAN encryption over carrier MPLS", "C8500 ↔ C8300", "Internal (WAN)"),
]

INTERCONNECTIONS = [
    ("Microsoft 365 GCC High (Exchange Online, SharePoint Online, Teams, OneDrive, Entra ID)", "FedRAMP High (agency ATO FEA-OCIO-M365-0050)", "TLS 1.2+ via TIC 3.0; Entra Connect Sync outbound 443", "Bidirectional", "Identity sync (users/groups/hashless – PTA disabled; PIV CBA), mail flow, collaboration content", "Leveraged authorization; M365 CRM on file"),
    ("Enterprise System Cybersecurity (ESC)", "FEA-OCIO-ESC-0427", "FEA WAN → AWS Direct Connect (MACsec); TLS 9997/6514; Nessus scanner", "Bidirectional", "Security logs to Splunk ES; vulnerability scans; EDR telemetry; SOAR containment actions", "ISA-OHNO-ESC-001 (signed 2026-07-31)"),
    ("FEA TIC 3.0 / Managed Trusted Internet Protocol Service (MTIPS)", "Carrier MTIPS (agency contract)", "2× 10 Gbps circuits via edge routers", "Bidirectional", "Internet egress for M365, vendor updates; EINSTEIN/CISA sensor coverage", "Carrier SLA + agency TIC MOA"),
    ("ServiceNow ITSM (agency tenant)", "FEA-OCIO-ITSM-0012", "MID Servers outbound 443 (mTLS)", "Bidirectional", "CMDB discovery, incidents, changes", "ISA-OHNO-ITSM-002 (signed 2026-06-15)"),
    ("FEA Building Management System (BMS)", "FEA-FAC-BMS-0007 (Facilities)", "Read-only SNMPv3 from isolated OOB VLAN", "Inbound (to OHNO)", "UPS, CRAC, leak and power telemetry for NOC dashboards", "MOU-OHNO-FAC-003 (signed 2026-05-20)"),
    ("Carrier MPLS (PDC-1 ↔ APS-2)", "Carrier (agency contract)", "Dual 10 Gbps MPLS; IPsec overlay (AES-256-GCM)", "Bidirectional", "Replication (SnapMirror, Veeam copy, AD replication)", "Carrier SLA; encryption by OHNO"),
]

USER_ROLES = [
    ("FEA end users (consumers)", "Internal", "Non-privileged", "Domain logon, file/print, network & WLAN access, M365 apps", "Low/Moderate Risk", "≈ 6,200"),
    ("Service Desk (Tier 1–2)", "Internal", "Delegated (limited)", "Password/PIV reset workflows, group membership via delegated OU rights", "Moderate Risk (Tier 2)", "≈ 22"),
    ("Windows / Identity Administrator", "Internal", "Privileged (Tier 0/1)", "AD DS, Entra Connect, PKI, MECM, SQL – via PAW and Secret Server", "High Risk (Tier 4)", "≈ 10"),
    ("Network Engineer (NOC)", "Internal", "Privileged (network)", "Nexus, Catalyst, FTD/FMC, ISE, WLC, Catalyst Center – TACACS+ via ISE", "High Risk (Tier 4)", "≈ 16"),
    ("Compute / Virtualization Administrator", "Internal", "Privileged", "UCS/Intersight PVA, vCenter/ESXi", "High Risk (Tier 4)", "≈ 8"),
    ("Storage / Backup Administrator", "Internal", "Privileged", "NetApp ONTAP, Veeam B&R (four-eyes for deletes)", "High Risk (Tier 4)", "≈ 5"),
    ("NOC Operator (monitoring)", "Internal", "Read-only", "SolarWinds, Catalyst Center, vCenter read-only", "Moderate Risk (Tier 2)", "≈ 12"),
    ("ISSO / Auditor", "Internal", "Read-only privileged audit", "AD audit, ISE/FMC reports, ESC Splunk OHNO dashboards", "High Risk (Tier 4)", "≈ 4"),
    ("Tenant Application Owners", "Internal", "Non-privileged (scoped)", "vCenter tenant folder console (VM power/console only)", "Moderate Risk (Tier 2)", "≈ 40"),
    ("Vendor support (Cisco TAC, NetApp, Microsoft)", "External", "Supervised session only", "Escorted on-site or Webex screen-share; no credentials issued", "Escorted / N/A", "As needed"),
    ("Service accounts (non-person entities)", "NPE", "Varies", "gMSAs where supported; others vaulted in Secret Server with rotation", "N/A", "≈ 120"),
]

# --------------------------------------------------------------------------------------------
# Physical hardware inventory
# --------------------------------------------------------------------------------------------
PHYS = []
_snc = {"Cisco": "Cisco Smart Net Total Care 24x7x4 (contract SNT-FEA-2026-118)", "NetApp": "NetApp SupportEdge Premium + Non-Returnable Disk",
        "Microchip": "Microchip support agreement", "Opengear": "Opengear support", "Dell": "FEA GFE refresh contract"}

def _p(host, typ, mfr, model, fw, ip, site, loc, func, owner, qty=1, eos="—", fips="Yes", serial=None):
    n = len(PHYS) + 1
    PHYS.append(dict(uid=f"OHNO-HW-{n:03d}", host=host, typ=typ, mfr=mfr, model=model, fw=fw, ip=ip, site=site, loc=loc, func=func,
                     owner=owner, qty=qty, eos=eos, fips=fips, serial=serial or f"{mfr[:3].upper()}{(0x5A3C1 * n) % 0xFFFFFF:06X}{n:02d}",
                     tag=f"FEA-{(410000 + n * 37)}", support=_snc.get(mfr, "Vendor support")))

UCS_FI_FW = "UCS Infrastructure 4.3(5a) – Intersight Managed Mode"
NXOS = "NX-OS 10.4(5)M"; XE = "IOS XE 17.12.4"; FTD = "Secure Firewall Threat Defense 7.4.2.3 (FIPS/CC mode)"
for i, (site, loc, ip) in enumerate([("PDC-1", "Rack A03 U41", "10.110.0.11"), ("PDC-1", "Rack A04 U41", "10.110.0.12")], 1):
    _p(f"ohno-fi0{i}", "Fabric Interconnect", "Cisco", "UCS-FI-6536", UCS_FI_FW, ip, site, loc, "UCS fabric interconnect (X-Series domain PDC)", "Compute Team")
for i, loc in enumerate(["Rack A03 U1–U7", "Rack A04 U1–U7"], 1):
    _p(f"ohno-chx0{i}", "Blade chassis", "Cisco", "UCSX-9508 (w/ UCSX-I-9108-100G IFMs)", "IFM 4.3(5a)", "via FI", "PDC-1", loc, "UCS X-Series chassis", "Compute Team")
for i in range(1, 17):
    fw = "UCS X210c M7 firmware 5.2(2.240080)" if i >= 11 else "UCS X210c M7 firmware 5.3(0.250021)"
    cl = "OHNO-MGMT-CL01" if i <= 4 else "OHNO-PROD-CL01"
    _p(f"ohno-esx{i:02d}", "Compute node", "Cisco", "UCSX-210C-M7 (2× Xeon Gold 6448Y, 1 TB RAM)", f"{fw}; VMware ESXi 8.0 U3k (build 25595708)",
       f"10.110.2.{20+i}", "PDC-1", f"Rack A0{3 if i <= 8 else 4} chassis slot {((i-1) % 8)+1}", f"ESXi host – {cl}", "Compute Team")
_p("ohno-dc05", "Rack server", "Cisco", "UCSC-C220-M7S", "CIMC 4.3(4.242038); Windows Server 2022 Datacenter", "10.110.20.15", "PDC-1", "Rack A05 U20", "Physical domain controller (Tier 0, non-virtualized)", "Identity Team")
for i in (1, 2):
    _p(f"ohno-vbrrepo0{i}", "Rack server", "Cisco", "UCSC-C240-M7SX (24× 22 TB NL-SAS)", "CIMC 4.3(4.242038); RHEL 9.6 (FIPS)", f"10.110.40.{20+i}", "PDC-1", f"Rack A06 U{10+i*3}", "Veeam hardened Linux repository (immutable XFS)", "Backup Team")
for i in (1, 2):
    _p(f"ohno-aff01-0{i}", "Storage controller", "NetApp", "AFF A400 (HA pair) + NS224 shelves ×2 (48× 7.6 TB NVMe, NSE)", "ONTAP 9.16.1P5 (FIPS 140 mode enabled)", f"10.110.2.{60+i}", "PDC-1", "Rack A07 U30–U35", "Primary storage – NFS datastores, CIFS SVM (file shares), SnapMirror source", "Storage Team")
for i in (1, 2):
    _p(f"ohno-spn0{i}", "Network – spine", "Cisco", "N9K-C9332D-GX2B", NXOS, f"10.110.0.{20+i}", "PDC-1", f"Rack A01 U4{i}", "Data center spine (VXLAN EVPN)", "Network Team")
for i in range(1, 5):
    _p(f"ohno-lf0{i}", "Network – leaf", "Cisco", "N9K-C93180YC-FX3", NXOS, f"10.110.0.{30+i}", "PDC-1", f"Rack A0{1 + (i+1)//2} U42", "Data center leaf (server/storage/border)", "Network Team")
for i in (1, 2):
    _p(f"ohno-fw0{i}", "Firewall", "Cisco", "FPR3130-NGFW-K9 (HA pair)", FTD, f"10.110.0.{40+i}", "PDC-1", f"Rack A01 U3{i}", "Data center & Internet edge firewall, IPS, remote-access VPN (Secure Client)", "Network Team")
_p("ohno-fmc01", "Firewall manager", "Cisco", "FMC1700-K9", "Secure Firewall Management Center 7.4.2.3", "10.110.2.45", "PDC-1", "Rack A01 U28", "Firewall policy management & event logging", "Network Team")
for i in (1, 2):
    _p(f"ohno-wan0{i}", "Router", "Cisco", "C8500-12X", XE, f"10.110.0.{50+i}", "PDC-1", f"Rack A01 U2{i}", "WAN/MPLS & TIC edge router (IPsec to APS-2)", "Network Team")
for i in (1, 2):
    _p(f"ohno-core0{i}", "Switch – campus core", "Cisco", "C9500-48Y4C", XE, f"10.120.255.{i}", "HQ", f"MDF-{'AB'[i-1]} Rack 1", "HQ campus core / distribution", "Network Team")
_idfs = [f"IDF-A{n}" for n in range(1, 8)] + [f"IDF-B{n}" for n in range(1, 8)]
for k, idf in enumerate(_idfs, 1):
    if idf in ("IDF-B6", "IDF-B7"):
        _p(f"ohno-acc-{idf.lower()}", "Switch – access (stack)", "Cisco", "WS-C3850-48P (stack of 2)", "IOS XE 16.12.12", f"10.120.254.{k}", "HQ", idf,
           "Legacy campus access switch stack – END OF SUPPORT", "Network Team", qty=2, eos="LDoS 2025-10-31 (EXPIRED)", fips="No (not validated on 16.12)")
    else:
        _p(f"ohno-acc-{idf.lower()}", "Switch – access (stack)", "Cisco", "C9300-48UXM (stack of 2)", XE, f"10.120.254.{k}", "HQ", idf, "Campus access switch stack (802.1X/MAB, UPOE)", "Network Team", qty=2)
for i in (1, 2):
    _p(f"ohno-oob0{i}", "Switch – OOB", "Cisco", "C9300-48T", XE, f"10.110.0.{60+i}", "PDC-1", f"Rack A0{i} U45", "Out-of-band management switch", "Network Team")
for i in (1, 2):
    _p(f"ohno-wlc0{i}", "Wireless controller", "Cisco", "C9800-40-K9 (SSO pair)", XE, f"10.120.255.{10+i}", "HQ", f"MDF-{'AB'[i-1]} Rack 2", "Wireless LAN controller", "Network Team")
_p("ohno-ap-pool-9136", "Wireless AP (pool)", "Cisco", "C9136I-B", "IOS XE 17.12.4 (AP image)", "DHCP (10.120.170.0/23)", "HQ", "Buildings A & B ceilings", "Wi-Fi 6E access points", "Network Team", qty=186)
_p("ohno-ap-pool-9130", "Wireless AP (pool)", "Cisco", "C9130AXI-B", "IOS XE 17.12.4 (AP image)", "DHCP (10.120.172.0/24)", "HQ", "Building B levels 1–3", "Wi-Fi 6 access points (refresh FY28)", "Network Team", qty=42)
for i in range(1, 5):
    role = "PAN/MnT" if i <= 2 else "PSN"
    _p(f"ohno-ise0{i}", "NAC appliance", "Cisco", "SNS-3755-K9", "Cisco ISE 3.3 Patch 4 + hot patch CSCww39530" + (" (FIPS mode)" if i <= 2 else " (FIPS mode not enabled)"), f"10.110.60.{10+i}", "PDC-1", f"Rack A02 U{10+i*2}", f"Identity Services Engine – {role}", "Network Team", fips="Yes" if i <= 2 else "Partial – see POA&M")
_p("ohno-catc01", "Network controller", "Cisco", "DN3-HW-APL (Catalyst Center appliance)", "Catalyst Center 2.3.7.9", "10.110.2.50", "PDC-1", "Rack A02 U20", "Campus automation, assurance, SWIM", "Network Team")
for i in (1, 2):
    _p(f"ohno-ntp0{i}", "Time server", "Microchip", "SyncServer S650 (GNSS)", "Firmware 5.2", f"10.110.0.{70+i}", "PDC-1", f"Rack A0{i} U44", "Stratum-1 NTP (authenticated, SHA-256 keys)", "Network Team")
for i in (1, 2):
    _p(f"ohno-con0{i}", "Console server", "Opengear", "OM2248-10G-L", "Opengear OS 25.x", f"10.110.0.{80+i}", "PDC-1", f"Rack A0{i} U43", "Serial console / OOB with cellular disabled", "Network Team")
_p("ohno-paw-pool", "Privileged Access Workstation (pool)", "Dell", "Latitude 7450 (TPM 2.0, PIV reader)", "Windows 11 Enterprise 24H2 (PAW image v3)", "DHCP (PAW VLAN 10.110.70.0/26)", "HQ", "IOD secure work area, Bldg A Rm 3-210", "Dedicated admin workstations (no e-mail/web)", "Identity Team", qty=14)
# APS-2
for i in (1, 2):
    _p(f"ohno-fi2{i}", "Fabric Interconnect", "Cisco", "UCS-FI-6536", UCS_FI_FW, f"10.130.0.{10+i}", "APS-2", f"Rack R01 U4{i}", "UCS fabric interconnect (APS domain)", "Compute Team")
_p("ohno-chx21", "Blade chassis", "Cisco", "UCSX-9508", "IFM 4.3(5a)", "via FI", "APS-2", "Rack R01 U1–U7", "UCS X-Series chassis", "Compute Team")
for i in range(21, 27):
    _p(f"ohno-esx{i}", "Compute node", "Cisco", "UCSX-210C-M7 (2× Xeon Gold 6448Y, 768 GB RAM)", "UCS X210c M7 firmware 5.3(0.250021); VMware ESXi 8.0 U3k (build 25595708)",
       f"10.130.2.{i}", "APS-2", f"Rack R01 chassis slot {i-20}", "ESXi host – OHNO-APS-CL01", "Compute Team")
_p("ohno-vbrrepo03", "Rack server", "Cisco", "UCSC-C240-M7SX", "CIMC 4.3(4.242038); RHEL 9.6 (FIPS)", "10.130.40.21", "APS-2", "Rack R02 U10", "Veeam hardened repository (backup copy target)", "Backup Team")
for i in (1, 2):
    _p(f"ohno-aff02-0{i}", "Storage controller", "NetApp", "AFF C250 (HA pair)", "ONTAP 9.16.1P5 (FIPS 140 mode enabled)", f"10.130.2.{60+i}", "APS-2", "Rack R02 U30", "DR storage – SnapMirror destination", "Storage Team")
for i in (1, 2):
    _p(f"ohno-lf2{i}", "Network – leaf", "Cisco", "N9K-C93180YC-FX3", NXOS, f"10.130.0.{30+i}", "APS-2", f"Rack R03 U4{i}", "APS collapsed leaf/border", "Network Team")
for i in (1, 2):
    _p(f"ohno-fw2{i}", "Firewall", "Cisco", "FPR3110-NGFW-K9 (HA pair)", FTD, f"10.130.0.{40+i}", "APS-2", f"Rack R03 U3{i}", "APS edge firewall", "Network Team")
for i in (1, 2):
    _p(f"ohno-wan2{i}", "Router", "Cisco", "C8300-1N1S-6T", XE, f"10.130.0.{50+i}", "APS-2", f"Rack R03 U2{i}", "APS WAN/MPLS router (IPsec to PDC-1)", "Network Team")
_p("ohno-oob21", "Switch – OOB", "Cisco", "C9300-48T", XE, "10.130.0.61", "APS-2", "Rack R03 U45", "APS out-of-band management", "Network Team")
_p("ohno-ntp21", "Time server", "Microchip", "SyncServer S650 (GNSS)", "Firmware 5.2", "10.130.0.71", "APS-2", "Rack R03 U44", "Stratum-1 NTP", "Network Team")

def physical():
    return PHYS

# --------------------------------------------------------------------------------------------
# Virtual machines
# --------------------------------------------------------------------------------------------
VMS = []
WS22 = "Windows Server 2022 Datacenter (21H2, build 20348)"
WS19 = "Windows Server 2019 Standard (1809, build 17763)"
RH = "Red Hat Enterprise Linux 9.6 (FIPS mode)"

def _v(host, os, cl, ip, func, cpu, ram, sw, owner, baseline=None, status="Powered on"):
    n = len(VMS) + 1
    if baseline is None:
        baseline = "DISA Windows Server 2022 STIG V2R4 (OHNO-BL-WS22-v2)" if "2022" in os else ("DISA RHEL 9 STIG V2R5 (OHNO-BL-RHEL9-v2)" if "Red Hat" in os else ("DISA Windows Server 2019 STIG V3R4" if "2019" in os else "Vendor hardening guide"))
    VMS.append(dict(uid=f"OHNO-VM-{n:03d}", host=host, os=os, cl=cl, ip=ip, func=func, cpu=cpu, ram=ram, sw=sw, owner=owner, baseline=baseline, status=status))

M, P, A = "OHNO-MGMT-CL01", "OHNO-PROD-CL01", "OHNO-APS-CL01"
_v("ohno-vc01", "VMware vCenter Server Appliance 8.0 U3k (Photon OS 4.0)", M, "10.110.2.10", "vCenter – PDC-1 clusters", 8, 30, "vCenter Server 8.0 U3k", "Compute Team", "DISA VMware vSphere 8.0 vCenter STIG V2R2 (OHNO-BL-VCSA8-v1)")
_v("ohno-intersight01", "Cisco Intersight Private Virtual Appliance 1.1.x", M, "10.110.2.11", "UCS management (Intersight Managed Mode, air-gapped/private)", 16, 64, "Intersight PVA", "Compute Team", "Vendor hardening guide + NDM SRG")
_v("ohno-ssm01", "Cisco Smart Software Manager On-Prem 8 (RHEL-based appliance)", M, "10.110.2.12", "Cisco license management (offline sync)", 2, 8, "SSM On-Prem 8-202x", "Network Team", "Vendor hardening guide")
for i in (1, 2):
    _v(f"ohno-dc0{i}", WS22, P, f"10.110.20.1{i}", "AD DS domain controller, DNS, DFS Namespace, Global Catalog (fea.example.gov forest root)", 4, 16, "AD DS / DNS", "Identity Team", "DISA AD Domain STIG + WS2022 DC STIG (OHNO-BL-DC-v2)")
_v("ohno-dhcp01", WS22, P, "10.110.20.20", "DHCP server (failover with ohno-dhcp02), IPAM", 2, 8, "DHCP Server role", "Identity Team")
_v("ohno-aadc01", WS22, P, "10.110.20.30", "Microsoft Entra Connect Sync – active server (GCC High)", 4, 16, "Entra Connect Sync 2.5.x", "Identity Team", "WS2022 STIG + Tier 0 hardening (OHNO-BL-T0-v1)")
_v("ohno-exh01", "Windows Server 2022 Datacenter + Exchange Server 2019 CU15", P, "10.110.20.35", "Exchange hybrid management server (recipient management only, no mailboxes)", 4, 32, "Exchange Server 2019 CU15 (EXTENDED SUPPORT ENDED 2025-10-14)", "Identity Team")
_v("ohno-cm01", WS22, P, "10.110.21.10", "MECM primary site server (site code FEA)", 8, 32, "Configuration Manager 2509", "Endpoint Mgmt Team")
_v("ohno-sup01", WS22, P, "10.110.21.11", "MECM software update point (WSUS, HTTPS)", 4, 16, "WSUS 10.0.20348 / MECM SUP", "Endpoint Mgmt Team")
for i in (1, 2):
    _v(f"ohno-cmdp0{i}", WS22, P, f"10.110.21.2{i}", "MECM distribution point", 4, 8, "MECM DP", "Endpoint Mgmt Team")
for i in (1, 2):
    _v(f"ohno-sql0{i}", WS22, P, f"10.110.21.3{i}", "SQL Server 2022 Always On AG node (MECM, SolarWinds, Secret Server DBs)", 8, 64, "SQL Server 2022 Enterprise CU2x", "Identity Team", "DISA MS SQL Server 2016 Instance STIG (applied to 2022) + WS2022 STIG")
_v("ohno-ca01", WS22, M, "10.110.20.40 (isolated)", "Offline root CA (powered off; started for CRL signing quarterly)", 2, 8, "AD CS (Root)", "Identity Team", status="Powered off (offline root)")
_v("ohno-ca02", WS22, P, "10.110.20.41", "Enterprise issuing CA (device, server, Wi-Fi EAP-TLS certificates); keys in TPM-backed KSP", 4, 8, "AD CS (Issuing), NDES disabled", "Identity Team")
_v("ohno-prt01", WS19, P, "10.110.22.10", "Legacy print server (multifunction devices) – SMB signing not enforced", 2, 8, "Print Server role", "Endpoint Mgmt Team")
_v("ohno-vbr01", WS22, M, "10.110.40.10", "Veeam Backup & Replication server (PDC-1), workgroup (not domain-joined)", 8, 32, "Veeam Backup & Replication 12.3.1", "Backup Team", "Veeam Security & Compliance Analyzer + WS2022 STIG")
for i in (1, 2):
    _v(f"ohno-vbrpx0{i}", WS22, P, f"10.110.40.1{i}", "Veeam VMware backup proxy (hot-add/NBD)", 8, 16, "Veeam proxy 12.3.1", "Backup Team")
_v("ohno-sw01", WS22, M, "10.110.60.20", "SolarWinds Observability Self-Hosted – main polling engine & web console", 8, 32, "SolarWinds Observability Self-Hosted 2025.4", "NOC")
_v("ohno-swape01", WS22, M, "10.110.60.21", "SolarWinds additional polling engine (campus)", 4, 16, "SolarWinds APE 2025.4", "NOC")
_v("ohno-ss01", WS22, M, "10.110.60.30", "Delinea Secret Server (privileged credential vault & session proxy)", 4, 16, "Delinea Secret Server 11.7", "Identity Team")
for i in (1, 2):
    _v(f"ohno-mid0{i}", WS22, P, f"10.110.22.2{i}", "ServiceNow MID Server (discovery, orchestration)", 4, 8, "ServiceNow MID Server (Zurich)", "ITSM Team")
for i in (1, 2):
    _v(f"ohno-syslog0{i}", RH, M, f"10.110.60.4{i}", "Syslog collector (syslog-ng TLS) + Splunk heavy forwarder to ESC", 4, 16, "syslog-ng 4.8; Splunk Enterprise HF 10.0.2", "NOC")
_v("ohno-nessus01", RH, M, "10.110.60.50", "Nessus scanner (managed by ESC Tenable Security Center)", 4, 8, "Nessus 10.9.3", "ESC Vulnerability Mgmt (inherited service)")
_v("ohno-fs-ns01", "NetApp ONTAP SVM (not a VM)", "AFF A400", "10.110.20.60", "CIFS SVM 'svm_files' – departmental shares (SMB 3.1.1, encryption required)", 0, 0, "ONTAP 9.16.1P5", "Storage Team", "NetApp ONTAP 9 DSC STIG V2R1 (OHNO-BL-ONTAP-v1)")
# APS-2
_v("ohno-vc02", "VMware vCenter Server Appliance 8.0 U3k (Photon OS 4.0)", A, "10.130.2.10", "vCenter – APS-2 cluster (Enhanced Linked Mode)", 8, 30, "vCenter Server 8.0 U3k", "Compute Team", "DISA VMware vSphere 8.0 vCenter STIG V2R2 (OHNO-BL-VCSA8-v1)")
_v("ohno-dc03", WS22, A, "10.130.20.11", "AD DS domain controller, DNS (APS-2 site)", 4, 16, "AD DS / DNS", "Identity Team", "DISA AD Domain STIG + WS2022 DC STIG (OHNO-BL-DC-v2)")
_v("ohno-dhcp02", WS22, A, "10.130.20.20", "DHCP failover partner", 2, 8, "DHCP Server role", "Identity Team")
_v("ohno-aadc02", WS22, A, "10.130.20.30", "Entra Connect Sync – staging mode server", 4, 16, "Entra Connect Sync 2.5.x", "Identity Team", "WS2022 STIG + Tier 0 hardening (OHNO-BL-T0-v1)")
_v("ohno-vbr02", WS22, A, "10.130.40.10", "Veeam Backup & Replication server (APS-2, backup copy jobs)", 8, 32, "Veeam Backup & Replication 12.3.0 (unpatched build)", "Backup Team", "Veeam Security & Compliance Analyzer + WS2022 STIG")
_v("ohno-ss02", WS22, A, "10.130.60.30", "Delinea Secret Server (DR node)", 4, 16, "Delinea Secret Server 11.7", "Identity Team")
_v("ohno-syslog03", RH, A, "10.130.60.41", "Syslog collector (APS-2)", 4, 16, "syslog-ng 4.8; Splunk HF 10.0.2", "NOC")

def vms():
    return VMS

# --------------------------------------------------------------------------------------------
# Software inventory
# (vendor, product, version, category, function, license, deployed, fips, eol, ops_cots, ms365)
# --------------------------------------------------------------------------------------------
SOFTWARE = [
    ("Microsoft", "Microsoft 365 GCC High – Exchange Online", "SaaS (Service release current)", "Collaboration – e-mail", "Agency mailboxes; hybrid recipient management from ohno-exh01", "M365 G5 GCC High – 6,400 seats", "SaaS (FedRAMP High)", "Microsoft FIPS 140 validated (service)", "SaaS", True, True),
    ("Microsoft", "Microsoft 365 GCC High – SharePoint Online & OneDrive", "SaaS", "Collaboration – content", "Intranet, team sites, user file storage (Known Folder Move)", "Included in G5", "SaaS (FedRAMP High)", "Microsoft FIPS 140 validated (service)", "SaaS", True, True),
    ("Microsoft", "Microsoft Teams (GCC High)", "SaaS", "Collaboration – meetings/chat", "Chat, meetings, Teams Phone with Direct Routing (future)", "Included in G5", "SaaS (FedRAMP High)", "Microsoft FIPS 140 validated (service)", "SaaS", True, True),
    ("Microsoft", "Microsoft 365 Apps for enterprise", "Monthly Enterprise Channel (v25xx)", "Productivity", "Word, Excel, PowerPoint, Outlook on GFE & PAW-excluded endpoints (deployed by MECM)", "Included in G5", "≈ 6,200 endpoints (not in OHNO boundary – deployed by OHNO MECM)", "Windows CNG FIPS", "Continuous", True, True),
    ("Microsoft", "Microsoft Entra ID (GCC High) & Entra Connect Sync", "Connect Sync 2.5.x", "Identity", "Hybrid identity sync; PIV certificate-based authentication; Conditional Access", "Included in G5 (Entra ID P2)", "ohno-aadc01/02", "TLS 1.2; Windows CNG FIPS", "Version retire per Microsoft lifecycle", True, True),
    ("Microsoft", "Microsoft Purview (GCC High) – DLP, retention, eDiscovery", "SaaS", "Compliance", "Records retention, DLP policies for CUI/PII labels", "Included in G5", "SaaS (FedRAMP High)", "Service", "SaaS", True, True),
    ("Microsoft", "Exchange Server 2019 (hybrid management)", "CU15", "Messaging (on-prem mgmt)", "Recipient management for synced mailboxes – to be replaced by Exchange SE / management tools", "Hybrid license (free)", "ohno-exh01", "Windows CNG FIPS", "2025-10-14 (ENDED)", True, True),
    ("Microsoft", "Windows Server 2022 Datacenter", "21H2 (20348.x)", "Operating system", "Server OS for identity, management and application VMs", "Datacenter core licenses (EA)", "Most VMs + ohno-dc05", "FIPS GPO (CNG validated)", "2031-10-14", True, False),
    ("Microsoft", "Windows Server 2019 Standard", "1809 (17763.x)", "Operating system", "Legacy print server only", "EA", "ohno-prt01", "FIPS GPO", "2029-01-09", True, False),
    ("Microsoft", "Active Directory Domain Services / DNS / DHCP / AD CS", "Windows Server 2022 roles", "Identity & infrastructure", "Forest fea.example.gov, AD-integrated DNS, DHCP failover, enterprise PKI", "Included with Windows Server", "DCs, DHCP, CA servers", "CNG FIPS; CA keys TPM-backed", "With OS", True, False),
    ("Microsoft", "Microsoft Configuration Manager (MECM)", "2509", "Endpoint management", "OS deployment, patching (SUP/WSUS), software distribution, compliance baselines", "EA (Core CAL)", "ohno-cm01, sup01, cmdp01/02", "HTTPS-only (Enhanced HTTP disabled), PKI certs", "Current branch – 18 months per release", True, False),
    ("Microsoft", "SQL Server 2022 Enterprise", "16.0 CU2x", "Database", "Always On AG for MECM, SolarWinds, Secret Server databases", "Core licenses (EA)", "ohno-sql01/02", "TDE with certificates; TLS 1.2 FIPS", "2033-01-11", True, False),
    ("Microsoft", "Windows 11 Enterprise (PAW image)", "24H2", "Operating system", "Privileged Access Workstations", "EA (E5)", "14 PAWs", "CNG FIPS; BitLocker XTS-AES-256", "2027-10-12 (24H2 Enterprise)", True, False),
    ("Microsoft", "Windows LAPS", "Built-in (WS2022/Win11)", "Credential management", "Unique rotating local admin passwords escrowed to AD (encrypted)", "Included", "All Windows servers & PAWs", "AES-256 (DPAPI-NG)", "With OS", False, False),
    ("Broadcom (VMware)", "VMware vSphere Foundation 8 – ESXi / vCenter Server", "8.0 U3k", "Virtualization", "Hypervisor and management for all VMs", "VVF subscription – 22 hosts / 1,408 cores", "ohno-esx01–16, esx21–26; ohno-vc01/02", "FIPS 140 mode (ESXi/vCenter default on 8.0 U3)", "2027-10-11 (general support)", True, False),
    ("Cisco", "Cisco Intersight (Private Virtual Appliance) / UCS firmware", "PVA 1.1.x; server fw 5.2–5.3", "Compute management", "UCS X-Series and C-Series policy, firmware, telemetry (no cloud connectivity)", "Intersight Essentials/Advantage term", "ohno-intersight01; UCS fleet", "TLS 1.2 FIPS", "Per Cisco EoL bulletins", True, False),
    ("Cisco", "Cisco NX-OS (Nexus 9000)", "10.4(5)M", "Network OS", "Data center VXLAN EVPN fabric", "Cisco DCN Advantage", "ohno-spn*, ohno-lf*", "FIPS mode enabled", "Long-lived release", True, False),
    ("Cisco", "Cisco IOS XE (Catalyst 8000 / 9000, C9800)", "17.12.4", "Network OS", "WAN, campus core/access, wireless controllers", "DNA/Network Advantage", "Routers, C9500, C9300, C9800", "FIPS mode enabled", "17.12 extended maintenance", True, False),
    ("Cisco", "Cisco IOS XE (legacy Catalyst 3850)", "16.12.12", "Network OS", "Legacy access stacks IDF-B6/B7", "Expired support", "4 switches", "Not validated", "2025-10-31 (ENDED)", True, False),
    ("Cisco", "Cisco Secure Firewall Threat Defense / Management Center", "7.4.2.3", "Firewall / IPS / VPN", "Edge & DC segmentation, Snort 3 IPS, URL filtering, Secure Client VPN", "Threat + URL + Malware Defense subs", "ohno-fw01/02, fw21/22, ohno-fmc01", "FIPS/CC mode", "7.4 long-term", True, False),
    ("Cisco", "Cisco Secure Client (AnyConnect)", "5.1.x", "Remote access", "Always-on VPN for GFE (posture via ISE)", "Secure Client Premier", "≈ 6,200 GFE (managed by OHNO)", "FIPS mode", "Continuous", True, False),
    ("Cisco", "Cisco Identity Services Engine (ISE)", "3.3 Patch 4 + CSCww39530 hot patch", "Network access control", "802.1X/EAP-TLS, MAB profiling, posture, TACACS+ device admin", "ISE Premier – 8,000 endpoints; Device Admin", "ohno-ise01–04", "FIPS mode on PAN/MnT; PSN pending (POA&M)", "Per Cisco EoL bulletin", True, False),
    ("Cisco", "Cisco Catalyst Center", "2.3.7.9", "Network management", "Campus automation, software image management, assurance", "DNA Advantage", "ohno-catc01", "FIPS mode", "Per Cisco EoL bulletin", True, False),
    ("Cisco", "Cisco Smart Software Manager On-Prem", "8-202x", "Licensing", "Offline Smart Licensing", "Included", "ohno-ssm01", "TLS 1.2", "Continuous", False, False),
    ("NetApp", "NetApp ONTAP", "9.16.1P5", "Storage OS", "NFS datastores, CIFS file services, SnapMirror, Snapshot, ARP (autonomous ransomware protection)", "ONTAP One", "AFF A400, AFF C250", "FIPS 140 mode; NSE self-encrypting drives + NVE", "Per NetApp support policy", True, False),
    ("Veeam Software", "Veeam Backup & Replication", "12.3.1 (PDC) / 12.3.0 (APS – unpatched)", "Backup & recovery", "VM image backups, hardened immutable repositories, backup copy to APS-2", "Veeam Data Platform Advanced – 60 instances / 22 sockets", "ohno-vbr01/02, proxies, repos", "FIPS-compliant operation mode enabled", "Per Veeam lifecycle", True, False),
    ("SolarWinds", "SolarWinds Observability Self-Hosted (NPM, SAM, NCM)", "2025.4", "Network & systems monitoring", "NOC monitoring, alerting, config backup (NCM)", "Subscription – 2,500 elements", "ohno-sw01, ohno-swape01", "FIPS mode enabled", "Per vendor lifecycle", True, False),
    ("Delinea", "Delinea Secret Server (on-premises)", "11.7", "Privileged access", "Vaulting/rotation of privileged & service credentials; SSH/RDP session proxy & recording", "Platinum – 80 users", "ohno-ss01/02", "FIPS mode (Windows CNG)", "Per vendor lifecycle", True, False),
    ("ServiceNow", "ServiceNow MID Server", "Zurich release", "ITSM integration", "Discovery & orchestration for agency ServiceNow tenant", "Included with ITSM", "ohno-mid01/02", "TLS 1.2 mTLS", "With platform release", True, False),
    ("Red Hat", "Red Hat Enterprise Linux", "9.6", "Operating system", "Veeam repositories, syslog collectors, Nessus scanner", "Subscriptions (6)", "Linux VMs/servers", "FIPS mode at install", "2032-05-31", False, False),
    ("Balabit / One Identity", "syslog-ng Open Source Edition", "4.8.1", "Log collection", "TLS syslog receivers", "Open source", "ohno-syslog01–03", "OpenSSL FIPS provider", "Community", False, False),
    ("Splunk LLC (Cisco)", "Splunk Universal Forwarder / Heavy Forwarder", "10.0.2", "Log forwarding (ESC common control)", "Forward Windows/Linux and syslog data to ESC Splunk", "Covered by ESC license", "All Windows/Linux hosts; syslog collectors", "FIPS mode", "2027-07-28", False, False),
    ("CrowdStrike, Inc.", "CrowdStrike Falcon sensor (ESC common control)", "7.27 (N-1 policy)", "EDR / NGAV", "Endpoint protection managed by ESC SOC", "Covered by ESC subscription", "All Windows/Linux servers & PAWs", "FIPS-validated module", "SaaS", False, False),
    ("Tenable, Inc.", "Nessus scanner (ESC-managed)", "10.9.3", "Vulnerability scanning (ESC common control)", "Credentialed scans of OHNO assets, results to ESC Tenable SC", "Covered by ESC", "ohno-nessus01", "FIPS mode", "2027-12-31", False, False),
    ("Microchip", "SyncServer S650 firmware", "5.2", "Time services", "GNSS-disciplined Stratum-1 NTP", "Hardware support", "ohno-ntp01/02/21", "TLS/SHA-256 NTP keys", "Hardware lifecycle", False, False),
    ("Opengear", "Opengear Operations Manager OS", "25.x", "Console management", "OOB serial console access", "Hardware support", "ohno-con01/02", "FIPS mode not supported – OOB VLAN isolation", "Hardware lifecycle", False, False),
]

def software():
    return [dict(uid=f"OHNO-SW-{i:03d}", vendor=s[0], product=s[1], version=s[2], category=s[3], func=s[4], license=s[5],
                 deployed=s[6], fips=s[7], eol=s[8], ops=s[9], ms365=s[10], ccb=f"OHNO-CCB-2026-{40+i*2:03d}")
            for i, s in enumerate(SOFTWARE, 1)]

OPS_COTS = [s for s in SOFTWARE if s[9]]
MS365 = [s for s in SOFTWARE if s[10]]

# --------------------------------------------------------------------------------------------
# POA&M
# --------------------------------------------------------------------------------------------
POAM = [
    dict(id="OHNO-POAM-2026-001", controls="SI-2, RA-5", weakness="Veeam Backup & Replication at APS-2 running unpatched 12.3.0 build (CVE-2025-23120, critical deserialization RCE)",
         desc="ohno-vbr02 was restored from a pre-patch snapshot during DR maintenance and runs 12.3.0, which is affected by CVE-2025-23120 (fixed in 12.3.1). Risk reduced because server is workgroup-joined, but the build remains below vendor minimum.",
         source="Tenable Security Center (ESC) – weekly credentialed scan", srcid="Nessus plugin 232985 (CVE-2025-23120)", assets="OHNO-VM-034 (ohno-vbr02)",
         poc="Backup Team (L. Okonkwo)", resources="Internal labor (6 hrs)", plan="Apply Veeam 12.3.1 cumulative patch (or later) in emergency change; validate backup copy jobs; rescan.",
         detected=D(2026, 10, 31), due=D(2026, 11, 15), milestones="1) Emergency change ECR-2026-0912 approved (2026-11-04) ✔; 2) Patch applied (2026-11-19) ✔; 3) Rescan & close (2026-11-21)",
         changes="Milestone 2 moved from 2026-11-12 to 2026-11-19: backup copy chain had to complete before patching.", vendor="No", risk="Critical", adj="High", adjust="Workgroup (non-domain) deployment and backup VLAN isolation reduce attack surface; rating adjusted to High pending patch.",
         status="Ongoing", closed=None, comments="First found 2026-10-10, remediated 2026-10-14, reappeared 2026-10-31 after snapshot restore. Overdue; patched 2026-11-19, awaiting rescan."),
    dict(id="OHNO-POAM-2026-002", controls="SA-22, CM-8", weakness="Exchange Server 2019 hybrid management server past end of extended support (2025-10-14)",
         desc="ohno-exh01 runs Exchange Server 2019 CU15 solely for recipient management of synced mailboxes. Microsoft extended support ended 2025-10-14; no further security updates are provided.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F01", assets="OHNO-VM-008 (ohno-exh01)",
         poc="Identity Team (P. Ilunga)", resources="Internal labor (60 hrs); Exchange SE (no added license cost under hybrid)", plan="In-place migrate to Exchange Server Subscription Edition or retire server using the Exchange Management Tools-only recipient management model; remove from network.",
         detected=D(2026, 10, 2), due=D(2026, 11, 1), milestones="1) Design decision (2026-10-15) ✔ – management-tools-only model; 2) Pilot (2026-11-20); 3) Decommission exh01 (2026-12-18)",
         changes="Milestone 3 moved from 2026-10-30 to 2026-12-18: Exchange hybrid writeback dependency discovered.", vendor="No", risk="High", adj="High",
         status="Delayed", closed=None, comments="Overdue; AO briefed 2026-11-03. Server restricted to PAW VLAN access only."),
    dict(id="OHNO-POAM-2026-003", controls="SA-22, CM-8, SI-2", weakness="Cisco Catalyst 3850 access stacks past Last Date of Support (2025-10-31)",
         desc="Two IDF access stacks (IDF-B6, IDF-B7; 4 switches) remain on WS-C3850-48P running IOS XE 16.12.12; no further PSIRT fixes; not FIPS-validated at this release.",
         source="ISSO lifecycle review / Catalyst Center EoX report", srcid="EOX-2026-Q3", assets="OHNO-HW-051, OHNO-HW-052",
         poc="Network Team (K. Morrow)", resources="$46K – 4× C9300-48UXM + licenses (FY27 Q1 funding)", plan="Replace with C9300-48UXM stacks; interim: restrict management plane to OOB, disable HTTP server, apply ISE ACLs.",
         detected=D(2026, 8, 20), due=D(2027, 2, 26), milestones="1) Interim hardening (2026-09-15) ✔; 2) Hardware received (2027-01-15); 3) Cutover (2027-02-26)",
         changes="", vendor="Yes – procurement/funding", risk="High", adj="Moderate", adjust="Compensating: management plane reachable only from OOB; HTTP/HTTPS server disabled; 802.1X enforced; switch traffic inspected at distribution.",
         status="Ongoing", closed=None, comments="Funding approved 2026-10-28."),
    dict(id="OHNO-POAM-2026-004", controls="CP-4, CP-4(1), CP-7", weakness="Functional failover to APS-2 not tested in the last 12 months",
         desc="ISCP tabletop held 2026-07-23; full functional failover of identity, file and tenant VM tiers to APS-2 has not been executed.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F04", assets="OHNO (system-wide); APS-2",
         poc="ISSO (J. Whitfield) / Compute Team", resources="Internal labor (120 hrs); weekend maintenance window", plan="Execute Veeam/SnapMirror failover of Tier 1 VMs to APS-2 with measured RTO 12 h / RPO 4 h; produce after-action report.",
         detected=D(2026, 10, 2), due=D(2027, 3, 31), milestones="1) Test plan approved (2026-12-12); 2) Failover exercise (2027-02-20); 3) AAR & ISCP update (2027-03-31)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-005", controls="IA-2(1), AC-6(5), IA-5", weakness="Six legacy network devices use local administrator accounts instead of TACACS+ via ISE",
         desc="Catalyst 3850 stacks, two Opengear console servers and two SyncServer appliances authenticate administrators with shared local accounts; MFA is not enforced on these devices.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F06", assets="OHNO-HW-051, OHNO-HW-052, OHNO-HW-066, OHNO-HW-067, OHNO-HW-064, OHNO-HW-065",
         poc="Network Team (R. Saavedra)", resources="Internal labor (24 hrs)", plan="Configure TACACS+/RADIUS to ISE with PIV-backed MFA where supported; vault local break-glass in Secret Server with check-out workflow; retire 3850s (POA&M-003).",
         detected=D(2026, 10, 2), due=D(2026, 12, 31), milestones="1) Local creds vaulted & rotated (2026-10-20) ✔; 2) Opengear/SyncServer RADIUS (2026-12-01); 3) 3850 retirement tracked in -003",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-006", controls="AU-2, AU-12, AU-6", weakness="UCS Fabric Interconnect and NetApp ONTAP audit logs not forwarded to ESC Splunk",
         desc="FI and ONTAP send logs to local syslog collectors, but the collectors' Splunk HF outputs omit the ucs and ontap sourcetypes; logs are not reviewed by the SOC.",
         source="ISSO ConMon log-coverage review", srcid="CONMON-2026-09-LOG", assets="OHNO-HW-001, OHNO-HW-002, OHNO-HW-024, OHNO-HW-025, OHNO-VM-026, OHNO-VM-027",
         poc="NOC (T. Lindgren)", resources="Internal labor (12 hrs); ESC content support", plan="Update HF outputs.conf; install Cisco UCS and NetApp add-ons on ESC; validate ESC data model mapping and alerting.",
         detected=D(2026, 9, 18), due=D(2026, 12, 17), milestones="1) HF configuration change (2026-10-29) ✔; 2) ESC add-on deployment (2026-11-25); 3) Validation (2026-12-10)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-007", controls="CM-6, SC-8", weakness="SMB signing not required on legacy print server ohno-prt01 (Windows Server 2019)",
         desc="Server-side SMB signing is not required (RequireSecuritySignature = 0) to support older MFD scan-to-folder functions.",
         source="Tenable Security Center (ESC) – credentialed scan", srcid="Nessus plugin 57608 (SMB Signing not required)", assets="OHNO-VM-017 (ohno-prt01)",
         poc="Endpoint Mgmt Team (S. Haddad)", resources="MFD firmware update (vendor)", plan="Update MFD firmware to SMB 3 with signing; enable RequireSecuritySignature; migrate print services to WS2022 (Universal Print evaluation).",
         detected=D(2026, 9, 24), due=D(2026, 12, 23), milestones="1) MFD firmware updated on 60% of fleet (2026-11-14) ✔; 2) Remaining MFDs (2026-12-09); 3) Enforce signing (2026-12-16)",
         changes="", vendor="Yes – MFD firmware", risk="Moderate", adj="Moderate", status="Ongoing – Vendor Dependency", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-008", controls="CM-6, CM-2", weakness="UCS X210c M7 compute nodes (6) on firmware 5.2(2) below OHNO baseline 5.3(0)",
         desc="Intersight PVA reports esx11–esx16 on 5.2(2.240080) with open Cisco field advisories for BIOS/CIMC; baseline OHNO-BL-UCS-v1 requires 5.3(0.250021).",
         source="Cisco Intersight PVA advisories", srcid="Intersight Advisory SYN-UCS-2026-0412", assets="OHNO-HW-015 – OHNO-HW-020",
         poc="Compute Team (D. Petrossian)", resources="Internal labor (16 hrs)", plan="Rolling firmware upgrade via Intersight server profile with DRS evacuation; validate vSAN-free cluster health.",
         detected=D(2026, 10, 7), due=D(2026, 12, 6), milestones="1) esx11–13 upgraded (2026-11-15) ✔; 2) esx14–16 (2026-11-29)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments="3 of 6 complete."),
    dict(id="OHNO-POAM-2026-009", controls="SC-13, IA-7", weakness="Cisco ISE Policy Service Nodes not operating in FIPS mode",
         desc="ISE PAN/MnT nodes run FIPS mode; PSN nodes ohno-ise03/04 were deployed without FIPS mode due to legacy PEAP-MSCHAPv2 dependency for 41 IoT devices.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F09", assets="OHNO-HW-061, OHNO-HW-062",
         poc="Network Team (R. Saavedra)", resources="Internal labor (40 hrs); IoT certificate enrollment", plan="Move IoT devices to EAP-TLS or MAB with profiling; enable FIPS mode on PSNs (requires node restart).",
         detected=D(2026, 10, 2), due=D(2027, 1, 29), milestones="1) IoT migration plan (2026-11-13) ✔; 2) Device migration (2027-01-08); 3) Enable FIPS mode (2027-01-22)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-010", controls="CM-6", weakness="Windows Server 2022 STIG CAT II findings on MECM distribution points",
         desc="SCAP scans show 9 CAT II findings (e.g., WN22-CC-000330 WinRM Basic auth, WN22-SO-000250 UAC elevation prompt) on ohno-cmdp01/02 built outside the golden template.",
         source="Nessus STIG compliance audit (ESC) / weekly scan", srcid="DISA WS2022 STIG V2R4; Nessus plugin 166555", assets="OHNO-VM-011, OHNO-VM-012",
         poc="Endpoint Mgmt Team (S. Haddad)", resources="Internal labor (8 hrs)", plan="Move DPs into STIG GPO-linked OU; rebuild from OHNO WS2022 template; rescan.",
         detected=D(2026, 10, 24), due=D(2027, 1, 22), milestones="1) OU move & GPO (2026-11-12) ✔; 2) Rescan (2026-11-26)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-011", controls="PE-14, PE-15", weakness="Two leak-detection sensors under raised floor in Data Hall A inoperable",
         desc="FEA Facilities BMS reports sensor zones A-07 and A-09 offline since 2026-09-02 (common control dependency).",
         source="NOC BMS telemetry review", srcid="BMS-ALM-2026-0902", assets="PDC-1 Data Hall A (FEA Facilities)",
         poc="FEA Facilities (R. Delacroix) / ISSO", resources="Facilities maintenance contract", plan="Facilities to replace sensor cable runs; OHNO to verify BMS telemetry and NOC alarm.",
         detected=D(2026, 9, 3), due=D(2026, 12, 2), milestones="1) Work order FAC-WO-88213 issued (2026-09-05) ✔; 2) Parts received (2026-11-10) ✔; 3) Installation (2026-11-30)",
         changes="", vendor="Yes – Facilities contractor", risk="Moderate", adj="Low", adjust="Daily manual walk-through by NOC added (compensating) until repaired.",
         status="Ongoing", closed=None, comments="Common control weakness inherited from FEA Facilities."),
    dict(id="OHNO-POAM-2026-012", controls="MP-6, SR-12", weakness="Media sanitization records incomplete for 3 failed NetApp drives",
         desc="Three NVMe drives replaced in 2026-Q2 lack destruction certificates in the media log, though the Non-Returnable Disk entitlement means they were retained on site.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F12", assets="OHNO-HW-024, OHNO-HW-025 (drives S/N on file)",
         poc="Storage Team (M. Greaves)", resources="None", plan="Locate retained drives in secure cage; destroy via NSA-listed disintegrator; record certificates; add check to RMA SOP.",
         detected=D(2026, 10, 2), due=D(2026, 11, 30), milestones="1) Drives located (2026-10-09) ✔; 2) Destruction & certificates (2026-11-06) ✔; 3) SOP update (2026-11-25)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-013", controls="SC-8, SC-13, IA-3", weakness="SNMPv2c enabled on UPS network management cards in Data Hall A",
         desc="FEA Facilities-owned UPS NMCs (polled by SolarWinds) expose SNMPv2c read community; NMC firmware lacks SNMPv3 AES support.",
         source="Tenable Security Center (ESC) – network scan", srcid="Nessus SNMP default/known community detection", assets="FEA Facilities UPS NMCs (OOB VLAN 10)",
         poc="NOC (T. Lindgren) / FEA Facilities", resources="NMC card replacement (Facilities budget)", plan="Replace NMCs with SNMPv3-capable cards; interim ACL restricting SNMP to ohno-sw01 only on OOB VLAN.",
         detected=D(2026, 8, 12), due=D(2027, 4, 30), milestones="1) Interim ACL (2026-08-20) ✔; 2) Cards procured (2027-02-15); 3) Replacement (2027-04-30)",
         changes="", vendor="Yes – Facilities procurement", risk="Moderate", adj="Low", adjust="Read-only community; OOB VLAN unreachable from user networks; ACL limits to one poller.",
         status="Risk Accepted (pending AO) – Ongoing", closed=None, comments="Deviation DR-OHNO-004."),
    dict(id="OHNO-POAM-2026-014", controls="AC-2, AC-2(3)", weakness="37 enabled AD user accounts inactive > 90 days",
         desc="Quarterly account review found 37 stale accounts (separated contractors) not disabled; automated inactivity disablement script failed silently after a scheduled task credential expired.",
         source="ISSO quarterly account review", srcid="ACCT-REV-2026-Q3", assets="AD DS (fea.example.gov)",
         poc="Identity Team (P. Ilunga)", resources="None", plan="Disable accounts; re-implement inactivity disablement with gMSA-run task and failure alerting to ESC.",
         detected=D(2026, 9, 30), due=D(2026, 10, 30), milestones="1) Accounts disabled (2026-10-01) ✔; 2) gMSA task & alerting (2026-10-21) ✔",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Closed", closed=D(2026, 10, 21), comments="Evidence EV-OHNO-0217."),
    dict(id="OHNO-POAM-2026-015", controls="CM-8, CM-8(3)", weakness="14 wireless APs on network not recorded in inventory",
         desc="Catalyst Center reported 14 joined APs absent from the OHNO inventory after a Building B renovation.",
         source="ISSO monthly inventory reconciliation", srcid="CONMON-2026-09-INV", assets="C9130AXI pool",
         poc="Network Team (K. Morrow)", resources="None", plan="Reconcile, tag and add to inventory; enable Catalyst Center → ServiceNow CMDB integration.",
         detected=D(2026, 9, 12), due=D(2026, 10, 12), milestones="1) Inventory updated (2026-09-19) ✔; 2) CMDB integration (2026-10-09) ✔",
         changes="", vendor="No", risk="Low", adj="Low", status="Closed", closed=D(2026, 10, 9), comments=""),
    dict(id="OHNO-POAM-2026-016", controls="PE-8", weakness="Data center visitor access records not reviewed monthly (June–August 2026)",
         desc="Visitor log reviews for Data Hall A were not documented for three months during facilities staffing gap.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F14", assets="PDC-1 Data Hall A",
         poc="FEA Facilities (R. Delacroix)", resources="None", plan="Resume monthly reviews with ISSO countersignature; automate export from PACS.",
         detected=D(2026, 9, 26), due=D(2026, 12, 26), milestones="1) September & October reviews (2026-11-05) ✔",
         changes="", vendor="No", risk="Low", adj="Low", status="Closed", closed=D(2026, 11, 5), comments="Evidence EV-OHNO-0240."),
    dict(id="OHNO-POAM-2026-017", controls="IR-3, IR-3(2)", weakness="IR test did not exercise network-infrastructure compromise scenario",
         desc="2026 IR exercise covered ransomware on file servers but not compromise of network management plane (e.g., edge device exploitation).",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-OHNO-2026-F15", assets="OHNO (programmatic)",
         poc="ISSO (J. Whitfield) / ESC IR Lead", resources="Internal labor (40 hrs)", plan="Joint OHNO/ESC tabletop using CISA edge-device advisories; update IRP network annex.",
         detected=D(2026, 10, 2), due=D(2027, 4, 30), milestones="1) Scenario (2027-02-01); 2) Exercise (2027-03-25); 3) AAR (2027-04-30)",
         changes="", vendor="No", risk="Low", adj="Low", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-018", controls="SA-9, CA-3", weakness="Microsoft 365 GCC High customer responsibility matrix not reconciled to OHNO SSP",
         desc="OHNO relies on M365 GCC High for identity and collaboration, but the Microsoft CRM was not reviewed and mapped to OHNO control statements; SCuBA baseline results not attached.",
         source="ISSM package review", srcid="ISSM-REV-2026-21", assets="M365 GCC High tenant (OHNO-SW-001 – 006)",
         poc="ISSM (D. Brightwater)", resources="Internal labor (30 hrs)", plan="Map CRM to SSP; run CISA ScubaGear against tenant; remediate gaps; attach report.",
         detected=D(2026, 9, 9), due=D(2026, 12, 8), milestones="1) ScubaGear run (2026-10-16) ✔ – 7 gaps; 2) CRM mapping (2026-11-20); 3) Gap remediation (2026-12-08)",
         changes="", vendor="No", risk="Low", adj="Low", status="Ongoing", closed=None, comments=""),
    dict(id="OHNO-POAM-2026-019", controls="AT-3", weakness="Role-based training incomplete for 4 NOC engineers",
         desc="4 of 16 network engineers had not completed annual RBT (FEA RBT-210 Network Security).",
         source="ISSO training review", srcid="TRN-2026-Q3", assets="Personnel",
         poc="NOC Manager (K. Morrow)", resources="None", plan="Complete training or suspend privileged access.",
         detected=D(2026, 9, 1), due=D(2026, 10, 1), milestones="1) All training complete (2026-09-26) ✔",
         changes="", vendor="No", risk="Low", adj="Low", status="Closed", closed=D(2026, 9, 26), comments=""),
]

# --------------------------------------------------------------------------------------------
# Control origination & narratives (on-prem)
# --------------------------------------------------------------------------------------------
SYS = "System-Specific"; HYB = "Hybrid (System-Specific + Common)"
COM = "Common – FEA Enterprise (OCIO)"; FAC = "Common – FEA Office of Facilities"; ESCC = "Common – ESC (FEA-OCIO-ESC-0427)"
M365 = "Hybrid – OHNO / Microsoft 365 GCC High (inherited for SaaS portion)"

def origination(cid):
    fam = cid[:2]
    if cid.endswith("-1"): return HYB
    if fam == "PE":
        if cid in ("PE-2", "PE-3", "PE-8", "PE-6", "PE-6(1)"): return HYB
        if cid in ("PE-4", "PE-5", "PE-9", "PE-16"): return HYB
        if cid == "PE-17": return COM
        return FAC
    if fam == "PS" or cid in ("AT-2", "AT-2(2)", "AT-2(3)", "AT-4", "PL-4", "PL-4(1)", "IA-12", "IA-12(2)", "IA-12(3)", "IA-12(5)", "SR-11(1)", "SA-2", "RA-5(11)", "AC-19", "AC-19(5)"):
        return COM
    if cid in ("SI-4", "SI-4(2)", "SI-4(4)", "SI-4(5)", "SI-3", "AU-6", "AU-6(1)", "AU-6(3)", "AU-7", "AU-7(1)", "IR-4(1)", "IR-5", "RA-5", "RA-5(2)", "RA-5(5)", "SI-7(7)", "CM-8(3)"):
        return ESCC if cid not in ("RA-5", "AU-6") else HYB
    if cid in ("SC-15", "SI-8", "SI-8(2)", "AC-22", "IA-8", "IA-8(1)", "IA-8(2)", "IA-8(4)", "AC-21"):
        return M365
    if cid in ("AT-3", "IR-2", "IR-6", "IR-7", "IR-7(1)", "SR-2", "SR-2(1)", "SR-5", "SR-8", "RA-3(1)", "CA-2(1)", "CA-7(1)", "AC-20", "AC-20(1)", "AC-20(2)", "IA-4(4)", "SA-4(10)", "MP-3", "SC-5", "SC-7(4)", "AU-9", "AU-11"):
        return HYB
    return SYS

def poam_map():
    m = {}
    for p in POAM:
        if p["status"].startswith("Closed"): continue
        for c in [x.strip() for x in p["controls"].split(",")]:
            m.setdefault(c, []).append(p["id"])
    return m

NARR = {
 "AC-2": "OHNO accounts are requested through ServiceNow (form IOD-AR-02) with supervisor, System Owner/data owner and ISSO approval. User identities originate in FEA HR, are provisioned to AD DS by the FEA identity workflow and synchronized to Entra ID (GCC High) by Entra Connect. Account types (standard, privileged Tier 0/1/2, service/gMSA, emergency, shared – prohibited) are defined in the OHNO Account Management SOP. Privileged accounts are reviewed monthly and standard accounts quarterly. See OHNO-POAM-2026-014 (closed).",
 "AC-2(1)": "Account management is automated via the FEA identity workflow (HR feed → AD), Entra Connect Sync, MECM collections and ISE identity groups. ServiceNow orchestrates group membership changes through the MID Server.",
 "AC-2(3)": "Accounts inactive for 35 days are disabled by a scheduled task running as a gMSA; failures generate ESC Splunk alerts. Accounts of separated users are disabled within 24 hours of HR notification.",
 "AC-2(4)": "AD account events (4720, 4722–4726, 4738, 4740, 4767, 4728/4732/4756) are forwarded to ESC Splunk; the 'OHNO – Privileged Group Change' search alerts the ISSO in real time.",
 "AC-2(5)": "Windows sessions lock after 15 minutes and RDP sessions disconnect after 15 minutes idle (GPO); network device exec-timeout is 10 minutes; web consoles time out at 15 minutes.",
 "AC-3": "Access is enforced by AD security groups and tiered administration (Tier 0 identity, Tier 1 servers, Tier 2 workstations) with authentication policy silos, vCenter roles, ONTAP RBAC, ISE TACACS+ command sets and NTFS/share ACLs on the CIFS SVM.",
 "AC-4": "Information flows are enforced by Cisco Secure Firewall (FTD) zone-based policy between Internet, campus, data center and management zones; VXLAN EVPN VRF segmentation on Nexus; ISE TrustSec SGTs and downloadable ACLs on campus switches; and isolated non-routed storage/vMotion VLANs.",
 "AC-5": "Duties are separated among Identity, Network, Compute, Storage/Backup administrators and the ISSO. Veeam four-eyes authorization is required for backup deletion; firewall policy deployment requires peer approval in FMC change management.",
 "AC-6": "Administrators use separate tiered admin accounts from PAWs only. Domain Admins is empty except break-glass; Tier 0 tasks use just-in-time group membership with 4-hour TTL (AD privileged access management feature).",
 "AC-6(1)": "Security functions (FMC policy, ISE policy sets, GPO security settings, PKI templates, Veeam immutability settings) are restricted to named roles in the OHNO Privileged Role Matrix.",
 "AC-6(2)": "Privileged users have separate non-privileged accounts for e-mail and web; PAWs block Internet browsing and e-mail clients.",
 "AC-6(5)": "Privileged accounts are limited to High Risk (Tier 4) personnel; credentials are vaulted in Delinea Secret Server with check-out approval. See OHNO-POAM-2026-005.",
 "AC-6(9)": "Privileged actions are logged by Windows advanced audit policy, ISE TACACS+ command accounting, vCenter events, ONTAP audit logs and Secret Server session recordings, forwarded to ESC Splunk (see OHNO-POAM-2026-006).",
 "AC-7": "AD fine-grained password policy locks accounts after 3 invalid attempts in 15 minutes for 15 minutes (PIV CBA is primary). Network devices enforce login block-for after 3 failures; ISE locks TACACS+ accounts after 3 failures.",
 "AC-8": "The FEA-approved system use notification is displayed via GPO interactive logon message, network device login/motd banners, and all web consoles.",
 "AC-11": "Device lock after 15 minutes is enforced by GPO on servers and PAWs (common GFE policy for user endpoints).",
 "AC-12": "RDP sessions are terminated after 8 hours or on disconnect for 15 minutes; Secure Client VPN sessions terminate after 18 hours with re-authentication.",
 "AC-17": "Remote access for FEA users uses Cisco Secure Client always-on VPN to FTD with PIV certificate authentication and ISE posture. Administrators may administer OHNO remotely only from PAWs over VPN to the PAW VLAN.",
 "AC-17(1)": "VPN sessions are monitored via FTD/FMC connection events and ISE accounting forwarded to ESC Splunk.",
 "AC-17(2)": "Remote access uses IKEv2/TLS 1.2+ with FIPS-validated cryptography (FTD in FIPS/CC mode).",
 "AC-17(3)": "Remote access terminates on two managed access points: ohno-fw01/02 (PDC-1) and ohno-fw21/22 (APS-2).",
 "AC-17(4)": "Privileged remote commands are permitted only from PAWs via VPN with Secret Server session recording.",
 "AC-18": "Corporate WLAN uses WPA3-Enterprise with EAP-TLS (device + user certificates from ohno-ca02) via Catalyst 9800 and ISE. Guest Wi-Fi is a separate FEA-managed service outside the boundary.",
 "AC-18(1)": "Wireless authentication uses EAP-TLS and encryption uses AES-GCMP-256 (WPA3-Enterprise 192-bit mode where supported).",
 "AC-18(3)": "Wireless networking is disabled on servers; PAW Wi-Fi radios are disabled by GPO (wired-only).",
 "AU-2": "OHNO logs the event types in the FEA Logging Standard and OMB M-21-31: Windows (security, system, PowerShell, Sysmon), Linux auditd, network device syslog/TACACS+ accounting, FTD connection/intrusion events, ISE authentication, vCenter events, ONTAP audit, Veeam job/audit events.",
 "AU-3": "Records include timestamp (UTC), event type, source/destination, user/identity, outcome and device; network logs include TACACS+ command text.",
 "AU-4": "Local log buffers are sized for 7 days; syslog collectors have 14 days of local spool; long-term storage is provided by ESC Splunk (12 months hot).",
 "AU-5": "ESC Splunk alerts the OHNO NOC and ISSO when an OHNO source is silent > 30 minutes or a syslog collector queue exceeds 80%.",
 "AU-6": "The ESC SOC reviews OHNO events 24×7 (common control); the OHNO ISSO reviews privileged activity, firewall change and AD Tier 0 reports weekly.",
 "AU-8": "All devices synchronize to OHNO GPS-disciplined Stratum-1 SyncServers (authenticated NTP); Windows domain hierarchy uses PDC emulator sourced from ohno-ntp01/02.",
 "AU-9": "Logs are forwarded in near-real time to ESC (immutable S3 Object Lock); local logs are writable only by system processes; syslog collectors restrict access to NOC admins.",
 "AU-11": "Audit records are retained 12 months searchable and 30 months total in ESC per OMB M-21-31 (hybrid with ESC).",
 "AU-12": "Audit generation is configured by GPO (advanced audit policy), Catalyst Center templates, NX-OS/FTD configuration templates and Intersight policies.",
 "CA-2": "Northwind Assurance Group performed an independent assessment 2026-09-08 to 2026-10-02 per the SAP. Annual assessments under the OHNO ConMon plan follow.",
 "CA-3": "Interconnections are documented in SSP §9 with ISAs/MOUs reviewed annually.",
 "CA-5": "The OHNO POA&M is maintained in the FEA GRC tool and updated monthly.",
 "CA-6": "The FEA CIO is the AO; OHNO requests a 3-year ATO with ongoing authorization.",
 "CA-7": "OHNO continuous monitoring follows the FEA ISCM strategy: weekly credentialed scans by ESC Tenable, monthly STIG compliance scans, continuous configuration drift detection (Catalyst Center, Intersight, MECM baselines), monthly inventory reconciliation and quarterly ConMon reports.",
 "CA-9": "Internal connections (PDC-1 ↔ APS-2 replication, management-plane connections) are documented and approved by the CCB.",
 "CM-2": "Baselines: STIG-hardened Windows Server 2022 and RHEL 9 VM templates, DISA ESXi/vCenter 8 STIG host profiles, Catalyst Center / NX-OS golden configs, FMC policy baselines, Intersight server profiles and ONTAP configuration. See the Security Baseline workbook.",
 "CM-2(2)": "Catalyst Center compliance, SolarWinds NCM config backups and drift reports, MECM configuration baselines and Intersight profile drift alerts maintain baselines automatically.",
 "CM-3": "Changes follow the OHNO Change Control Board (weekly) using ServiceNow change records; emergency changes are reviewed at the next CCB.",
 "CM-6": "Configuration settings follow DISA STIGs (Windows Server 2022, RHEL 9, ESXi/vCenter 8, Cisco IOS XE router/switch, NX-OS, ISE, ONTAP) and CISA SCuBA baselines for M365. See OHNO-POAM-2026-008 and -010.",
 "CM-7": "Unneeded services are disabled per STIGs; network devices disable HTTP server, CDP on edge ports, and unused interfaces are shut and placed in a blackhole VLAN.",
 "CM-7(2)": "WDAC/AppLocker policies on Tier 0 servers and PAWs; CrowdStrike Falcon prevention on all servers (ESC common control).",
 "CM-7(5)": "Tier 0 servers and PAWs enforce WDAC allow-listing; other servers use AppLocker publisher rules.",
 "CM-8": "OHNO maintains an integrated hardware/VM/software inventory reconciled monthly against Intersight, vCenter, Catalyst Center, MECM, ISE and ServiceNow CMDB.",
 "CM-8(3)": "Unauthorized devices are detected by ISE (802.1X/MAB) and Catalyst Center; unknown endpoints are placed in the quarantine VLAN. ESC Tenable discovery scans add coverage.",
 "CM-9": "The OHNO Configuration Management Plan v1.1 (2026-06) defines roles, CIs, baselines and CCB procedures.",
 "CM-11": "Users cannot install software (no local admin; WDAC/AppLocker); software is deployed only through MECM.",
 "CP-2": "The OHNO ISCP v1.2 defines RTO 12 hours and RPO 4 hours for Tier 1 services with warm standby at APS-2 (SnapMirror, Veeam backup copy, AD multi-site). See OHNO-POAM-2026-004.",
 "CP-4": "The ISCP is tested annually; the 2026 tabletop occurred 2026-07-23; functional test tracked in OHNO-POAM-2026-004.",
 "CP-6": "APS-2, ≈ 310 miles from PDC-1, stores backup copies on a hardened immutable Veeam repository and SnapMirror replicas.",
 "CP-7": "APS-2 provides alternate processing with 6 UCS X210c M7 hosts, AFF C250 storage and pre-staged network/firewall configuration.",
 "CP-8": "Dual diverse 10 Gbps MPLS circuits connect PDC-1 and APS-2; TIC/MTIPS has two circuits with diverse entry (hybrid with carrier).",
 "CP-9": "Veeam backs up all Tier 1/2 VMs daily (incremental) and weekly (synthetic full) to immutable hardened repositories (30-day immutability); backup copy to APS-2; ONTAP Snapshots hourly; AD system state daily.",
 "CP-9(1)": "SureBackup verification runs weekly; quarterly file- and VM-level restore tests are documented.",
 "CP-9(8)": "Backups are encrypted with AES-256 (Veeam FIPS-compliant mode) and repository volumes on FIPS-validated storage.",
 "CP-10": "Recovery procedures restore AD (forest recovery runbook), core services and tenant VMs from Veeam/SnapMirror with security validation before production cut-back.",
 "IA-2": "Users are uniquely identified and authenticated to AD and Entra ID with PIV smart cards (smart card required for interactive logon).",
 "IA-2(1)": "Privileged accounts require PIV (AAL3) for Windows logon and Secret Server; network devices use TACACS+ to ISE with PIV-backed MFA via Secret Server session launch. See OHNO-POAM-2026-005.",
 "IA-2(2)": "Non-privileged users authenticate with PIV; Entra Conditional Access requires phishing-resistant MFA for M365.",
 "IA-2(12)": "PIV credentials are accepted and validated against the Federal PKI with OCSP/CRL checking on DCs and Entra CBA.",
 "IA-3": "Devices authenticate with 802.1X EAP-TLS machine certificates (ohno-ca02) or MAB with ISE profiling for IoT; servers authenticate via Kerberos/machine accounts.",
 "IA-5": "Authenticators are managed per FEA Identity Standard; Windows LAPS rotates local admin passwords every 30 days; Secret Server rotates privileged/service passwords every 60 days; gMSAs used where supported.",
 "IA-5(1)": "Passwords (where PIV is not possible) are ≥ 15 characters, screened against breached-password lists, and stored only as hashes.",
 "IA-5(2)": "PKI authentication validates paths to Federal Common Policy CA G2; ohno-ca02 private keys are protected in TPM-backed KSP; offline root kept powered off.",
 "IA-7": "Authentication to cryptographic modules uses FIPS-validated modules (Windows CNG, IOS XE/NX-OS FIPS mode, ONTAP FIPS mode).",
 "IA-8": "Non-organizational users have no access to OHNO components; M365 external sharing is disabled except to approved federal domains (inherited/configured in GCC High).",
 "IR-4": "OHNO incidents are handled per the OHNO IRP annex to the FEA IRP, with detection and SOAR containment provided by ESC and infrastructure containment (switchport shutdown, ISE CoA quarantine, FTD block) executed by the NOC.",
 "IR-6": "Suspected incidents are reported to the FEA SOC (ESC) within 1 hour; the SOC reports to CISA per federal guidelines.",
 "IR-8": "The OHNO IRP Annex v1.1 (2026-06) is approved by the CISO and reviewed annually.",
 "MA-2": "Maintenance is scheduled through the CCB and performed in approved windows; records are kept in ServiceNow. Cisco/NetApp field engineers are escorted at all times.",
 "MA-3": "Maintenance tools (laptops, console cables) are OHNO-owned, scanned and approved; vendor tools are inspected before use.",
 "MA-4": "Non-local maintenance by vendors occurs only via supervised Webex screen-share initiated by OHNO staff; no vendor remote access credentials exist.",
 "MA-5": "Vendor maintenance personnel are escorted by cleared OHNO staff; access lists maintained by FEA Facilities.",
 "MA-6": "Cisco Smart Net Total Care 24x7x4 and NetApp SupportEdge Premium provide 4-hour hardware replacement for all critical components.",
 "MP-2": "Access to backup media and failed drives is restricted to Storage/Backup administrators; media stored in a locked cage within Data Hall A.",
 "MP-6": "Failed drives are retained under the NetApp Non-Returnable Disk / Cisco Keep-Your-Drive entitlements and destroyed using an NSA/CSS EPL-listed disintegrator; certificates recorded. See OHNO-POAM-2026-012.",
 "MP-7": "Removable media is blocked on servers and PAWs by GPO/Falcon device control.",
 "PE-2": "FEA Office of Facilities maintains authorized access lists for Data Hall A (PIV-based PACS); OHNO reviews the list monthly.",
 "PE-3": "Physical access to the data center is controlled by PIV + PIN at the building entrance and Data Hall A, mantrap, and locked racks with keyed/combination locks for OHNO racks.",
 "PE-6": "Facilities monitors PACS alarms and CCTV 24×7; OHNO reviews Data Hall A access logs monthly.",
 "PE-8": "Visitor records are maintained in the PACS visitor module and reviewed monthly (see OHNO-POAM-2026-016, closed).",
 "PE-14": "Facilities maintains temperature (18–27 °C) and humidity per ASHRAE; OHNO NOC monitors BMS telemetry via read-only SNMPv3.",
 "PE-15": "Leak detection under raised floor is monitored via BMS (see OHNO-POAM-2026-011).",
 "PL-2": "This SSP follows NIST SP 800-18 and FEA policy and is reviewed annually.",
 "PL-8": "OHNO architecture applies zero-trust principles: PIV identity, ISE device posture, VRF/SGT micro-segmentation, tiered administration and PAWs, encryption in transit and at rest.",
 "RA-2": "OHNO is categorized Moderate (C-M, I-M, A-M); approved by the AO 2026-04-28.",
 "RA-3": "A system risk assessment per SP 800-30 was completed 2026-08 and is updated annually.",
 "RA-5": "ESC Tenable Security Center performs weekly credentialed scans of OHNO servers and network devices via ohno-nessus01; monthly STIG audits; remediation per FEA SLAs (Critical 15 d, High 30 d, Moderate 90 d, Low 180 d; KEV per BOD 22-01).",
 "SA-9": "External services (Microsoft 365 GCC High, ServiceNow, MTIPS) are FedRAMP-authorized or covered by agency agreements and documented in SSP §5 (see OHNO-POAM-2026-018).",
 "SA-22": "Unsupported components are identified by lifecycle reviews and Catalyst Center/Intersight EoX reports; see OHNO-POAM-2026-002 and -003.",
 "SC-7": "The OHNO boundary is protected by TIC 3.0/MTIPS, C8500 edge routers with infrastructure ACLs, and Cisco Secure Firewall 3130 (PDC-1)/3110 (APS-2) HA pairs with Snort 3 IPS, URL filtering and Malware Defense. No OHNO services are published to the Internet.",
 "SC-7(5)": "Firewall policies and infrastructure ACLs deny by default and permit by exception per the PPS table.",
 "SC-7(7)": "Secure Client is configured for full tunnel with split tunneling disabled (local LAN access disabled).",
 "SC-7(8)": "Outbound web traffic from servers is proxied through the FEA enterprise web proxy at the TIC; direct Internet access is denied.",
 "SC-8": "Data in transit uses TLS 1.2+/SMB 3.1.1 encryption, SSHv2, SNMPv3 authPriv, IPsec on the WAN and MACsec on PDC spine–leaf links. See OHNO-POAM-2026-007 and -013.",
 "SC-8(1)": "Cryptographic protection uses FIPS-validated modules: Windows CNG, IOS XE/NX-OS/FTD FIPS mode, ONTAP FIPS mode, VMware FIPS mode.",
 "SC-12": "Keys are managed by AD CS (TPM-backed), ONTAP onboard key manager (NVE/NSE), VMware native key provider for vTPM/VM encryption, and FTD/ISE certificate stores; procedures in the OHNO PKI CPS.",
 "SC-13": "FIPS-validated cryptography is used for all federal data protection; FIPS mode is enabled on all supporting components (see POA&M -003 and -009 for exceptions).",
 "SC-28": "Data at rest is encrypted by NetApp NSE self-encrypting drives plus NVE (AES-256), BitLocker on PAWs and physical DC, and Veeam backup encryption.",
 "SC-28(1)": "Encryption at rest uses FIPS 140 validated NSE drives and ONTAP CryptoMod.",
 "SI-2": "Windows patches are deployed monthly by MECM (Patch Tuesday + 7 days for servers); ESXi via vLCM images; network devices via Catalyst Center SWIM / NDFC; firmware via Intersight. KEV items follow BOD 22-01 timelines. See OHNO-POAM-2026-001.",
 "SI-3": "CrowdStrike Falcon (ESC common control) protects all Windows/Linux servers and PAWs; FTD Malware Defense inspects files at the boundary; Defender for Office 365 protects M365 mail.",
 "SI-4": "OHNO is monitored by ESC (Splunk ES, CrowdStrike, Tenable) and by OHNO NOC tools (SolarWinds, Catalyst Center Assurance, FTD IPS events, ISE).",
 "SI-5": "The NOC and ISSO subscribe to CISA advisories, Cisco PSIRT, Microsoft MSRC, VMware/Broadcom VMSA, NetApp and Veeam security bulletins; actions are tracked in ServiceNow.",
 "SI-7": "Integrity is verified by Secure Boot/TPM measured boot on UCS and ESXi, Cisco Trust Anchor/image signing, Catalyst Center image verification, and Falcon FIM.",
 "SI-10": "Input validation is the responsibility of tenant applications (outside boundary); OHNO management consoles are COTS with vendor validation.",
 "SR-3": "OHNO procures Cisco and NetApp equipment only from authorized channels (Cisco Gold partner; NetApp authorized reseller) with serial-number verification; software from vendor portals with hash validation.",
 "SC-10": "Network sessions terminate after 15 minutes idle (SSH/exec-timeout 10 min, RDP 15 min, VPN idle 30 min).",
}

FAMILY_DEFAULT = {
 "AC": "OHNO enforces {t} through AD DS tiered administration, PIV authentication, Cisco ISE network access control and Delinea Secret Server, as documented in the OHNO Access Control SOP.",
 "AT": "{t} is provided by the FEA enterprise security awareness program (LMS course SAT-100, annual) with OHNO-specific supplements delivered by the ISSO.",
 "AU": "OHNO implements {t} using Windows advanced audit policy, network device syslog/TACACS+ accounting and OHNO syslog collectors that forward to ESC Splunk.",
 "CA": "OHNO addresses {t} per the FEA Security Assessment & Authorization Handbook and the OHNO Continuous Monitoring Plan.",
 "CM": "OHNO implements {t} through the OHNO CCB, STIG-hardened templates, Catalyst Center and Intersight compliance, and MECM configuration baselines.",
 "CP": "OHNO implements {t} per the OHNO ISCP v1.2 with warm standby at APS-2, Veeam immutable backups and NetApp SnapMirror.",
 "IA": "OHNO implements {t} using AD DS and Entra ID with PIV certificate-based authentication, ISE EAP-TLS and Secret Server-managed non-person credentials.",
 "IR": "OHNO implements {t} per the OHNO IRP Annex in coordination with the FEA SOC (ESC).",
 "MA": "OHNO implements {t} through the OHNO maintenance SOP, Cisco Smart Net Total Care and NetApp SupportEdge contracts, with escorted vendor access.",
 "MP": "OHNO implements {t} per the OHNO Media Protection SOP; failed drives are retained and destroyed on site.",
 "PE": "{t} is provided by the FEA Office of Facilities for PDC-1 and APS-2 (Tier III-equivalent facilities); OHNO verifies implementation annually and monitors via the BMS interconnection.",
 "PL": "OHNO addresses {t} as part of the FEA security planning program and this SSP.",
 "PS": "{t} is a common control provided by FEA Human Capital and Personnel Security; OHNO verifies status before granting access.",
 "RA": "OHNO implements {t} per the FEA RMF handbook and the OHNO Risk Assessment Report (2026-08).",
 "SA": "OHNO implements {t} through FEA acquisition policy and the OHNO lifecycle management process.",
 "SC": "OHNO implements {t} using Cisco Secure Firewall, Nexus VRF segmentation, ISE TrustSec and FIPS-validated cryptography.",
 "SI": "OHNO implements {t} using MECM, Catalyst Center SWIM, Intersight, vLCM and ESC-provided CrowdStrike and Tenable.",
 "SR": "OHNO implements {t} via the FEA C-SCRM Plan and authorized-channel procurement.",
}

def narrative(cid, title):
    if cid in NARR: return NARR[cid]
    fam = cid[:2]
    if cid.endswith("-1") and "(" not in cid:
        return (f"FEA OCIO publishes the enterprise {FAMILIES[fam]} Policy (FEA Directive 4300-{fam}, rev. 2025). OHNO-specific procedures are documented in the OHNO {fam} SOP, "
                f"reviewed annually by the ISSO and after significant changes, and approved by the System Owner.")
    return FAMILY_DEFAULT[fam].format(t=title)

def control_rows():
    pm = poam_map(); rows = []
    for cid, title in CONTROLS:
        refs = ", ".join(pm.get(cid, []))
        rows.append(dict(cid=cid, title=title, fam=cid[:2], famname=FAMILIES[cid[:2]], enh="Enhancement" if "(" in cid else "Base",
                         orig=origination(cid), status="Partially Implemented" if refs else "Implemented", poam=refs, narr=narrative(cid, title)))
    return rows

CONFIG_BASELINES = [
    ("OHNO-BL-WS22-v2", "Windows Server 2022", "DISA Windows Server 2022 STIG V2R4 + MS Security Baseline", "GPO (OU-linked) + VM template", "Nessus SCAP/Audit via ESC (monthly); MECM baselines", 27, 96.9, "CAT II: 9 open on MECM DPs (OHNO-POAM-2026-010)", "2026-11"),
    ("OHNO-BL-DC-v2", "AD DS domain controllers", "DISA Active Directory Domain/Forest STIG + WS2022 DC STIG", "Tier 0 GPO, authentication policy silos", "Nessus audit; PingCastle-style AD assessment quarterly", 4, 98.4, "0 open", "2026-11"),
    ("OHNO-BL-T0-v1", "Tier 0 servers (Entra Connect, CA)", "WS2022 STIG + Microsoft Tier 0 hardening guidance", "GPO + WDAC", "Nessus audit", 4, 98.0, "0 open", "2026-11"),
    ("OHNO-BL-RHEL9-v2", "RHEL 9.6", "DISA RHEL 9 STIG V2R5", "Kickstart + Ansible STIG role", "Nessus SCAP/Audit (monthly)", 7, 97.6, "0 open", "2026-11"),
    ("OHNO-BL-ESXI8-v1", "VMware ESXi 8.0 U3", "DISA VMware vSphere 8.0 ESXi STIG", "vLCM image + host profile + PowerCLI remediation", "Nessus VMware audit; vSphere compliance", 22, 98.8, "0 open", "2026-11"),
    ("OHNO-BL-VCSA8-v1", "VMware vCenter 8.0 U3", "DISA VMware vSphere 8.0 vCenter / VCSA STIGs", "Scripted (PowerCLI/Ansible)", "Nessus VMware audit", 2, 97.5, "0 open", "2026-11"),
    ("OHNO-BL-UCS-v1", "Cisco UCS X/C-Series", "Cisco UCS hardening guide + NDM SRG; firmware baseline 5.3(0)", "Intersight server profiles & policies", "Intersight compliance / advisories", 28, 82.1, "6 nodes below firmware baseline (OHNO-POAM-2026-008)", "2026-11"),
    ("OHNO-BL-NXOS-v2", "Cisco NX-OS 10.4", "DISA Cisco NX-OS Switch NDM/L2S/RTR STIGs", "Golden config templates", "Nessus Cisco audit; SolarWinds NCM compliance", 8, 99.1, "0 open", "2026-11"),
    ("OHNO-BL-IOSXE-v3", "Cisco IOS XE 17.12 (routers, C9500, C9300, C9800)", "DISA Cisco IOS XE Router NDM/RTR & Switch NDM/L2S STIGs", "Catalyst Center templates", "Catalyst Center compliance; Nessus audit", 37, 98.6, "Legacy 3850 excluded – POA&M-003", "2026-11"),
    ("OHNO-BL-FTD-v1", "Cisco Secure Firewall 7.4", "Cisco Secure Firewall hardening guide + Firewall SRG", "FMC platform settings & policies", "FMC health/compliance; Nessus", 5, 97.0, "0 open", "2026-11"),
    ("OHNO-BL-ISE-v1", "Cisco ISE 3.3", "DISA Cisco ISE NAC & NDM STIGs", "ISE deployment settings", "Manual + Nessus", 4, 92.5, "PSN FIPS mode (OHNO-POAM-2026-009)", "2026-11"),
    ("OHNO-BL-ONTAP-v1", "NetApp ONTAP 9.16", "DISA NetApp ONTAP DSC 9.x STIG", "Ansible ONTAP collection", "Nessus audit; Active IQ Unified Manager", 4, 98.2, "0 open", "2026-11"),
    ("OHNO-BL-M365-v1", "Microsoft 365 GCC High tenant", "CISA SCuBA M365 secure configuration baselines (BOD 25-01)", "Entra/Exchange/SharePoint/Teams policies", "CISA ScubaGear (monthly)", 1, 91.0, "7 gaps (OHNO-POAM-2026-018)", "2026-10"),
    ("OHNO-BL-SQL-v1", "SQL Server 2022", "DISA MS SQL Server 2016 Instance/Database STIGs (applied to 2022)", "DSC + T-SQL scripts", "Nessus database audit", 2, 96.0, "0 open", "2026-11"),
]

DEVIATIONS = [
    ("DR-OHNO-001", "OHNO-BL-WS22-v2", "WN22-SO-000230 – SMB server signing required", "ohno-prt01 (WS2019) cannot require signing until MFD firmware upgraded (OHNO-POAM-2026-007).", "Print VLAN ACL limits SMB to MFD subnet; server not used for file storage.", "Approved – ISSM 2026-10-01 (expires 2026-12-31)"),
    ("DR-OHNO-002", "OHNO-BL-ESXI8-v1", "ESXI-80-000085 – lockdown mode 'strict'", "Normal lockdown used to allow Intersight/vLCM operations; strict mode breaks vendor integration.", "DCUI restricted to exception users; host access only from INFRA-MGMT VLAN.", "Approved – ISSM 2026-08-14"),
    ("DR-OHNO-003", "OHNO-BL-IOSXE-v3", "CISC-ND-001200 – FIPS-validated crypto on all devices", "Catalyst 3850 on IOS XE 16.12 not validated (end of support).", "Management plane OOB-only; replacement funded (POA&M-003).", "Approved – AO 2026-10-28"),
    ("DR-OHNO-004", "OHNO-BL-IOSXE-v3", "SNMPv3 only", "Facilities UPS NMCs support SNMPv2c only (POA&M-013).", "Read-only community; ACL to single poller on OOB VLAN.", "Pending AO"),
    ("DR-OHNO-005", "OHNO-BL-M365-v1", "SCuBA Exchange Online baseline – SMTP AUTH disabled tenant-wide", "Two legacy scanners require SMTP AUTH via relay; per-mailbox exception.", "Exception limited to 2 service mailboxes with Conditional Access location restriction.", "Approved – ISSM 2026-10-20"),
]
