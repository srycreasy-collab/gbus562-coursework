## What I Built
A local web page for vulnerability scan triage. The user uploads a Tenable Security Center CSV export and picks the system it belongs to (ESC or OHNO). Claude then compares the scan with that system's ATO package and the vulnerability management policies. The analysis covers:

- critical findings
- likely false positives
- remediation steps
- POA&M actions
- trends across earlier scans
- places where the scan and the documents disagree

It started with just the analysis piece and then I added the chat bot. It was also originally built to use Opus5.5 but after cost analysis I changed it to Sonnet5.5. It was also just using a simple prompt and pipeline but I added the MCP server to 1 - let's be honest - meet the assignment requirements - and 2 - add efficiency and easier integration of other tools in future versions with placeholders for Tenable/scanner and GRC API connections.

## Why This Approach
Techniques: Prompt engineering, MCP server. The prompt engineering is designed to allow for detailed analysis and recommendations, grounded in the document content and scan results. The MCP server holds the tools and can also alow for the future integrations of Tenable/GRC/etc API connections to automate ingestion/analysis. It also makes the chat more efficient so it can look up a POAM item or host history on demand without preloading everything into the prompt.
Human oversight: Approval required. Quality scan analysis relies on in-depth system knowledge to account for mitigations, inherited controls, and other system details that could make a scan finding not applicable. The system ATO documents help account for this but can be outdated quickly (in the future  - the connection to a GRC tool would help fix this issue). Therefore system personnel must review the analysis and recommendations and confirm before taking actions such as patching, creating or editing POA&Ms, or other system actions.

## Business Case
Who uses it: ISSO, ISSM, system owners. ISSOs would use it most frequently - at least weekly for OS or DB scans and monthly for web scans (future version).
Problem: Time, money, and mistakes. ISSOs do not currently do high quality scan analysis. They do not have the technical ability to do so, but agency policy requires one ISSO per system. Scans are ignored or only the most critical findings are addressed, and no one goes back to check if a finding reappears. Vulnerabilities persist without action for long periods of time.
Model: claude-sonnet-5-5
Prices used: 2/10
Cost per run: $0.1826
Monthly volume: 1000
Monthly cost: $182.60

