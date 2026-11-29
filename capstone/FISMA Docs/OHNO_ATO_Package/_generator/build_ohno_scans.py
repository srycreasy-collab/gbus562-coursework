"""Generate 6 weekly synthetic Tenable Security Center vulnerability-detail CSV exports for OHNO.
Plugin IDs, names, severities, CVSS scores and CVEs were checked against tenable.com plugin pages on 2026-11-21.
Hosts, IPs, plugin output and scan metadata are SYNTHETIC."""
import csv, datetime as dt, os, sys
import ohno_data as D

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
WEEKS = [dt.date(2026, 10, 10) + dt.timedelta(weeks=i) for i in range(6)]   # 6 weeks back from 2026-11-21
CRED = {1: True, 2: True, 3: True, 4: True, 5: False, 6: True}
SCANNER = "ohno-nessus01 (10.110.60.50)"

# ------------------------------------------------------------------ scan targets
T = {}   # host -> dict(ip, os, kind, site)
for v in D.vms():
    if v["status"].startswith("Powered off") or "SVM" in v["os"]: continue
    kind = "win" if "Windows" in v["os"] else ("rhel" if "Red Hat" in v["os"] else "appliance")
    T[v["host"]] = dict(ip=v["ip"], os=v["os"], kind=kind, site="APS-2" if v["ip"].startswith("10.130") else "PDC-1")
for p in D.physical():
    if p["qty"] > 1 and "acc-idf" not in p["host"]: continue          # skip pooled APs / PAWs
    if p["typ"] == "Blade chassis": continue
    os_ = p["fw"]
    if p["typ"] == "Compute node": kind = "esxi"
    elif "Windows" in os_: kind = "win"
    elif "RHEL" in os_: kind = "rhel"
    elif p["mfr"] == "Cisco": kind = "cisco"
    else: kind = "appliance"
    T[p["host"]] = dict(ip=p["ip"], os=os_, kind=kind, site=p["site"], model=p["model"])
# FEA Facilities UPS network cards on OOB VLAN (in scan scope, owned by Facilities)
for i in (1, 2):
    T[f"fac-ups-a{i}-nmc"] = dict(ip=f"10.110.0.9{i}", os="UPS Network Management Card firmware (Facilities-owned)", kind="nmc", site="PDC-1")

def ports(h):
    t = T[h]; k = t["kind"]
    if k == "win":
        p = [("tcp", 445, "cifs"), ("tcp", 3389, "msrdp"), ("tcp", 5985, "www")]
        if h.startswith("ohno-dc"): p += [("tcp", 53, "dns"), ("tcp", 88, "kerberos"), ("tcp", 389, "ldap"), ("tcp", 636, "ldaps")]
        if h in ("ohno-exh01", "ohno-cm01", "ohno-sw01", "ohno-ss01", "ohno-ss02"): p.append(("tcp", 443, "www"))
        if h == "ohno-sup01": p.append(("tcp", 8531, "www"))
        if h.startswith("ohno-sql"): p.append(("tcp", 1433, "mssql"))
        if h.startswith("ohno-vbr0"): p.append(("tcp", 9392, "unknown"))
        return p
    if k == "rhel":
        p = [("tcp", 22, "ssh")]
        if "syslog" in h: p += [("tcp", 6514, "syslog-tls"), ("tcp", 8089, "www")]
        if "nessus" in h: p.append(("tcp", 8834, "www"))
        if "vbrrepo" in h: p.append(("tcp", 6162, "unknown"))
        return p
    if k == "esxi": return [("tcp", 443, "www"), ("tcp", 902, "vmware_auth")]
    if k == "nmc": return [("udp", 161, "snmp"), ("tcp", 80, "www")]
    if k == "appliance":
        if h.startswith("ohno-vc"): return [("tcp", 443, "www"), ("tcp", 5480, "www")]
        if "ssm" in h: return [("tcp", 8443, "www")]
        if "intersight" in h: return [("tcp", 443, "www")]
        if "aff" in h: return [("tcp", 22, "ssh"), ("tcp", 443, "www")]
        if "ntp" in h: return [("udp", 123, "ntp"), ("tcp", 443, "www")]
        return [("tcp", 22, "ssh"), ("tcp", 443, "www")]
    # cisco
    p = [("tcp", 22, "ssh")]
    if any(x in h for x in ("fw", "fmc", "ise", "catc", "wlc", "fi")): p.append(("tcp", 443, "www"))
    if "ise" in h: p += [("tcp", 8443, "www"), ("tcp", 49, "tacacs")]
    return p

