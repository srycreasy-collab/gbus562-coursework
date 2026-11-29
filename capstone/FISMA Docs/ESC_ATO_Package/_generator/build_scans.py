"""Generate 6 weekly synthetic Tenable Security Center vulnerability-detail CSV exports for ESC.
Plugin IDs, names, severities, CVSS scores and CVEs are taken from tenable.com plugin pages (checked 2026-11-12).
Hosts, IPs, plugin output and scan metadata are SYNTHETIC."""
import csv, datetime as dt, os, sys
import esc_data as D

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
WEEKS = [dt.date(2026, 10, 1) + dt.timedelta(weeks=i) for i in range(6)]   # 6 weeks back from 2026-11-12, weekly
CRED = {1: True, 2: True, 3: True, 4: True, 5: False, 6: True}
SCANNER = {"a": "escp-nessus01", "b": "escp-nessus02", "c": "escp-nessus03"}

HOSTS = {h["host"]: h for h in D.hardware()}
WIN = [h for h in HOSTS if "Windows" in HOSTS[h]["os"]]
WIN_PROD = [h for h in WIN if h.startswith("escp-")]
RHEL = [h for h in HOSTS if "Red Hat" in HOSTS[h]["os"]]
SPLUNK = [h for h in HOSTS if "splk" in h]
TSC = ["escp-tsc01", "escd-tsc01"]
NESSUS = ["escp-nessus01", "escp-nessus02", "escp-nessus03"]

def ports(host):
    h = HOSTS[host]
    if "Windows" in h["os"]:
        p = [("tcp", 445, "cifs"), ("tcp", 5986, "www")]
        if "pvwa" in host: p.append(("tcp", 443, "www"))
        if "psm0" in host: p.append(("tcp", 3389, "msrdp"))
        if "vault" in host: p = [("tcp", 1858, "unknown"), ("tcp", 445, "cifs"), ("tcp", 5986, "www")]
        return p
    if "PAN-OS" in h["os"] or "Panorama" in h["os"]:
        p = [("tcp", 22, "ssh"), ("tcp", 443, "www")]
        if "panorama" in host: p += [("tcp", 3978, "unknown"), ("tcp", 28443, "www")]
        return p
    p = [("tcp", 22, "ssh")]
    if "splk" in host:
        p.append(("tcp", 8089, "www"))
        if "-sh" in host or "-es" in host or "aio" in host: p.append(("tcp", 8000, "www"))
        if "idx" in host: p += [("tcp", 9997, "unknown"), ("tcp", 9887, "unknown")]
        if "-hf" in host: p += [("tcp", 9997, "unknown"), ("tcp", 6514, "syslog-tls"), ("tcp", 8088, "www")]
    if "tsc" in host or "soar" in host: p.append(("tcp", 443, "www"))
    if "nessus" in host: p.append(("tcp", 8834, "www"))
    if "nnm" in host: p.append(("tcp", 8835, "www"))
    if "eks" in host: p = [("tcp", 10250, "www")]
    return p