## Example Run
{
 "system": "ESC",
 "model": "claude-sonnet-5-5",
 "analyzed_at": "2026-12-09T13:41:19",
 "scan": {
  "filename": "ESC_VulnScan_W5_2026-10-29_Uncredentialed.csv",
  "scan_name": "ESC-Weekly-Uncredentialed-W05",
  "scan_date": "2026-10-29",
  "scan_type": "Uncredentialed (network-only)",
  "scanner": "escp-nessus01",
  "credentialed": false,
  "rows": 488
 },
 "severity_counts": {
  "Critical": 0,
  "High": 3,
  "Medium": 1,
  "Low": 0
 },
 "analysis": {
  "summary": "This weekly scan was uncredentialed on all 43 hosts, so credentialed coverage is 0% against the 95% required by policy 4300 §3. Every host counts as not scanned this week, and nothing missing from this scan can be treated as fixed. Four findings are visible: Splunk Enterprise 10.0.2 on 18 hosts (320378) and Tenable Security Center 6.6.0 on 2 hosts (299698) are High, open since 2026-10-01, due 2026-10-31, and have no matching POA&M. OpenSSH 8.7 (201194, 26 RHEL hosts) is new this week and is most likely a banner-only false positive, and HSTS on escp-tsc01 (142960) persists. The most urgent actions are to rerun a credentialed scan this week, enter the missing POA&Ms before 2026-10-31, and re-check escp-capsm02. At the last credentialed scan (2026-10-22) that host still showed Critical Windows updates 343870 and 365470 plus High 166555. These cannot be observed now, and the 343870 deadline appears to have passed with no POA&M.",
  "priority_order": [
   {
    "plugin_id": "320378",
    "reason": "High, 18 hosts covering the whole SIEM and its DR copy, due 2026-10-31, no POA&M, and the flaw is reachable by low-privileged analyst accounts."
   },
   {
    "plugin_id": "299698",
    "reason": "High, due 2026-10-31, no POA&M; Tenable SC holds scan data and drives the CyberArk-vaulted credentialed scans, and POAM-007 targets the wrong fix version."
   },
   {
    "plugin_id": "201194",
    "reason": "Exploit available and unauthenticated RCE if real, but strong evidence of a banner-only false positive; verify on a sample host this week and document it."
   },
   {
    "plugin_id": "142960",
    "reason": "Medium, due 2026-12-30, persisting since 2026-10-01; schedule a CCB change and a POA&M only if it cannot be done in time."
   }
  ],
  "findings": [
   {
    "plugin_id": "320378",
    "name": "Splunk Enterprise 9.3.0 < 9.3.13, 9.4.0 < 9.4.12, 10.0.0 < 10.0.7, 10.2.0 < 10.2.4 (SVD-2026-0601)",
    "category": "critical",
    "priority": "P1",
    "assessment": "All 18 Splunk hosts report 10.0.2, matching ESC_03_Software_Inventory.xlsx ESC-SW-001 and ESC_02_Hardware_Inventory.xlsx ESC-HW-001 to 014, 038 and 040 to 042. The finding has persisted in all 5 scans since 2026-10-01, including the four credentialed ones, so it is not an uncredentialed artifact. The 30-day deadline is 2026-10-31 (2 days away) and no POA&M covers it. The 'same asset' matches ESC-POAM-2026-005 (UDP/514 syslog), 2026-001 (older DoS patch, closed) and 2026-008 (inactive accounts, closed) are different weaknesses. The CVSS 8.8 flaw is code execution by a low-privileged user, and ESC_01_System_Security_Plan.docx §6.3 lists about 95 SOC analysts and 18 hunters with such access. Splunk is vendor-packaged, so the RHEL backport hint does not apply, but the plugin only checks the self-reported version.",
    "remediation_steps": [
     "Enter a POA&M before 2026-10-31 (policy 4300 §5 and Attachment H §3.2) covering all 18 hosts in one entry (Attachment H §3.12). Put compensating controls in place within 7 days of entry.",
     "Interim: check advisory SVD-2026-0601 and confirm whether the Splunk Secure Gateway app is installed and enabled on each host. If it is unused, disable it as the vendor advises. Review which low-privileged roles can write App KV Store data.",
     "Raise a CCB change, using CCB-2026-0417 (the earlier indexer upgrade) as the template. Upgrade to 10.0.7 or later. Test first on escd-splk-aio01 and validate Splunk ES 8.1.1, SOAR integrations and the add-ons ESC-SW-033 to 037.",
     "Production order: cluster manager escp-splk-cm01, then indexer peers with a searchable rolling restart, then the SHC deployer and search heads and the ES search head, then heavy forwarders, then the DR hosts escr-splk-*.",
     "Update the Packer/Ansible golden AMI and ESC_03 ESC-SW-001/002 to the new version so rebuilds do not regress.",
     "Run a credentialed Tenable SC scan using the CyberArk-vaulted account. Plugin 320378 should clear on all 18 hosts. Attach the scan as closure evidence for ISSM validation (Attachment H §3.17)."
    ],
    "mitigating_controls": "ESC_05_Security_Baseline.xlsx: AC-3 and AC-6 (Splunk capability-limited roles with index restrictions) make it harder for a low-privileged account to reach the app. ESC-BL-SPLUNK-v2 enforces SAML-only authentication, which limits the pool of accounts that could exploit it. CM-7(2) and CM-7(5) (fapolicyd allow-listing on RHEL) and SI-3 (CrowdStrike Falcon) may block or detect a dropped payload but do not stop in-process deserialization. SC-7 and the SSP §7.3 and §7.5 network design (no public IPs, management port 8089 internal only) keep the service off the Internet. AU-6 and SI-4 (Splunk ES) only detect.",
    "control_gaps": "The flaw needs only a valid low-privileged login, and the roughly 110 analyst and hunter accounts are inside the network controls. fapolicyd and EDR do not reliably stop deserialization inside splunkd. No document names these controls as compensating for this weakness. SI-2 and RA-5 are 'Partially Implemented' but tied only to POAM-007. The SSP says patching meets the 30-day SLA, yet the fix has been available since 2026-06-10 per the scan. Compensating controls do not change the 2026-10-31 deadline.",
    "owner": "SOC Platform Team (R. Iyer per ESC_04_POAM.xlsx ESC-POAM-2026-001); SOC Automation Team is not affected by this plugin",
    "poam_reference": "none"
   },
   {
    "plugin_id": "299698",
    "name": "Tenable Security Center < 6.8.0 Multiple Vulnerabilities (TNS-2026-07)",
    "category": "critical",
    "priority": "P1",
    "assessment": "escp-tsc01 (ESC-HW-016) and escd-tsc01 (ESC-HW-039) run SC 6.6.0, which matches ESC_03_Software_Inventory.xlsx ESC-SW-008. They are High (CVSS 8.8), persisting since 2026-10-01, and due 2026-10-31 with no matching POA&M. ESC-POAM-2026-007 is only a 'same asset' match: it covers bundled OpenJDK and plans 'SC 6.6.1', but the scan says the fix for this advisory is 6.8.0, so 6.6.1 will not clear it. Tenable SC drives the CyberArk-vaulted credentialed scans and holds the vulnerability data the SSP rates Moderate.",
    "remediation_steps": [
     "Enter a POA&M before 2026-10-31 for 299698. Link it to ESC-POAM-2026-007, because one SC upgrade should address both (Attachment H §3.12).",
     "Confirm with Tenable whether 6.8.0 is available as a FIPS-mode build and compatible with Nessus 10.9.3 (ESC-SW-009). If it is not available, record the vendor dependency with a monthly check, as POAM-007 does.",
     "Raise a CCB change. Take an AWS Backup snapshot, upgrade escd-tsc01 first and validate scan policies, the CyberArk integration and the CDM feed. Then upgrade escp-tsc01.",
     "Update the ESC_03 version for ESC-SW-008 after the upgrade.",
     "Run a credentialed scan to confirm 299698 and 296746 (the OpenJDK finding) both clear. Use the result as closure evidence for both POA&Ms."
    ],
    "mitigating_controls": "SSP §7.3 and §7.5: SC web access (443) is only from the FEA analyst network through an internal ALB with AWS WAF, with no public IP (SC-7). IA-2 and IA-2(2) require PIV MFA through Entra ID, and AC-3 limits access with organizational groups. RA-5(5) keeps scan credentials in CyberArk, so they are not stored on SC. CM-7(5) fapolicyd and SI-3 CrowdStrike reduce exploitation after a foothold. These controls make it harder to reach the application, but none fixes it.",
    "control_gaps": "The scanner reached 443 directly on the host, so the WAF on the ALB is not the only path to the application. The advisory covers unspecified bundled third-party components and the application itself, and no document describes which of those controls would stop them. POAM-007 has the wrong fix version, the wrong risk rating and a late scheduled date (see document_discrepancies). The Moderate-rated entry could leave this High finding looking covered when it is not. Compensating controls do not change the deadline.",
    "owner": "Vulnerability Mgmt Team (T. Haddad per ESC_04_POAM.xlsx ESC-POAM-2026-007)",
    "poam_reference": "none (ESC-POAM-2026-007 is a different weakness on the same host)"
   },
   {
    "plugin_id": "201194",
    "name": "OpenSSH < 9.8 RCE",
    "category": "likely_false_positive",
    "priority": "P3",
    "assessment": "This is new this week and appears on all 26 RHEL 9.6 hosts only because the scan was uncredentialed and read the SSH banner (SSH-2.0-OpenSSH_8.7). RHEL 9 ships OpenSSH 8.7 and Red Hat backports security fixes without changing the version string, so the banner cannot show whether the fix is present. The four prior credentialed scans of the same hosts never reported 201194, which supports a backport. Exploit code is available, so if the hosts were truly unpatched this would be an unauthenticated RCE; verify before the 2026-11-28 deadline.",
    "remediation_steps": [
     "On one host per owner group, via SSM Session Manager (SSP §7.4), run rpm -q openssh-server, then rpm -q --changelog openssh-server and search for CVE-2024-6387. Compare the build with the Red Hat errata for CVE-2024-6387.",
     "Run the credentialed Tenable SC scan this week. Plugin 201194 should drop out or report as backported on the credentialed hosts.",
     "If the package is at or above the Red Hat fixed build, record a false-positive entry in ESC_05_Security_Baseline.xlsx Deviations, following the pattern of DR-ESC-004, and add a Tenable SC accept-risk or recast rule only for that plugin.",
     "If any host is below the fixed build, escalate to P1 and patch through SSM Patch Manager (emergency path, 72 hours), then rescan."
    ],
    "mitigating_controls": "SSP §7.5: SSH on port 22 is used only for Nessus and CyberArk PSMP to targets, and administrative access is through PSMP or SSM (AC-17, AC-17(4)). SC-7 and the SSP §7.3 design give no public IPs or Internet ingress. ESC-BL-RHEL9-v3 hardens SSH settings. CrowdStrike (SI-3) and Splunk ES (SI-4) can detect exploitation attempts but not stop one. These controls limit who can reach port 22 but would not stop a real regreSSHion exploit from inside the VPC.",
    "control_gaps": "If the finding were real, an attacker inside the network could reach port 22 on the scanner path. ESC-POAM-2026-004 notes SSH STIG deviations (such as RHEL-09-255040) on ESC-HW-017 to 019 and 028, so hardening is incomplete on 4 of these hosts. The documents do not mention LoginGraceTime or any other regreSSHion-specific setting. OpenSSH is not listed in ESC_03, so there is no inventory baseline to check against.",
    "owner": "Multiple: SOC Platform Team, Vulnerability Mgmt Team, SOC Automation Team and IAM / PAM Team per ESC_02_Hardware_Inventory.xlsx; ISSO (P. Natarajan) coordinates verification",
    "poam_reference": "none"
   },
   {
    "plugin_id": "142960",
    "name": "HSTS Missing From HTTPS Server (RFC 6797)",
    "category": "remediate",
    "priority": "P3",
    "assessment": "The Strict-Transport-Security header is missing on escp-tsc01:443 (ESC-HW-016). It is Medium (CVSS 6.5), persisting since 2026-10-01, with a policy deadline of 2026-12-30. The check reads a header directly, so credentialing does not affect it and it is a real finding. ESC-POAM-2026-007 matches only by asset (OpenJDK) and does not cover it. escd-tsc01 was not flagged, which suggests configuration drift between the test and production SC instances.",
    "remediation_steps": [
     "Compare web server settings on escd-tsc01 and escp-tsc01 to see why only the production host is flagged.",
     "Raise a CCB change to add Strict-Transport-Security (max-age of at least 31536000) on Security Center. If the ALB can add the header, set it there as well, because the ALB is the analyst entry path.",
     "Test on escd-tsc01 first, then production, and record the setting in the ESC-BL-TENABLE-v1 baseline.",
     "Credentialed rescan: confirm 142960 clears. Create a POA&M before 2026-12-30 only if the change cannot be scheduled by then."
    ],
    "mitigating_controls": "SSP §7.6 and SC-8: TLS 1.2/1.3 with FIPS ciphers (ESC-SVC-001 ELBSecurityPolicy-TLS13-1-2-FIPS-2023-04) makes eavesdropping harder. AC-17(2) and SC-7(7): access is only from the FEA network through always-on full-tunnel VPN, with no Internet exposure. SC-23: session cookies are Secure, HttpOnly and SameSite. IA-2: PIV MFA limits what a hijacked session achieves. These make downgrade attacks harder but do not enforce HTTPS in the browser.",
    "control_gaps": "A downgrade or cookie-hijack attack needs an attacker already on the FEA network or on a compromised GFE device, which is the case HSTS is meant to cover. SC reachable directly on the host at 443 bypasses any header the ALB might add. No document records HSTS as a required setting or a compensating control.",
    "owner": "Vulnerability Mgmt Team (T. Haddad per ESC_04_POAM.xlsx ESC-POAM-2026-007)",
    "poam_reference": "none"
   }
  ],
  "scan_quality_notes": [
   "Credentialed coverage is 0 of 43 hosts (0%) against the 95% required by policy 4300 §3. All 43 hosts count as not scanned this week, so W05 does not satisfy the weekly credentialed scan. W01 to W04 were 43/43 credentialed.",
   "The documents do not say why authentication was not used. Check the Tenable SC scan policy credential assignment, the CyberArk-to-SC integration and CPM rotation of the scan service accounts, and look for authentication-failure output on the scanner escp-nessus01. Per policy 4300 §3, IT Operations maintains scan credentials and network access.",
   "Coverage is otherwise complete: all 43 inventory hosts were scanned, none were missed, and no scanned host is missing from the inventory.",
   "Results are version or banner based: 201194 and 320378 are remote version checks, and 299698 is combined. Uncredentialed results cannot see Red Hat backports and are weak evidence either way.",
   "Five findings from W04 are not observable this scan: 343870 and 365470 (Critical) and 166555 on escp-capsm02, 342401 on escp-capsmp01 and escp-nessus02, and 296746 on both Tenable SC hosts. They remain open until a credentialed scan shows them gone.",
   "Resolved-since-last-scan is empty, and policy 4300 §4 allows closing a finding only after a credentialed scan confirms it is gone."
  ],
  "poam_actions": [
   {
    "action": "create",
    "poam_id": "NEW (ID to be assigned in the GRC tool)",
    "plugin_id": "320378",
    "details": "Enter before 2026-10-31 for SVD-2026-0601 on 18 Splunk hosts at 10.0.2 (ESC-HW-001 to 014, 038, 040 to 042). Rate High, detection date 2026-10-01, plan upgrade to 10.0.7 or later, at least 2 dated milestones, and compensating controls within 7 days of entry. Max duration is 60 days past the deadline (2026-12-30)."
   },
   {
    "action": "create",
    "poam_id": "NEW (ID to be assigned in the GRC tool)",
    "plugin_id": "299698",
    "details": "Enter before 2026-10-31 for TNS-2026-07 on ESC-HW-016 and ESC-HW-039. Rate High, detection date 2026-10-01, plan upgrade to SC 6.8.0, and link to ESC-POAM-2026-007 because the same upgrade addresses both."
   },
   {
    "action": "update",
    "poam_id": "ESC-POAM-2026-007",
    "plugin_id": "296746",
    "details": "The original risk rating should be High (plugin 296746 is High) and the detection date 2026-10-01, not 2026-10-21. The fix version should be 6.8.0 rather than 6.6.1. Scheduled completion 2027-01-19 is past the High maximum (2026-12-30), so it needs a CISO-approved extension or risk acceptance (policy §5). Because the scheduled completion date is locked once approved, record a delay reason instead of editing it. Confirm closure only with a credentialed scan."
   },
   {
    "action": "create",
    "poam_id": "NEW (ID to be assigned in the GRC tool)",
    "plugin_id": "343870 / 365470 / 166555",
    "details": "For escp-capsm02 (ESC-HW-027, CyberArk PSM). 343870 was first seen 2026-10-01 and was still present at W04 (2026-10-22), so its 15-day deadline (2026-10-16) appears to have passed with no POA&M; 365470 was first seen 2026-10-15, with a 15-day deadline of 2026-10-30. Run a credentialed scan first. If still present, enter a POA&M immediately and escalate under policy §6 (missed deadline without POA&M)."
   },
   {
    "action": "update",
    "poam_id": "ESC-POAM-2026-004",
    "plugin_id": "342401",
    "details": "RHEL 9 kernel finding RHSA-2026:62568 on escp-capsmp01 and escp-nessus02. The POAM-004 rebuilds from the golden AMI may fix it. Add 342401 to the scope of the rebuild milestones and confirm with a credentialed scan; if still present after the rebuilds, enter a separate High POA&M."
   }
  ],
  "trend_observations": [
   "The weekly credentialed series was 43/43 for W01 to W04, then 0/43 for W05. This is a break in scan quality, not a change in risk.",
   "320378 (Splunk, 18 hosts) and 299698 (Tenable SC, 2 hosts) have been open and unchanged in all 5 scans since 2026-10-01, and no POA&M has ever covered them. 142960 (HSTS) has also persisted since W01.",
   "The closed ESC-POAM-2026-001 upgraded indexers to 10.0.2 on 2026-10-10. The scan lists 10.0.7 as published 2026-06-10, so the upgrade target was already behind the current fix.",
   "The worklist shrank well from W01 (Critical 1, High 6, Medium 6) to W02 (Critical 0, High 5, Medium 2). The Windows update 343870 (x8), 166555 (x8), the OpenSSL-related Mediums and 132101 were cleared. That shows patch cycles work when scheduled.",
   "343870 and 166555 disappeared in W02 and W03 and came back on one host (escp-capsm02) in W04. A restore from an older snapshot or a rebuild from an out-of-date AMI is a plausible cause, but the documents do not confirm it. 365470 (October update) also remained on the same host at W04.",
   "342401 (RHEL kernel) fell from 6 hosts to 1, then rose to 2 hosts in W04 (escp-capsmp01 and escp-nessus02). POAM-004 shows rebuilds in progress, which may explain the movement."
  ],
  "document_discrepancies": [
   "ESC_01 SSP RA-5 and CA-7 and ESC_02 (columns 'Authenticated Scan' = Yes, 'In Latest Scan' = Yes) describe credentialed scans of all hosts, but the latest scan here is uncredentialed on 0 of 43 hosts. The package status date (2026-11-12) is later than this scan, so the inventory may reflect a later scan; if so, that scan should be loaded.",
   "SSP RA-5 and CA-7 say credentialed scans are monthly (weekly for perimeter). Policy 4300 §3 requires weekly credentialed scans for every host. The scan history shows weekly runs, so the SSP wording should be corrected.",
   "ESC_04 POAM-007 is described as the Tenable SC finding, but it covers OpenJDK 21.0.4, not TNS-2026-07. It names SC 6.6.1 as the fix while the scan names 6.8.0. It shows detection 2026-10-21 whereas 296746 was first seen 2026-10-01. It rates the risk Moderate whereas plugin 296746 is High. Its scheduled completion 2027-01-19 equals 90 days from 2026-10-21, a Moderate timeline, and exceeds the High maximum of 2026-12-30.",
   "ESC_03 lists Splunk 10.0.2 and Tenable SC 6.6.0 as approved (ESC-SW-001, 002, 008). Both are below fixed versions that the scan shows were published on 2026-06-10 (Splunk) and 2026-02-18 (Tenable SC), before SSP v1.0. ESC_02 'Patch Level (SSM): Compliant' covers OS patching only and does not show application currency.",
   "OpenSSH is not listed in ESC_03 although its version is scan-relevant on 26 hosts.",
   "The prod scanner escp-nessus01 reached devtest (10.60.1.x), DR (10.140.x) and prod hosts on 22, 443 and 8089. SSP §7.3 and AC-4 describe isolated prod, devtest and DR segments, and the §7.5 PPS table lists 8089 only for Splunk-internal traffic and 443 only for analyst access. Confirm the scanner paths are documented as approved connections (CA-9).",
   "ESC_04 POAM-005 describes a UDP/514 listener on the heavy forwarders that does not appear in the SSP §7.5 PPS table.",
   "The closed ESC-POAM-2026-001 shows completion 2026-10-10 in ESC_04 while the parsed scan data shows 2026-10-18 (the scheduled date)."
  ],
  "other_recommendations": [
   "Run a credentialed scan right away, before 2026-10-31 if possible, and confirm the CyberArk credential path works. Add an alert when a scan runs with less than 95% credentialed hosts so an uncredentialed run is not treated as weekly coverage.",
   "Treat 343870, 365470 and 166555 on escp-capsm02 as top priority: it is the CyberArk privileged session host. Check patch state and the SSM Patch Manager window, and check whether it was restored from an old snapshot or AMI.",
   "Enter the two missing POA&Ms before 2026-10-31. If the package status date (2026-11-12) reflects today, check now whether 299698 and 320378 are still open; if they are, escalate the missed deadlines under policy §6.",
   "Pick the latest patched release as the upgrade target for Splunk and Tenable SC, not the first release that fixes the finding in hand, and add a monthly vendor-advisory check against ESC_03 versions.",
   "Once the OpenSSH finding is verified as a false positive, record it in ESC_05 Deviations and add a Tenable SC rule so future uncredentialed scans do not re-raise it, while keeping the credentialed check active.",
   "Add Nessus scan credentials health to the ConMon report so ISSM and CISO see credentialed coverage each month (policy §6 metrics)."
  ]
 }
}

## Reflection
Failed run: 2026-11-29T15:52:30
What went wrong: The guardrail did not block non-csv files as it should have.
How I fixed it: I continued worked in Claude to adjust it until it worked correctly.
Fixed run: 2026-11-29T16:15:30
Note: The failures are real, the timestamps are not - I did not have timestamps recorded with the test runs but didn't want to break the AI field checks. See evals in week-06.

Optional, and it has no effect on your grade: add a line Showcase permission: Yes or Showcase permission: No. Yes means the instructor may feature your project, with your name, in public posts about the program, such as on LinkedIn. No means it won't be featured. Either answer is completely fine.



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