WIN22 = sorted(h for h in T if T[h]["kind"] == "win" and h != "ohno-prt01")
RHEL = sorted(h for h in T if T[h]["kind"] == "rhel")
ESXI = sorted(h for h in T if T[h]["kind"] == "esxi")
ESXI_APS = [h for h in ESXI if T[h]["site"] == "APS-2"]
VC = ["ohno-vc01", "ohno-vc02"]
ISE = ["ohno-ise01", "ohno-ise02", "ohno-ise03", "ohno-ise04"]
C3850 = ["ohno-acc-idf-b6", "ohno-acc-idf-b7"]
SYSLOG = ["ohno-syslog01", "ohno-syslog02", "ohno-syslog03"]
CON = ["ohno-con01", "ohno-con02"]
NMC = ["fac-ups-a1-nmc", "fac-ups-a2-nmc"]
DPS = ["ohno-cmdp01", "ohno-cmdp02"]

def kb(rem, should):
    return lambda h, p: f"\n  The remote host is missing one of the following rollup KBs :\n    - {rem}\n\n  - C:\\Windows\\system32\\ntoskrnl.exe has not been patched.\n    Remote version : {should[0]}\n    Should be      : {should[1]}\n"

V = {
 22313: dict(name="Microsoft Exchange Server Unsupported Version Detection", fam="Windows", sev="Critical", v3=10.0, v2=10.0, cve="", local=True, ptype="local",
   vpub="", ppub="", plpub="2006-09-08", exploit="No", syn="The Microsoft Exchange Server running on the remote host is no longer supported.",
   desc="According to its version, the installation of Microsoft Exchange Server on the remote host is no longer supported by the vendor. Lack of support implies that no new security patches will be released, and the product is likely to contain security vulnerabilities.",
   sol="Upgrade to a version of Microsoft Exchange Server that is currently supported.", see="https://learn.microsoft.com/lifecycle/products/exchange-server-2019",
   cpe="cpe:/a:microsoft:exchange_server", out=lambda h, p: "\n  Product           : Exchange Server 2019\n  Installed version : 15.2.1748.x (CU15)\n  Support ended     : 2025-10-14\n  Supported versions: Exchange Server Subscription Edition (SE)\n"),
 108802: dict(name="Microsoft Exchange Server Unsupported Version Detection (Uncredentialed)", fam="Windows", sev="Critical", v3=10.0, v2=10.0, cve="", local=False, ptype="remote",
   vpub="", ppub="", plpub="2018-04-03", exploit="No", syn="The Microsoft Exchange Server running on the remote host is no longer supported.",
   desc="According to its self-reported version obtained from the HTTP service, the installation of Microsoft Exchange Server on the remote host is no longer supported by the vendor.",
   sol="Upgrade to a version of Microsoft Exchange Server that is currently supported.", see="https://learn.microsoft.com/lifecycle/products/exchange-server-2019",
   cpe="cpe:/a:microsoft:exchange_server", out=lambda h, p: "\n  URL               : https://ohno-exh01.fea.example.gov/owa/\n  Installed version : Exchange Server 2019 CU15\n  Support ended     : 2025-10-14\n"),
 320378: dict(name="Splunk Enterprise 9.3.0 < 9.3.13, 9.4.0 < 9.4.12, 10.0.0 < 10.0.7, 10.2.0 < 10.2.4 (SVD-2026-0601)", fam="CGI abuses", sev="High",
   v3=8.8, v2=9.0, cve="CVE-2026-20251", local=False, ptype="remote", vpub="2026-06-10", ppub="2026-06-10", plpub="2026-06-10", exploit="No",
   syn="An application running on a remote web server host is affected by a vulnerability.",
   desc="The version of Splunk Enterprise (heavy forwarder) installed on the remote host is prior to a fixed release and is affected by a deserialization vulnerability in the Splunk Secure Gateway app. Nessus relied only on the application's self-reported version number.",
   sol="Upgrade Splunk Enterprise to 10.0.7, 10.2.4, 10.4.0 or later.", see="https://advisory.splunk.com/advisories/SVD-2026-0601", cpe="cpe:/a:splunk:splunk",
   out=lambda h, p: f"\n  URL               : https://{h}.fea.example.gov:8089/\n  Installed version : 10.0.2\n  Fixed version     : 10.0.7\n  Note              : Heavy forwarder upgrade is coordinated with ESC (common control provider).\n"),
 232985: dict(name="Veeam Backup and Replication 12.x < 12.3.1.1139 Authenticated RCE (March 2025) (KB4724)", fam="Windows", sev="Critical", v3=9.9, v2=9.0,
   cve="CVE-2025-23120", local=True, ptype="local", vpub="2025-03-19", ppub="2025-03-19", plpub="2025-03-20", exploit="No",
   syn="The version of Veeam Backup and Replication installed on the remote Windows host is affected by an authenticated remote code execution vulnerability.",
   desc="The version of Veeam Backup and Replication installed on the remote host is prior to 12.3.1.1139. It is affected by a deserialization flaw that may allow an authenticated domain user to execute code on the backup server (domain-joined servers only). Nessus relied only on the application's self-reported version number.",
   sol="Upgrade to Veeam Backup and Replication version 12.3.1.1139 or later.", see="https://www.veeam.com/kb4724", cpe="cpe:/a:veeam:backup_and_replication",
   out=lambda h, p: "\n  Path              : C:\\Program Files\\Veeam\\Backup and Replication\\Backup\\\n  Installed version : 12.3.0.310\n  Fixed version     : 12.3.1.1139\n  Domain joined     : No (workgroup) – exploitability reduced\n"),
 343869: dict(name="KB5122876: Windows 10 version 1809 / Windows Server 2019 Security Update (September 2026)", fam="Windows : Microsoft Bulletins", sev="Critical", v3=9.8, v2=10.0,
   cve="CVE-2026-50349, CVE-2026-56172, CVE-2026-56177, CVE-2026-62694, CVE-2026-62706, CVE-2026-62759, CVE-2026-62762, CVE-2026-62801, CVE-2026-62810, CVE-2026-62813, CVE-2026-68827, CVE-2026-68828",
   local=True, ptype="local", vpub="2026-09-08", ppub="2026-09-08", plpub="2026-09-08", exploit="Yes", syn="The remote Windows host is affected by multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5122876 (September 2026) and is affected by multiple vulnerabilities.", sol="Apply Security Update 5122876.",
   see="https://support.microsoft.com/help/5122876", cpe="cpe:/o:microsoft:windows_server_2019", out=kb("5122876", ("10.0.17763.7792", "10.0.17763.7919"))),
 365475: dict(name="KB5126651: Windows 10 version 1809 / Windows Server 2019 Security Update (October 2026)", fam="Windows : Microsoft Bulletins", sev="Critical", v3=9.8, v2=10.0,
   cve="CVE-2026-100201, CVE-2026-100202, CVE-2026-100203, CVE-2026-100215, CVE-2026-100216, CVE-2026-100217, CVE-2026-100218, CVE-2026-100220, CVE-2026-100222, CVE-2026-100225, CVE-2026-102186, CVE-2026-102187",
   local=True, ptype="local", vpub="2026-10-13", ppub="2026-10-13", plpub="2026-10-13", exploit="Yes", syn="The remote Windows host is affected by multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5126651 (October 2026) and is affected by multiple vulnerabilities.", sol="Apply Security Update 5126651.",
   see="https://support.microsoft.com/help/5126651", cpe="cpe:/o:microsoft:windows_server_2019", out=kb("5126651", ("10.0.17763.7919", "10.0.17763.8040"))),
 378491: dict(name="KB5131085: Windows 10 version 1809 / Windows Server 2019 Security Update (November 2026)", fam="Windows : Microsoft Bulletins", sev="High", v3=8.1, v2=10.0,
   cve="CVE-2026-100223, CVE-2026-102200, CVE-2026-102219, CVE-2026-103571, CVE-2026-105017, CVE-2026-105018, CVE-2026-105024, CVE-2026-105028, CVE-2026-105492, CVE-2026-105501, CVE-2026-105503, CVE-2026-105504",
   local=True, ptype="local", vpub="2026-11-10", ppub="2026-11-10", plpub="2026-11-10", exploit="Yes", syn="The remote Windows host is affected by multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5131085 (November 2026) and is affected by multiple vulnerabilities.", sol="Apply Security Update 5131085.",
   see="https://support.microsoft.com/help/5131085", cpe="cpe:/o:microsoft:windows_server_2019", out=kb("5131085", ("10.0.17763.8040", "10.0.17763.8155"))),
 343870: dict(name="KB5122882: Windows Server 2022 / Azure Stack HCI 22H2 Security Update (September 2026)", fam="Windows : Microsoft Bulletins", sev="Critical", v3=9.8, v2=10.0,
   cve="CVE-2026-50349, CVE-2026-56172, CVE-2026-56177, CVE-2026-62694, CVE-2026-62697, CVE-2026-62706, CVE-2026-62759, CVE-2026-62762, CVE-2026-62801, CVE-2026-62810, CVE-2026-62813, CVE-2026-68824",
   local=True, ptype="local", vpub="2026-09-08", ppub="2026-09-08", plpub="2026-09-08", exploit="Yes", syn="The remote Windows host is affected by multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5122882 (September 2026) and is affected by multiple vulnerabilities.", sol="Apply Security Update 5122882.",
   see="https://support.microsoft.com/help/5122882", cpe="cpe:/o:microsoft:windows_server_2022", out=kb("5122882", ("10.0.20348.4171", "10.0.20348.4294"))),
 365470: dict(name="KB5126655: Windows Server 2022 / Azure Stack HCI 22H2 Security Update (October 2026)", fam="Windows : Microsoft Bulletins", sev="Critical", v3=9.8, v2=10.0,
   cve="CVE-2026-100201, CVE-2026-100202, CVE-2026-100203, CVE-2026-100215, CVE-2026-100216, CVE-2026-100217, CVE-2026-100218, CVE-2026-100219, CVE-2026-100220, CVE-2026-100222, CVE-2026-100225, CVE-2026-102186",
   local=True, ptype="local", vpub="2026-10-13", ppub="2026-10-13", plpub="2026-10-13", exploit="Yes", syn="The affected Windows host is missing a security update and has multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5126655 (October 2026) and is affected by multiple vulnerabilities.", sol="Apply Security Update 5126655.",
   see="https://support.microsoft.com/help/5126655", cpe="cpe:/o:microsoft:windows_server_2022", out=kb("5126655", ("10.0.20348.4294", "10.0.20348.4405"))),
 378500: dict(name="KB5131090: Windows Server 2022 / Azure Stack HCI 22H2 Security Update (November 2026)", fam="Windows : Microsoft Bulletins", sev="High", v3=8.1, v2=10.0,
   cve="CVE-2026-100223, CVE-2026-102200, CVE-2026-102219, CVE-2026-103571, CVE-2026-105017, CVE-2026-105018, CVE-2026-105024, CVE-2026-105028, CVE-2026-105492, CVE-2026-105501, CVE-2026-105503, CVE-2026-105504",
   local=True, ptype="local", vpub="2026-11-10", ppub="2026-11-10", plpub="2026-11-10", exploit="Yes", syn="The remote Windows host is affected by multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5131090 (November 2026) and is affected by multiple vulnerabilities.", sol="Apply Security Update 5131090.",
   see="https://support.microsoft.com/help/5131090", cpe="cpe:/o:microsoft:windows_server_2022", out=kb("5131090", ("10.0.20348.4405", "10.0.20348.4520"))),
 337685: dict(name="VMware ESX 8.0 / 9.0 / 9.1 Out-of-Bounds Write (VMSA-2026-0006)", fam="Misc.", sev="Critical", v3=9.3, v2=7.2, cve="CVE-2026-47876", local=True, ptype="local",
   vpub="2026-07-29", ppub="2026-07-29", plpub="2026-08-18", exploit="No", syn="The VMware ESX host is affected by an out-of-bounds write vulnerability.",
   desc="The version of VMware ESX installed on the remote host is affected by an out-of-bounds write in the VMXNET3 virtual network adapter. An attacker with local administrative privileges on a virtual machine could execute code as the VMX process on the host. Nessus relied only on the self-reported build number.",
   sol="Apply the relevant patch referenced in the VMSA-2026-0006.1 advisory (ESXi 8.0 Update 3k, build 25595708, or later).", see="https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/VMSA-2026-0006",
   cpe="cpe:/o:vmware:esxi:8.0", out=lambda h, p: "\n  ESXi version    : 8.0 Update 3e\n  Installed build : 24674464\n  Fixed build     : 25595708 (8.0 Update 3k)\n"),
 337684: dict(name="VMware vCenter Server 8.0 < 8.0 U3k / 9.0.x < 9.0.2.0100 / 9.1.x < 9.1.0.0200 Authentication Bypass (VMSA-2026-0006)", fam="Misc.", sev="Critical", v3=9.8, v2=10.0,
   cve="CVE-2026-59309", local=False, ptype="combined", vpub="2026-07-29", ppub="2026-07-29", plpub="2026-08-18", exploit="Yes",
   syn="The VMware vCenter Server installed on the remote host is affected by an authentication bypass vulnerability.",
   desc="The version of VMware vCenter Server installed on the remote host is prior to 8.0 Update 3k and is affected by an authentication bypass in the VMware Directory Service.",
   sol="Upgrade to VMware vCenter Server 8.0 Update 3k or later.", see="https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/VMSA-2026-0006",
   cpe="cpe:/a:vmware:vcenter_server", out=lambda h, p: "\n  Installed version : 8.0.3 build 24674346 (8.0 Update 3e)\n  Fixed version     : 8.0 Update 3k\n"),
 334965: dict(name="Cisco IOS XE Software Security Hardening Release: August 2026 (cisco-sa-hardening-iosxe-V8NMuMZJ)", fam="CISCO", sev="Critical", v3=9.8, v2=10.0,
   cve="CVE-2026-20267, CVE-2026-20268, CVE-2026-20269, CVE-2026-20270, CVE-2026-20271, CVE-2026-20272, CVE-2026-20273", local=True, ptype="local",
   vpub="2026-08-05", ppub="2026-08-05", plpub="2026-08-12", exploit="No", syn="The remote device is missing a vendor-supplied security patch.",
   desc="According to its self-reported version, the Cisco IOS XE Software on the remote device is affected by multiple vulnerabilities addressed in Cisco's August 2026 security hardening release. The installed release is past Last Date of Support and no fixed release is available for this platform.",
   sol="Upgrade to a fixed release; for end-of-support platforms (Catalyst 3850), replace the hardware.", see="https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-hardening-iosxe-V8NMuMZJ",
   cpe="cpe:/o:cisco:ios_xe", out=lambda h, p: "\n  Cisco IOS XE Software : 16.12.12\n  Model                 : WS-C3850-48P\n  Fixed release         : None available (platform end of support)\n"),
 347945: dict(name="Cisco Identity Services Engine (cisco-sa-ISE-ABP-VNSW7Tn5)", fam="CISCO", sev="Critical", v3=10.0, v2=10.0, cve="CVE-2026-76460", local=True, ptype="local",
   vpub="2026-09-16", ppub="2026-09-16", plpub="2026-09-18", exploit="Yes", syn="The remote device is missing a vendor-supplied security patch.",
   desc="According to its self-reported version, Cisco Identity Services Engine is affected by an API authentication bypass that could allow an unauthenticated remote attacker to perform administrative actions. This vulnerability is listed in the CISA KEV catalog.",
   sol="Upgrade to the relevant fixed version referenced in Cisco bug ID CSCww39530.", see="https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-ISE-ABP-VNSW7Tn5",
   cpe="cpe:/a:cisco:identity_services_engine", out=lambda h, p: "\n  Installed version : 3.3.0.430 Patch 4\n  Cisco bug ID      : CSCww39530\n  Fix               : Apply hot patch / fixed patch per advisory\n"),
 57608: dict(name="SMB Signing not required", fam="Misc.", sev="Medium", v3=5.3, v2=5.0, cve="", local=False, ptype="remote", vpub="2012-01-17", ppub="", plpub="2012-01-19", exploit="Yes",
   syn="Signing is not required on the remote SMB server.", desc="Signing is not required on the remote SMB server. An unauthenticated, remote attacker can exploit this to conduct man-in-the-middle attacks against the SMB server.",
   sol="Enforce message signing in the host's configuration.", see="https://learn.microsoft.com/windows/security/threat-protection/security-policy-settings/microsoft-network-server-digitally-sign-communications-always",
   cpe="", out=lambda h, p: "\n  SMB signing is enabled but not required on the remote SMB server.\n"),
 41028: dict(name="SNMP Agent Default Community Name (public)", fam="SNMP", sev="Medium", v3=5.9, v2=7.5, cve="CVE-1999-0517", local=False, ptype="remote", vpub="1998-11-17", ppub="", plpub="2002-11-25", exploit="No",
   syn="The community name of the remote SNMP server can be guessed.", desc="It is possible to obtain the default community name of the remote SNMP server. An attacker may use this information to gain more knowledge about the remote host.",
   sol="Disable the SNMP service if not used, filter incoming UDP packets to this port, or change the default community string.", see="", cpe="",
   out=lambda h, p: "\n  The remote SNMP server replies to the following default community string :\n    public\n"),
 18405: dict(name="Remote Desktop Protocol Server Man-in-the-Middle Weakness", fam="Windows", sev="Medium", v3=6.5, v2=5.1, cve="CVE-2005-1794", local=False, ptype="remote", vpub="2005-05-28", ppub="", plpub="2005-06-01", exploit="No",
   syn="It may be possible to get access to the remote host.", desc="The remote version of the Remote Desktop Protocol Server is vulnerable to a man-in-the-middle attack because RDP Security (not TLS) is permitted.",
   sol="Force the use of SSL/TLS as the transport layer for this service and enable Network Level Authentication.", see="", cpe="",
   out=lambda h, p: "\n  The server accepts RDP Security Layer connections.\n"),
 58453: dict(name="Terminal Services Doesn't Use Network Level Authentication (NLA) Only", fam="Misc.", sev="Medium", v3=4.0, v2=4.3, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2012-03-23", exploit="No",
   syn="The remote Terminal Services doesn't use Network Level Authentication only.", desc="The remote Terminal Services is not configured to use Network Level Authentication (NLA) only.",
   sol="Enable Network Level Authentication (NLA) on the remote RDP server.", see="", cpe="", out=lambda h, p: "\n  Nessus was able to negotiate non-NLA (standard) security.\n"),
 166555: dict(name="WinVerifyTrust Signature Validation CVE-2013-3900 Mitigation (EnableCertPaddingCheck)", fam="Windows : Microsoft Bulletins", sev="High", v3=8.8, v2=7.6,
   cve="CVE-2013-3900", local=True, ptype="local", vpub="2013-12-10", ppub="2013-12-10", plpub="2022-10-26", exploit="Yes",
   syn="The Windows host may be missing a mitigation for a remote code execution vulnerability.",
   desc="The opt-in EnableCertPaddingCheck mitigation for CVE-2013-3900 (WinVerifyTrust Authenticode signature validation) is not enabled on the remote host.",
   sol="Set EnableCertPaddingCheck (REG_DWORD = 1) under HKLM\\Software\\Microsoft\\Cryptography\\Wintrust\\Config and the Wow6432Node equivalent.",
   see="https://msrc.microsoft.com/update-guide/vulnerability/CVE-2013-3900", cpe="cpe:/o:microsoft:windows",
   out=lambda h, p: "\n  Nessus detected the following registry value is not set :\n    HKLM\\Software\\Microsoft\\Cryptography\\Wintrust\\Config\\EnableCertPaddingCheck\n"),
 63155: dict(name="Microsoft Windows Unquoted Service Path Enumeration", fam="Windows", sev="High", v3=7.8, v2=9.3, cve="CVE-2013-1609, CVE-2014-0759, CVE-2014-5455", local=True, ptype="local",
   vpub="2012-12-05", ppub="2012-12-05", plpub="2012-12-05", exploit="Yes", syn="The remote Windows host has at least one service installed that uses an unquoted service path.",
   desc="The remote Windows host has at least one service whose executable path contains a space and is not enclosed in quotes; a local attacker could gain elevated privileges.",
   sol="Ensure that any services that contain a space in the path enclose the path in quotes.", see="https://www.tenable.com/plugins/nessus/63155", cpe="cpe:/o:microsoft:windows",
   out=lambda h, p: "\n  Nessus found the following service with an untrusted path :\n    NOCCollectorSvc : C:\\Program Files\\NOC Tools\\Collector\\noccollector.exe /service\n"),
 51192: dict(name="SSL Certificate Cannot Be Trusted", fam="General", sev="Medium", v3=6.5, v2=6.4, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2010-12-15", exploit="No",
   syn="The SSL certificate for this service cannot be trusted.", desc="The server's X.509 certificate chain does not end in a recognized certificate authority (factory self-signed certificate).",
   sol="Purchase or generate a proper SSL certificate for this service.", see="https://www.itu.int/rec/T-REC-X.509/en", cpe="",
   out=lambda h, p: f"\n  The following certificate was at the top of the certificate chain sent by the remote host, but it is signed by an unknown certificate authority :\n  |-Subject : O=Opengear/CN={h}\n  |-Issuer  : O=Opengear/CN={h}\n"),
 57582: dict(name="SSL Self-Signed Certificate", fam="General", sev="Medium", v3=6.5, v2=6.4, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2012-01-17", exploit="No",
   syn="The SSL certificate chain for this service ends in an unrecognized self-signed certificate.", desc="The X.509 certificate chain for this service is not signed by a recognized certificate authority.",
   sol="Purchase or generate a proper SSL certificate for this service.", see="", cpe="", out=lambda h, p: "\n  The certificate presented by the remote host is self-signed (factory default).\n"),
 201194: dict(name="OpenSSH < 9.8 RCE", fam="Misc.", sev="High", v3=8.1, v2=9.3, cve="CVE-2024-39894, CVE-2024-6387", local=False, ptype="remote", vpub="2024-07-01", ppub="2024-07-01", plpub="2024-07-02", exploit="Yes",
   syn="The SSH server running on the remote host is affected by a vulnerability.",
   desc="The version of OpenSSH installed on the remote host is prior to 9.8 according to its banner and may be affected by a signal handler race condition (regreSSHion). Nessus relied only on the self-reported version; Red Hat backports fixes without changing the banner, so this is a likely false positive confirmed by credentialed scans.",
   sol="Upgrade to OpenSSH version 9.8 or later (or confirm the vendor backport).", see="https://www.openssh.com/txt/release-9.8", cpe="cpe:/a:openbsd:openssh",
   out=lambda h, p: "\n  Version source    : SSH-2.0-OpenSSH_8.7\n  Installed version : 8.7\n  Fixed version     : 9.8p1 / 9.8\n"),
}
PORT_FOR = {320378: 8089, 108802: 443, 337684: 443, 57608: 445, 41028: 161, 18405: 3389, 58453: 3389, 51192: 443, 57582: 443, 201194: 22, 22313: 445}
PROTO_FOR = {41028: "udp"}