# ------------------------------------------------------------------ vulnerability catalogue (real Tenable data)
V = {
 320378: dict(name="Splunk Enterprise 9.3.0 < 9.3.13, 9.4.0 < 9.4.12, 10.0.0 < 10.0.7, 10.2.0 < 10.2.4 (SVD-2026-0601)", fam="CGI abuses", sev="High",
   v3=8.8, v2=9.0, cve="CVE-2026-20251", local=False, ptype="remote", vpub="2026-06-10", ppub="2026-06-10", plpub="2026-06-10", exploit="No",
   syn="An application running on a remote web server host is affected by a vulnerability.",
   desc="The version of Splunk Enterprise installed on the remote host is prior to a fixed release. It is affected by a deserialization vulnerability in the Splunk Secure Gateway app's handling of App KV Store data that could allow a low-privileged user to execute code. Nessus has not tested for this issue but has instead relied only on the application's self-reported version number.",
   sol="Upgrade Splunk Enterprise to 10.0.7, 10.2.4, 10.4.0 or later.", see="https://advisory.splunk.com/advisories/SVD-2026-0601",
   cpe="cpe:/a:splunk:splunk", out=lambda h, p: f"\n  URL               : https://{h}.esc.fea.example.gov:{p}/\n  Installed version : 10.0.2\n  Fixed version     : 10.0.7\n"),
 299698: dict(name="Tenable Security Center < 6.8.0 Multiple Vulnerabilities (TNS-2026-07)", fam="Misc.", sev="High",
   v3=8.8, v2=9.0, cve="CVE-2023-6918, CVE-2025-12818, CVE-2026-2697, CVE-2026-2698", local=False, ptype="combined", vpub="2026-02-18", ppub="2026-02-18", plpub="2026-02-20", exploit="No",
   syn="An instance of Security Center installed on the remote system is affected by multiple vulnerabilities.",
   desc="According to its self-reported version, the Tenable Security Center installed on the remote host is prior to 6.8.0. It is therefore affected by multiple vulnerabilities in bundled third-party components and the application, as described in Tenable advisory TNS-2026-07.",
   sol="Upgrade to Tenable Security Center 6.8.0 or later.", see="https://www.tenable.com/security/tns-2026-07",
   cpe="cpe:/a:tenable:securitycenter", out=lambda h, p: "\n  Installed version : 6.6.0\n  Fixed version     : 6.8.0\n"),
 296746: dict(name="OpenJDK 8 <= 8u472 / 11.0.0 <= 11.0.29 / 17.0.0 <= 17.0.17 / 21.0.0 <= 21.0.9 / 25.0.0 <= 25.0.1 Multiple Vulnerabilities (2026-01-20)", fam="Misc.", sev="High",
   v3=7.4, v2=7.8, cve="CVE-2026-21925, CVE-2026-21932, CVE-2026-21933, CVE-2026-21945", local=True, ptype="local", vpub="2026-01-20", ppub="2026-01-20", plpub="2026-01-27", exploit="No",
   syn="OpenJDK is affected by multiple vulnerabilities.",
   desc="The version of OpenJDK installed on the remote host is affected by multiple vulnerabilities as referenced in the 2026-01-20 advisory. Nessus has not tested for these issues but has instead relied only on the application's self-reported version number.",
   sol="Upgrade to an OpenJDK version greater than 8u472 / 11.0.29 / 17.0.17 / 21.0.9 / 25.0.1.", see="https://openjdk.java.net/groups/vulnerability/advisories/2026-01-20",
   cpe="cpe:/a:oracle:openjdk", out=lambda h, p: "\n  Path              : /opt/sc/support/java/\n  Installed version : 21.0.4+7\n  Fixed version     : Upgrade to a version greater than 21.0.9\n"),
 342401: dict(name="RHEL 9 : kernel (RHSA-2026:62568)", fam="Red Hat Local Security Checks", sev="High",
   v3=7.8, v2=6.8, cve="CVE-2024-46744, CVE-2025-68211, CVE-2026-43023, CVE-2026-43114, CVE-2026-46099, CVE-2026-46056, CVE-2026-46145, CVE-2026-53006, CVE-2026-64002, CVE-2026-64304, CVE-2026-74480, CVE-2026-74580",
   local=True, ptype="local", vpub="2026-09-02", ppub="2026-09-02", plpub="2026-09-02", exploit="Yes",
   syn="The remote Red Hat host is missing one or more security updates.",
   desc="The remote Red Hat Enterprise Linux 9 host has kernel packages installed that are affected by multiple vulnerabilities as referenced in advisory RHSA-2026:62568, including a Squashfs symlink size check issue and several use-after-free conditions that could allow local privilege escalation. Note that Nessus has not tested for these issues but has instead relied only on the package version reported by the host.",
   sol="Update the affected kernel packages and reboot.", see="https://access.redhat.com/errata/RHSA-2026:62568",
   cpe="cpe:/o:redhat:enterprise_linux:9", out=lambda h, p: "\n  Remote package installed : kernel-5.14.0-570.42.1.el9_6\n  Should be                : kernel-5.14.0-570.58.1.el9_6 (per RHSA-2026:62568)\n\n  NOTE: The running kernel will also be reported until the host is rebooted.\n"),
 343870: dict(name="KB5122882: Windows Server 2022 / Azure Stack HCI 22H2 Security Update (September 2026)", fam="Windows : Microsoft Bulletins", sev="Critical",
   v3=9.8, v2=10.0, cve="CVE-2026-50349, CVE-2026-56172, CVE-2026-56177, CVE-2026-62694, CVE-2026-62697, CVE-2026-62706, CVE-2026-62759, CVE-2026-62762, CVE-2026-62801, CVE-2026-62810, CVE-2026-62813, CVE-2026-68824",
   local=True, ptype="local", vpub="2026-09-08", ppub="2026-09-08", plpub="2026-09-08", exploit="Yes",
   syn="The remote Windows host is affected by multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5122882 (September 2026). It is therefore affected by multiple vulnerabilities, including remote code execution and elevation of privilege issues.",
   sol="Apply Security Update 5122882.", see="https://support.microsoft.com/help/5122882",
   cpe="cpe:/o:microsoft:windows", out=lambda h, p: "\n  The remote host is missing one of the following rollup KBs :\n    - 5122882\n\n  - C:\\Windows\\system32\\ntoskrnl.exe has not been patched.\n    Remote version : 10.0.20348.4171\n    Should be      : 10.0.20348.4294\n"),
 365470: dict(name="KB5126655: Windows Server 2022 / Azure Stack HCI 22H2 Security Update (October 2026)", fam="Windows : Microsoft Bulletins", sev="Critical",
   v3=9.8, v2=10.0, cve="CVE-2026-100201, CVE-2026-100202, CVE-2026-100203, CVE-2026-100215, CVE-2026-100216, CVE-2026-100217, CVE-2026-100218, CVE-2026-100219, CVE-2026-100220, CVE-2026-100222, CVE-2026-100225, CVE-2026-102186",
   local=True, ptype="local", vpub="2026-10-13", ppub="2026-10-13", plpub="2026-10-13", exploit="Yes",
   syn="The affected Windows host is missing a security update and has multiple vulnerabilities.",
   desc="The remote Windows host is missing security update 5126655 (October 2026). It is therefore affected by multiple vulnerabilities, including remote code execution and elevation of privilege issues.",
   sol="Apply Security Update 5126655.", see="https://support.microsoft.com/help/5126655",
   cpe="cpe:/o:microsoft:windows", out=lambda h, p: "\n  The remote host is missing one of the following rollup KBs :\n    - 5126655\n\n  - C:\\Windows\\system32\\ntoskrnl.exe has not been patched.\n    Remote version : 10.0.20348.4294\n    Should be      : 10.0.20348.4405\n"),
 166555: dict(name="WinVerifyTrust Signature Validation CVE-2013-3900 Mitigation (EnableCertPaddingCheck)", fam="Windows : Microsoft Bulletins", sev="High",
   v3=8.8, v2=7.6, cve="CVE-2013-3900", local=True, ptype="local", vpub="2013-12-10", ppub="2013-12-10", plpub="2022-10-26", exploit="Yes",
   syn="The Windows host may be missing a mitigation for a remote code execution vulnerability.",
   desc="A remote code execution vulnerability exists in the way the WinVerifyTrust function handles Windows Authenticode signature verification for PE files. The opt-in EnableCertPaddingCheck mitigation is not enabled on the remote host.",
   sol="Create and set the EnableCertPaddingCheck registry value (REG_DWORD = 1) under HKLM\\Software\\Microsoft\\Cryptography\\Wintrust\\Config and, on 64-bit systems, HKLM\\Software\\Wow6432Node\\Microsoft\\Cryptography\\Wintrust\\Config.",
   see="https://msrc.microsoft.com/update-guide/vulnerability/CVE-2013-3900", cpe="cpe:/o:microsoft:windows",
   out=lambda h, p: "\n  Nessus detected the following registry value is not set :\n    HKLM\\Software\\Microsoft\\Cryptography\\Wintrust\\Config\\EnableCertPaddingCheck\n    HKLM\\Software\\Wow6432Node\\Microsoft\\Cryptography\\Wintrust\\Config\\EnableCertPaddingCheck\n"),
 63155: dict(name="Microsoft Windows Unquoted Service Path Enumeration", fam="Windows", sev="High",
   v3=7.8, v2=9.3, cve="CVE-2013-1609, CVE-2014-0759, CVE-2014-5455", local=True, ptype="local", vpub="2012-12-05", ppub="2012-12-05", plpub="2012-12-05", exploit="Yes",
   syn="The remote Windows host has at least one service installed that uses an unquoted service path.",
   desc="The remote Windows host has at least one service whose executable path contains a space and is not enclosed in quotes. A local attacker able to write to a parent directory could gain elevated privileges.",
   sol="Ensure that any services that contain a space in the path enclose the path in quotes.", see="https://www.tenable.com/plugins/nessus/63155",
   cpe="cpe:/o:microsoft:windows", out=lambda h, p: "\n  Nessus found the following service with an untrusted path :\n    ESCHealthAgent : C:\\Program Files\\ESC Health Agent\\bin\\eschealth.exe -service\n"),
 132101: dict(name="Windows Speculative Execution Configuration Check", fam="Windows", sev="Medium",
   v3=5.6, v2=4.7, cve="CVE-2017-5715, CVE-2017-5753, CVE-2017-5754, CVE-2018-3639, CVE-2018-3615, CVE-2018-3620, CVE-2018-3646, CVE-2018-11091, CVE-2018-12126, CVE-2018-12127, CVE-2018-12130, CVE-2019-11135",
   local=True, ptype="local", vpub="2018-01-03", ppub="2018-01-03", plpub="2019-12-12", exploit="Yes",
   syn="The remote host has not properly mitigated a series of known speculative execution vulnerabilities.",
   desc="The remote host is affected by a series of speculative execution vulnerabilities and has not been fully configured with the mitigations recommended by Microsoft (FeatureSettingsOverride / FeatureSettingsOverrideMask registry values).",
   sol="Enable mitigations by configuring the FeatureSettingsOverride and FeatureSettingsOverrideMask registry values as described in Microsoft guidance.", see="https://support.microsoft.com/help/4072698",
   cpe="cpe:/o:microsoft:windows", out=lambda h, p: "\n  An update to the FeatureSettingsOverride registry value is required :\n    Current value of FeatureSettingsOverride     : (not set)\n    Current value of FeatureSettingsOverrideMask : (not set)\n"),
 51192: dict(name="SSL Certificate Cannot Be Trusted", fam="General", sev="Medium",
   v3=6.5, v2=6.4, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2010-12-15", exploit="No",
   syn="The SSL certificate for this service cannot be trusted.",
   desc="The server's X.509 certificate cannot be trusted because its chain does not end in a recognized certificate authority (the certificate is self-signed).",
   sol="Purchase or generate a proper SSL certificate for this service.", see="https://www.itu.int/rec/T-REC-X.509/en", cpe="",
   out=lambda h, p: "\n  The following certificate was at the top of the certificate chain sent by the remote host, but it is signed by an unknown certificate authority :\n  |-Subject : O=Nessus Users United/OU=Nessus Server/L=New York/C=US/ST=NY/CN=" + h + "\n  |-Issuer  : O=Nessus Users United/OU=Nessus Certification Authority/L=New York/C=US/ST=NY/CN=Nessus Certification Authority\n"),
 57582: dict(name="SSL Self-Signed Certificate", fam="General", sev="Medium",
   v3=6.5, v2=6.4, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2012-01-17", exploit="No",
   syn="The SSL certificate chain for this service ends in an unrecognized self-signed certificate.",
   desc="The X.509 certificate chain for this service is not signed by a recognized certificate authority.",
   sol="Purchase or generate a proper SSL certificate for this service.", see="", cpe="",
   out=lambda h, p: "\n  The following certificate was found at the top of the certificate chain sent by the remote host, but is self-signed and was not found in the list of known certificate authorities :\n  |-Subject : CN=Nessus Certification Authority\n"),
 104743: dict(name="TLS Version 1.0 Protocol Detection", fam="Service detection", sev="Medium",
   v3=6.5, v2=6.1, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2017-11-22", exploit="No",
   syn="The remote service encrypts traffic using an older version of TLS.",
   desc="The remote service accepts connections encrypted using TLS 1.0, which has cryptographic design flaws. TLS 1.0 is not permitted by FEA policy or NIST SP 800-52 Rev. 2.",
   sol="Enable support for TLS 1.2 and 1.3, and disable support for TLS 1.0.", see="https://tools.ietf.org/html/draft-ietf-tls-oldversions-deprecate-00", cpe="",
   out=lambda h, p: "\n  TLSv1 is enabled and the server supports at least one cipher.\n"),
 157288: dict(name="TLS Version 1.1 Deprecated Protocol", fam="Service detection", sev="Medium",
   v3=6.5, v2=6.1, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2022-04-04", exploit="No",
   syn="The remote service encrypts traffic using an older version of TLS.",
   desc="The remote service accepts connections encrypted using TLS 1.1, which lacks support for current and recommended cipher suites.",
   sol="Enable support for TLS 1.2 and/or 1.3, and disable support for TLS 1.1.", see="https://datatracker.ietf.org/doc/html/rfc8996", cpe="",
   out=lambda h, p: "\n  TLSv1.1 is enabled and the server supports at least one cipher.\n"),
 142960: dict(name="HSTS Missing From HTTPS Server (RFC 6797)", fam="Web Servers", sev="Medium",
   v3=6.5, v2=5.8, cve="", local=False, ptype="remote", vpub="", ppub="", plpub="2020-11-17", exploit="No",
   syn="The remote web server is not enforcing HSTS, as defined by RFC 6797.",
   desc="The remote web server does not send the Strict-Transport-Security response header, leaving clients susceptible to downgrade and cookie-hijacking attacks.",
   sol="Configure the remote web server to use HSTS.", see="https://tools.ietf.org/html/rfc6797", cpe="",
   out=lambda h, p: "\n  The remote HTTPS server does not send the HTTP \"Strict-Transport-Security\" header.\n"),
 201194: dict(name="OpenSSH < 9.8 RCE", fam="Misc.", sev="High",
   v3=8.1, v2=9.3, cve="CVE-2024-39894, CVE-2024-6387", local=False, ptype="remote", vpub="2024-07-01", ppub="2024-07-01", plpub="2024-07-02", exploit="Yes",
   syn="The SSH server running on the remote host is affected by a vulnerability.",
   desc="The version of OpenSSH installed on the remote host is prior to 9.8. It is therefore affected by a signal handler race condition (regreSSHion) that may allow unauthenticated remote code execution. Nessus has not tested for this issue but has instead relied only on the application's self-reported version number.",
   sol="Upgrade to OpenSSH version 9.8 or later.", see="https://www.openssh.com/txt/release-9.8", cpe="cpe:/a:openbsd:openssh",
   out=lambda h, p: "\n  Version source    : SSH-2.0-OpenSSH_8.7\n  Installed version : 8.7\n  Fixed version     : 9.8p1 / 9.8\n"),
}
INFO = {
 19506: ("Nessus Scan Information", "Settings"), 141118: ("Target Credential Status by Authentication Protocol - Valid Credentials Provided", "Settings"),
 110723: ("Target Credential Status by Authentication Protocol - No Credentials Provided", "Settings"), 117887: ("OS Security Patch Assessment Available", "Settings"),
 11219: ("Nessus SYN scanner", "Port scanners"), 22964: ("Service Detection", "Service detection"), 11936: ("OS Identification", "General"),
 45590: ("Common Platform Enumeration (CPE)", "General"), 10267: ("SSH Server Type and Version Information", "Service detection"),
 56984: ("SSL / TLS Versions Supported", "General"), 10863: ("SSL Certificate Information", "General"),
}