def every(h): return {w: list(h) for w in range(1, 7)}
LIFE = {
 # open all 6 weeks
 320378: every(SYSLOG),                                                    # High – remote, every week incl. uncredentialed
 22313:  {w: ["ohno-exh01"] for w in (1, 2, 3, 4, 6)},                     # Critical – local check (POA&M-002)
 108802: {5: ["ohno-exh01"]},                                              #   … same weakness seen remotely in uncredentialed week 5
 334965: {w: C3850 for w in (1, 2, 3, 4, 6)},                              # Critical – EoS Catalyst 3850 (POA&M-003)
 57608:  every(["ohno-prt01"]),                                            # Medium (POA&M-007)
 41028:  every(NMC),                                                       # Medium (POA&M-013)
 # remediated, then reappear
 232985: {1: ["ohno-vbr02"], 4: ["ohno-vbr02"], 6: ["ohno-vbr02"]},        # Critical – fixed wk2, back wk4 after snapshot restore (POA&M-001)
 337685: {1: ESXI, 2: ESXI, 3: ESXI_APS, 6: ["ohno-esx11"]},              # Critical – vLCM to U3k; esx11 reimaged from old image wk6
 51192:  {1: CON, 4: ["ohno-con02"], 6: ["ohno-con02"]},                   # Medium – PKI certs wk2; con02 factory reset wk4
 57582:  {1: CON, 4: ["ohno-con02"], 6: ["ohno-con02"]},
 63155:  {1: ["ohno-sw01"], 2: ["ohno-sw01"], 6: ["ohno-sw01"]},           # High – fixed wk3, back wk6 after SolarWinds upgrade
 # patch cycles
 343870: {1: DPS + ["ohno-mid02"]},
 365470: {2: WIN22, 3: DPS + ["ohno-exh01"], 4: ["ohno-cmdp02"]},
 378500: {6: WIN22},
 343869: {1: ["ohno-prt01"]},
 365475: {2: ["ohno-prt01"]},
 378491: {6: ["ohno-prt01"]},
 337684: {1: VC, 2: VC},                                                   # Critical – vCenter to 8.0 U3k wk3
 347945: {1: ISE},                                                         # Critical KEV – hot patch before wk2
 166555: {3: DPS, 4: DPS, 6: DPS},                                         # High – DPs outside STIG OU (POA&M-010)
 18405:  {1: ["ohno-prt01"], 2: ["ohno-prt01"], 3: ["ohno-prt01"]},        # Medium – NLA enforced wk4
 58453:  {1: ["ohno-prt01"], 2: ["ohno-prt01"], 3: ["ohno-prt01"]},
 201194: {5: RHEL},                                                        # uncredentialed banner-based (likely false positive)
}

HEAD = ["Scan Name", "Scan Date", "Scan Type", "Plugin", "Plugin Name", "Family", "Severity", "IP Address", "DNS Name", "NetBIOS Name", "Protocol", "Port",
        "Exploit?", "Repository", "Plugin Text", "Synopsis", "Description", "Solution", "See Also", "Risk Factor", "CVSS V3 Base Score", "CVSS V2 Base Score",
        "CPE", "CVE", "First Discovered", "Last Observed", "Vuln Publication Date", "Patch Publication Date", "Plugin Publication Date", "Check Type", "Scanner"]
INFO = {19506: "Nessus Scan Information", 141118: "Target Credential Status by Authentication Protocol - Valid Credentials Provided",
        110723: "Target Credential Status by Authentication Protocol - No Credentials Provided", 117887: "OS Security Patch Assessment Available",
        11219: "Nessus SYN scanner", 22964: "Service Detection", 11936: "OS Identification", 10267: "SSH Server Type and Version Information",
        56984: "SSL / TLS Versions Supported"}
AUTH = {"win": ("SMB", 445, "svc-ohno-scan (Secret Server-managed)"), "rhel": ("SSH", 22, "svc-nessus (key, Secret Server-managed)"),
        "cisco": ("SSH", 22, "svc-nessus-net (TACACS+ via ISE)"), "esxi": ("VMware vCenter API", 443, "svc-nessus-vc@vsphere.local (read-only)"),
        "appliance": ("SSH/HTTPS API", 22, "svc-nessus (read-only role)")}