# ------------------------------------------------------------------ lifecycle: week -> list of hosts
def every(hosts): return {w: list(hosts) for w in range(1, 7)}
LIFE = {
 320378: every(SPLUNK),                                                           # High – open all 6 weeks (POA&M candidate)
 299698: every(TSC),                                                              # High – vendor dependency, open all 6 weeks
 296746: {w: TSC for w in (1, 2, 3, 4, 6)},                                       # High – local check (absent in uncredentialed wk5)
 342401: {1: NESSUS + ["escp-nnm01", "escp-capsmp01", "escd-splk-aio01"], 2: ["escp-capsmp01"], 3: ["escp-capsmp01"],
          4: ["escp-capsmp01", "escp-nessus02"], 6: ["escp-capsmp01"]},           # reappears wk4 on nessus02 (snapshot revert)
 343870: {1: WIN, 4: ["escp-capsm02"]},                                           # Critical – fixed wk2, reappears wk4 (stale AMI rebuild)
 365470: {3: WIN, 4: ["escp-capsm02"]},                                           # Critical – released 10/13, fixed wk4/wk6
 166555: {1: WIN, 4: ["escp-capsm02"]},                                           # High – fixed wk2 via GPO, reappears wk4
 63155:  {1: ["escp-cacpm01"], 2: ["escp-cacpm01"], 3: ["escp-cacpm01"], 6: ["escp-cacpm01"]},  # High – fixed wk4, reappears wk6
 132101: {1: WIN, 2: WIN, 3: WIN},                                                # Medium – fixed wk4
 51192:  {1: NESSUS, 6: NESSUS},                                                  # Medium – fixed wk2, reappears wk6 after rebuild
 57582:  {1: NESSUS, 6: NESSUS},
 104743: {1: ["escp-capvwa01", "escp-capvwa02"]},
 157288: {1: ["escp-capvwa01", "escp-capvwa02"]},
 142960: every(["escp-tsc01"]),
 201194: {5: [h for h in RHEL]},                                                  # uncredentialed banner-based finding (backport FP)
}
PORT_FOR = {320378: 8089, 299698: 443, 51192: 8834, 57582: 8834, 104743: 443, 157288: 443, 142960: 443, 201194: 22}

def port_of(pid, host):
    if pid in PORT_FOR: return PORT_FOR[pid]
    return 445 if "Windows" in HOSTS[host]["os"] else 0

HEAD = ["Scan Name", "Scan Date", "Scan Type", "Plugin", "Plugin Name", "Family", "Severity", "IP Address", "DNS Name", "NetBIOS Name", "Protocol", "Port",
        "Exploit?", "Repository", "Plugin Text", "Synopsis", "Description", "Solution", "See Also", "Risk Factor", "CVSS V3 Base Score", "CVSS V2 Base Score",
        "CPE", "CVE", "First Discovered", "Last Observed", "Vuln Publication Date", "Patch Publication Date", "Plugin Publication Date", "Check Type", "Scanner"]

def fqdn(h): return f"{h}.esc.fea.example.gov"

def build():
    first_seen = {}
    prev_present = set()
    summary = []
    for w, date in enumerate(WEEKS, 1):
        cred = CRED[w]
        sname = f"ESC-Weekly-{'Credentialed' if cred else 'Uncredentialed'}-W{w:02d}"
        stype = "Credentialed (SSH key via CyberArk / WinRM-HTTPS)" if cred else "Uncredentialed (network-only)"
        ts = f"{date:%Y-%m-%d} 02:00 UTC"
        rows, present = [], set()
        for host in sorted(HOSTS):
            h = HOSTS[host]; ip = h["ip"]; nb = host.upper()[:15] if "Windows" in h["os"] else ""
            scanner = SCANNER.get(h["az"][-1], "escp-nessus01")
            repo = "ESC-Prod" if host.startswith(("escp", "escn", "escs")) else ("ESC-DevTest" if host.startswith("escd") else "ESC-DR")
            def add(pid, name, fam, sev, port, proto, text, vuln=None):
                v = vuln or {}
                key = (pid, host, port)
                if vuln:
                    present.add(key)
                    # local checks are not observable in an uncredentialed scan -> do not reset first-seen across wk5
                    carried = key in prev_present
                    if not carried: first_seen[key] = date
                fd = first_seen.get(key, date) if vuln else date
                rows.append([sname, ts, stype, pid, name, fam, sev, ip, fqdn(host), nb, proto, port,
                             v.get("exploit", "No"), repo, f"<plugin_output>{text}</plugin_output>", v.get("syn", ""), v.get("desc", ""), v.get("sol", "n/a"),
                             v.get("see", ""), sev if sev != "Info" else "None", v.get("v3", ""), v.get("v2", ""), v.get("cpe", ""), v.get("cve", ""),
                             f"{fd:%Y-%m-%d}", f"{date:%Y-%m-%d}", v.get("vpub", ""), v.get("ppub", ""), v.get("plpub", ""), v.get("ptype", "summary"), scanner])
            # informational plugins
            add(19506, INFO[19506][0], "Settings", "Info", 0, "tcp",
                f"\nInformation about this scan :\n\nNessus version : 10.9.3\nScan name : {sname}\nScanner IP : 10.40.{10 + 2 * ('abc'.index(h['az'][-1]) if h['az'][-1] in 'abc' else 0)}.{82 + ('abc'.index(h['az'][-1]) if h['az'][-1] in 'abc' else 0)}\n"
                f"Port scanner(s) : nessus_syn_scanner\nCredentialed checks : {'yes' if cred else 'no'}\nPatch management checks : None\nCGI scanning : disabled\nSafe checks : yes\nScan Start Date : {date:%Y/%m/%d} 2:00 UTC\n")
            if cred:
                proto_auth = "SMB" if "Windows" in h["os"] else "SSH"
                add(141118, INFO[141118][0], "Settings", "Info", 445 if proto_auth == "SMB" else 22, "tcp",
                    f"\nCredentials were provided for the following protocol and were valid :\n  - {proto_auth} : user 'svc-esc-{'winscan' if proto_auth=='SMB' else 'nessus'}' (CyberArk-managed)\n")
                add(117887, INFO[117887][0], "Settings", "Info", 0, "tcp", f"\nOS Security Patch Assessment is available for this host.\n  Protocol : {proto_auth}\n")
            else:
                add(110723, INFO[110723][0], "Settings", "Info", 0, "tcp", "\nNessus was unable to execute credentialed checks because no credentials were provided.\n")
            for proto, port, svc in ports(host):
                add(11219, INFO[11219][0], "Port scanners", "Info", port, proto, "\nPort " + str(port) + "/" + proto + " was found to be open\n")
                add(22964, INFO[22964][0], "Service detection", "Info", port, proto, f"\nA {svc} server is running on this port" + (" through TLSv1.2." if port in (443, 8089, 8000, 8834, 8835, 5986, 6514, 8088, 28443) else "."))
                if port in (443, 8089, 8000, 8834, 5986, 28443):
                    vers = "TLSv1.2 and TLSv1.3" if host not in ("escp-capvwa01", "escp-capvwa02") or w != 1 else "TLSv1, TLSv1.1, TLSv1.2"
                    add(56984, INFO[56984][0], "General", "Info", port, proto, f"\nThis port supports {vers}.\n")
                if port == 22:
                    add(10267, INFO[10267][0], "Service detection", "Info", 22, "tcp", "\nSSH version : SSH-2.0-OpenSSH_8.7\nSSH supported authentication : publickey,gssapi-keyex,gssapi-with-mic\n")
            add(11936, INFO[11936][0], "General", "Info", 0, "tcp", f"\nRemote operating system : {h['os'].split(' (')[0]}\nConfidence level : {'100' if cred else '65'}\nMethod : {'LinuxDistribution' if cred else 'SSH'}\n")
            # vulnerabilities
            for pid, life in LIFE.items():
                if host in life.get(w, []):
                    v = V[pid]
                    if v["local"] and not cred: continue
                    port = port_of(pid, host)
                    add(pid, v["name"], v["fam"], v["sev"], port, "tcp", v["out"](host, port), v)
                    summary.append((w, pid, v["sev"], host))
        # an uncredentialed scan cannot observe local checks, so carry the prior state forward
        prev_present = present if cred else prev_present | present
        fn = os.path.join(OUT, f"ESC_VulnScan_W{w}_{date:%Y-%m-%d}_{'Credentialed' if cred else 'Uncredentialed'}.csv")
        with open(fn, "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f, quoting=csv.QUOTE_ALL); wr.writerow(HEAD); wr.writerows(rows)
        print(fn, len(rows), "rows")
    return summary

if __name__ == "__main__":
    build()