def build():
    first, prev, total = {}, set(), []
    for w, date in enumerate(WEEKS, 1):
        cred = CRED[w]
        sname = f"OHNO-Weekly-{'Credentialed' if cred else 'Uncredentialed'}-W{w:02d}"
        stype = "Credentialed (SMB/SSH/vCenter API via Secret Server)" if cred else "Uncredentialed (network-only)"
        ts = f"{date:%Y-%m-%d} 01:00 EDT" if date < dt.date(2026, 11, 1) else f"{date:%Y-%m-%d} 01:00 EST"
        rows, present = [], set()
        for h in sorted(T):
            t = T[h]; nb = h.upper()[:15] if t["kind"] == "win" else ""
            dns = f"{h}.fea.example.gov"
            repo = "OHNO-APS2" if t["site"] == "APS-2" else ("OHNO-Campus" if t["site"] == "HQ" else ("OHNO-Facilities-OOB" if t["kind"] == "nmc" else "OHNO-PDC1"))
            def add(pid, name, fam, sev, port, proto, text, v=None):
                v = v or {}
                key = (pid, h, port)
                if v:
                    present.add(key)
                    if key not in prev: first[key] = date
                fd = first.get(key, date) if v else date
                rows.append([sname, ts, stype, pid, name, fam, sev, t["ip"], dns, nb, proto, port, v.get("exploit", "No"), repo,
                             f"<plugin_output>{text}</plugin_output>", v.get("syn", ""), v.get("desc", ""), v.get("sol", "n/a"), v.get("see", ""),
                             sev if sev != "Info" else "None", v.get("v3", ""), v.get("v2", ""), v.get("cpe", ""), v.get("cve", ""),
                             f"{fd:%Y-%m-%d}", f"{date:%Y-%m-%d}", v.get("vpub", ""), v.get("ppub", ""), v.get("plpub", ""), v.get("ptype", "summary"), SCANNER])
            add(19506, INFO[19506], "Settings", "Info", 0, "tcp",
                f"\nInformation about this scan :\n\nNessus version : 10.9.3\nScan name : {sname}\nScanner IP : 10.110.60.50\nPort scanner(s) : nessus_syn_scanner\n"
                f"Credentialed checks : {'yes' if cred and t['kind'] != 'nmc' else 'no'}\nSafe checks : yes\nScan Start Date : {date:%Y/%m/%d} 1:00\n")
            if cred and t["kind"] in AUTH:
                proto_a, port_a, acct = AUTH[t["kind"]]
                add(141118, INFO[141118], "Settings", "Info", port_a, "tcp", f"\nCredentials were provided for the following protocol and were valid :\n  - {proto_a} : {acct}\n")
                if t["kind"] in ("win", "rhel", "cisco", "esxi"):
                    add(117887, INFO[117887], "Settings", "Info", 0, "tcp", f"\nOS Security Patch Assessment is available for this host.\n  Protocol : {proto_a}\n")
            else:
                add(110723, INFO[110723], "Settings", "Info", 0, "tcp", "\nNessus was unable to execute credentialed checks because no credentials were provided for this host.\n")
            for proto, port, svc in ports(h):
                add(11219, INFO[11219], "Port scanners", "Info", port, proto, f"\nPort {port}/{proto} was found to be open\n")
                add(22964, INFO[22964], "Service detection", "Info", port, proto, f"\nA {svc} server is running on this port.\n")
                if port in (443, 8443, 8089, 8834, 5480, 8531, 6514):
                    add(56984, INFO[56984], "General", "Info", port, proto, "\nThis port supports TLSv1.2 and TLSv1.3.\n")
                if port == 22:
                    banner = "SSH-2.0-OpenSSH_8.7" if t["kind"] == "rhel" else ("SSH-2.0-Cisco-1.25" if t["kind"] == "cisco" else "SSH-2.0-OpenSSH")
                    add(10267, INFO[10267], "Service detection", "Info", 22, "tcp", f"\nSSH version : {banner}\n")
            osname = t["os"].split(";")[-1].strip().split(" (")[0]
            add(11936, INFO[11936], "General", "Info", 0, "tcp", f"\nRemote operating system : {osname}\nConfidence level : {'100' if cred else '70'}\n")
            for pid, life in LIFE.items():
                if h in life.get(w, []):
                    v = V[pid]
                    if v["local"] and not cred: continue
                    port = PORT_FOR.get(pid, 445 if t["kind"] == "win" else 0)
                    add(pid, v["name"], v["fam"], v["sev"], port, PROTO_FOR.get(pid, "tcp"), v["out"](h, port), v)
        prev = present if cred else prev | present      # uncredentialed scans cannot observe local checks
        fn = os.path.join(OUT, f"OHNO_VulnScan_W{w}_{date:%Y-%m-%d}_{'Credentialed' if cred else 'Uncredentialed'}.csv")
        with open(fn, "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f, quoting=csv.QUOTE_ALL); wr.writerow(HEAD); wr.writerows(rows)
        print(fn, len(rows), "rows,", len(T), "hosts")

if __name__ == "__main__":
    build()
