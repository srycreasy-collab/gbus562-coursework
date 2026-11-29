"""Shared synthetic data model for the ESC ATO package. ALL DATA IS FICTIONAL."""
import datetime as dt

BANNER = "SYNTHETIC – FOR TRAINING / DEMONSTRATION USE ONLY – NOT A REAL FEDERAL SYSTEM"
TODAY = dt.date(2026, 11, 12)

SYSTEM = {
    "name": "Enterprise System Cybersecurity",
    "acronym": "ESC",
    "uid": "FEA-OCIO-ESC-0427",
    "agency": "Federal Example Agency (FEA)",
    "component": "Office of the Chief Information Officer (OCIO), Cybersecurity Operations Division (CSOD)",
    "version": "1.0",
    "status": "Operational (Initial ATO request)",
    "type": "Major Application / General Support System hybrid hosted on IaaS",
    "cloud": "AWS GovCloud (US) – FedRAMP High P-ATO (leveraged); primary us-gov-west-1, DR us-gov-east-1",
    "fips199": {"C": "Moderate", "I": "Moderate", "A": "Moderate", "Overall": "Moderate"},
    "baseline": "NIST SP 800-53 Rev. 5 Moderate (SP 800-53B), tailored",
    "eauth": "IAL2 / AAL2 / FAL2 (privileged users AAL3 via PIV)",
    "users": "≈ 180 internal users (SOC analysts, engineers, administrators, ISSOs); ≈ 38,000 monitored endpoints",
}

CONTACTS = [
    ("Authorizing Official (AO)", "Dr. Miriam Castellano", "Chief Information Officer, FEA", "miriam.castellano@fea.example.gov", "(555) 010-1100"),
    ("System Owner (SO)", "Raymond Okafor", "Director, Cybersecurity Operations Division", "raymond.okafor@fea.example.gov", "(555) 010-1210"),
    ("Chief Information Security Officer (CISO)", "Helen Takahashi", "CISO, FEA OCIO", "helen.takahashi@fea.example.gov", "(555) 010-1150"),
    ("Information System Security Manager (ISSM)", "Daniel Brightwater", "ISSM, CSOD", "daniel.brightwater@fea.example.gov", "(555) 010-1233"),
    ("Information System Security Officer (ISSO)", "Priya Natarajan", "ISSO, ESC", "priya.natarajan@fea.example.gov", "(555) 010-1247"),
    ("Alternate ISSO", "Marcus Lindqvist", "Senior Security Engineer, ESC", "marcus.lindqvist@fea.example.gov", "(555) 010-1248"),
    ("Technical Lead / Cloud Architect", "Sofia Restrepo", "ESC Cloud Platform Lead", "sofia.restrepo@fea.example.gov", "(555) 010-1260"),
    ("Senior Agency Official for Privacy (SAOP)", "Gerald Achebe", "Chief Privacy Officer, FEA", "gerald.achebe@fea.example.gov", "(555) 010-1105"),
    ("Independent Assessor (SCA)", "Northwind Assurance Group (3PAO-style assessor)", "Lead Assessor: Carla Mendes", "carla.mendes@northwind-assure.example.com", "(555) 010-2400"),
]

INFO_TYPES = [
    ("C.3.5.8", "System and Network Monitoring", "Moderate", "Moderate", "Low", "Moderate",
     "Availability raised to Moderate: loss of SOC monitoring for >24h would seriously impair agency incident detection (OMB M-21-31 logging obligations)."),
    ("C.3.5.5", "Information Security", "Low", "Moderate", "Low", "Moderate",
     "Confidentiality and Availability raised to Moderate: ESC holds vulnerability data and detection logic that would materially aid an adversary."),
    ("C.2.8.12", "Personal Identity and Authentication", "Moderate", "Moderate", "Moderate", None,
     "Audit records contain user identifiers, source IPs and authentication events (PII – moderate impact)."),
    ("C.3.5.6", "Record Retention", "Low", "Low", "Low", None, "Log retention per NARA GRS 3.2 and OMB M-21-31."),
    ("C.3.5.4", "IT Infrastructure Maintenance", "Low", "Low", "Low", None, "Configuration and patch data for monitored assets."),
]

# --------------------------------------------------------------------------------------------
# Network / cloud architecture
# --------------------------------------------------------------------------------------------
ACCOUNTS = [
    ("esc-org-mgmt", "1111-2222-0001", "AWS Organizations management, IAM Identity Center, SCPs, Control Tower"),
    ("esc-log-archive", "1111-2222-0002", "Immutable CloudTrail/Config/VPC Flow Log archive (S3 Object Lock, compliance mode)"),
    ("esc-security", "1111-2222-0003", "Delegated admin: GuardDuty, Security Hub, Inspector, Macie, Detective, IAM Access Analyzer"),
    ("esc-network", "1111-2222-0004", "Transit Gateway, Inspection VPC (Palo Alto VM-Series + GWLB), Direct Connect, Route 53 Resolver"),
    ("esc-prod", "1111-2222-0005", "Production workloads: Splunk, Tenable, CyberArk, SOAR, ESC Portal (EKS), RDS"),
    ("esc-shared-svcs", "1111-2222-0006", "AWS Managed Microsoft AD, Panorama, SSM, image pipeline, artifact repository"),
    ("esc-devtest", "1111-2222-0007", "Non-production integration/test environment (no production data)"),
    ("esc-dr", "1111-2222-0008", "us-gov-east-1 warm-standby DR environment"),
]

VPCS = [
    ("vpc-inspection", "esc-network", "us-gov-west-1", "10.10.0.0/22", "Centralized ingress/egress inspection: GWLB endpoints, Palo Alto VM-Series, NAT GW"),
    ("vpc-prod-sec", "esc-prod", "us-gov-west-1", "10.40.0.0/16", "Primary ESC workload VPC (3 AZs: 2a, 2b, 2c)"),
    ("vpc-shared", "esc-shared-svcs", "us-gov-west-1", "10.20.0.0/20", "Directory, management, Panorama, SSM endpoints"),
    ("vpc-devtest", "esc-devtest", "us-gov-west-1", "10.60.0.0/18", "Development / test"),
    ("vpc-dr-sec", "esc-dr", "us-gov-east-1", "10.140.0.0/16", "DR warm-standby workload VPC"),
]

SUBNETS = [
    ("vpc-prod-sec", "snet-mgmt-2a / 2b / 2c", "10.40.0.0/24, 10.40.1.0/24, 10.40.2.0/24", "Management: CyberArk PSM, bastion-less SSM access, Splunk management tier"),
    ("vpc-prod-sec", "snet-app-2a / 2b / 2c", "10.40.10.0/23, 10.40.12.0/23, 10.40.14.0/23", "Application: Splunk SH/IDX, Tenable, SOAR, EKS worker nodes"),
    ("vpc-prod-sec", "snet-data-2a / 2b / 2c", "10.40.20.0/24, 10.40.21.0/24, 10.40.22.0/24", "Data: RDS PostgreSQL, CyberArk Vault, ElastiCache"),
    ("vpc-prod-sec", "snet-endpoints-2a / 2b / 2c", "10.40.30.0/24, 10.40.31.0/24, 10.40.32.0/24", "Interface VPC endpoints (FIPS): S3, KMS, STS, SSM, Logs, ECR"),
    ("vpc-prod-sec", "snet-tgw-2a / 2b / 2c", "10.40.250.0/28, .16/28, .32/28", "Transit Gateway attachments"),
    ("vpc-inspection", "snet-gwlbe / fw-data / fw-mgmt / nat", "10.10.0.0/22 (carved /26s)", "GWLB endpoints, VM-Series dataplane & mgmt, NAT gateways"),
]

PPS = [  # Ports, protocols, services
    ("443", "TCP", "HTTPS (TLS 1.2/1.3, FIPS ciphers)", "Analyst access to Splunk Web, ESC Portal, Tenable SC, PVWA, SOAR", "Agency analyst network → internal ALB", "Inbound"),
    ("8089", "TCP", "Splunk management (TLS)", "Splunk SH ↔ indexer / cluster manager / deployment server", "snet-app ↔ snet-mgmt", "Internal"),
    ("9997", "TCP", "Splunk forwarding (TLS, mutual cert auth)", "Universal/heavy forwarders → indexers", "Agency enclaves (via DX/TGW) → snet-app", "Inbound"),
    ("8080 / 9887", "TCP", "Splunk indexer replication (TLS)", "Indexer cluster bucket replication", "snet-app (intra)", "Internal"),
    ("6514", "TCP", "Syslog over TLS", "Network devices / appliances → heavy forwarders", "Agency network → snet-app", "Inbound"),
    ("8834", "TCP", "Nessus scanner management (TLS)", "Tenable SC → Nessus scanners", "snet-app (intra)", "Internal"),
    ("22", "TCP", "SSH (FIPS mode)", "Credentialed Linux scans; admin via CyberArk PSM for SSH only", "Nessus / PSMP → targets", "Outbound / Internal"),
    ("5985-5986", "TCP", "WinRM (HTTPS 5986 only in prod)", "Credentialed Windows scans", "Nessus → Windows targets", "Outbound"),
    ("3389", "TCP", "RDP (TLS/NLA)", "Privileged sessions brokered only through CyberArk PSM", "PSM → Windows hosts", "Internal"),
    ("1858", "TCP", "CyberArk Vault protocol (AES-256)", "PVWA/CPM/PSM → Vault", "snet-mgmt → snet-data", "Internal"),
    ("5432", "TCP", "PostgreSQL (TLS required)", "ESC Portal / SOAR → RDS", "snet-app → snet-data", "Internal"),
    ("636", "TCP", "LDAPS", "Directory lookups to AWS Managed Microsoft AD", "All tiers → vpc-shared", "Internal"),
    ("88 / 464", "TCP/UDP", "Kerberos", "Domain authentication", "All Windows tiers → vpc-shared", "Internal"),
    ("53", "TCP/UDP", "DNS (Route 53 Resolver, DNSSEC validation)", "Name resolution", "All → Resolver endpoints", "Internal"),
    ("123", "UDP", "NTP (Amazon Time Sync 169.254.169.123)", "Time synchronization", "All instances", "Internal"),
    ("443", "TCP", "HTTPS egress (FQDN-filtered by Palo Alto)", "CrowdStrike GovCloud, Tenable feed, Splunkbase, AWS FIPS endpoints", "vpc-inspection NAT → Internet", "Outbound"),
    ("3978 / 28443", "TCP", "Palo Alto Panorama management (TLS)", "VM-Series ↔ Panorama", "vpc-inspection ↔ vpc-shared", "Internal"),
]

INTERCONNECTIONS = [
    ("FEA Enterprise Network (TIC 3.0 Access Point)", "FEA-OCIO-ENT-0001", "AWS Direct Connect (2×10 Gbps, MACsec) + IPsec VPN backup", "Bidirectional", "Log ingestion from agency enclaves; analyst access", "ISA/MOU-ESC-001 (signed 2026-06-30)"),
    ("CrowdStrike Falcon (GovCloud) – SaaS", "FedRAMP High authorized SaaS", "TLS 1.2+ outbound from sensors/Event Streams API", "Bidirectional", "EDR telemetry, detections, RTR, Event Streams to Splunk", "Leveraged authorization; agency ATO letter on file"),
    ("ServiceNow ITSM / SecOps (agency tenant)", "FEA-OCIO-ITSM-0012", "TLS 1.2 REST API (OAuth 2.0 client credentials)", "Bidirectional", "Incident & vulnerability ticketing from SOAR", "ISA-ESC-004 (signed 2026-07-15)"),
    ("CISA CDM Dashboard (Agency instance)", "CISA CDM", "TLS 1.2 via CDM integrator data feed", "Outbound", "Asset & vulnerability summary data", "CDM MOA (agency-level)"),
    ("CISA Automated Indicator Sharing (AIS)", "CISA AIS", "STIX/TAXII 2.1 over TLS", "Inbound", "Threat indicators into Splunk ES threat intel framework", "AIS Terms of Use (agency-level)"),
    ("FEA Identity Services (Entra ID / PIV CMS)", "FEA-OCIO-IAM-0003", "SAML 2.0 / OIDC over TLS", "Bidirectional", "Federated SSO with PIV-backed MFA", "ISA-ESC-002 (signed 2026-06-30)"),
]

USER_ROLES = [
    ("SOC Analyst (Tier 1–3)", "Internal", "Non-privileged", "Splunk ES (ess_analyst), SOAR (analyst), ESC Portal (read)", "Moderate Risk (Tier 2)", "≈ 95"),
    ("Threat Hunter / IR Lead", "Internal", "Non-privileged + RTR", "Splunk ES, CrowdStrike Falcon RTR (responder), SOAR playbook execution", "Moderate Risk (Tier 2)", "≈ 18"),
    ("Vulnerability Management Analyst", "Internal", "Non-privileged", "Tenable SC (security analyst), ESC Portal", "Moderate Risk (Tier 2)", "≈ 14"),
    ("Security Engineer / Content Developer", "Internal", "Privileged (application)", "Splunk power/admin on dev; prod changes via CCB pipeline", "High Risk (Tier 4)", "≈ 16"),
    ("Platform / Cloud Administrator", "Internal", "Privileged (OS/cloud)", "AWS IAM Identity Center permission sets via CyberArk; SSM; EKS", "High Risk (Tier 4)", "≈ 9"),
    ("CyberArk Vault Administrator", "Internal", "Privileged (break-glass)", "Vault admin; dual control enforced", "High Risk (Tier 4)", "3"),
    ("ISSO / Auditor", "Internal", "Read-only privileged audit", "Security Hub, Splunk audit index, AWS Config (read)", "High Risk (Tier 4)", "≈ 6"),
    ("Agency Component ISSOs (consumers)", "Internal", "Non-privileged", "ESC Portal – component-scoped dashboards (RBAC by org unit)", "Moderate Risk (Tier 2)", "≈ 20"),
    ("Service accounts (non-person entities)", "NPE", "Varies", "Scan credentials, API integrations – vaulted, rotated by CPM", "N/A", "≈ 64"),
]

# --------------------------------------------------------------------------------------------
# Hardware (virtual) inventory
# --------------------------------------------------------------------------------------------
# columns: id, hostname, function, instance type, os, az, ip, account, baseline, auth_scan, sw, owner
_HW = []

def _add(n, host, func, itype, os, az, ip, acct, baseline, sw, owner, cat="Server (EC2)", public="No"):
    _HW.append(dict(uid=f"ESC-HW-{n:03d}", host=host, func=func, itype=itype, os=os, az=az, ip=ip,
                    acct=acct, baseline=baseline, sw=sw, owner=owner, cat=cat, public=public))

RHEL = "Red Hat Enterprise Linux 9.6 (FIPS mode)"
WIN = "Windows Server 2022 Datacenter (21H2, FIPS GPO)"
AL = "Amazon Linux 2023.9 (FIPS mode)"
STIG_R = "DISA RHEL 9 STIG V2R5 (ESC-BL-RHEL9-v3)"
STIG_W = "DISA Win Server 2022 STIG V2R4 (ESC-BL-WS22-v2)"
CIS_AL = "CIS Amazon Linux 2023 L2 v1.0 (ESC-BL-AL2023-v1)"
n = 1
for i, az in enumerate(["2a", "2b", "2c"], 1):
    _add(n, f"escp-splk-sh0{i}", "Splunk search head cluster member", "m6i.4xlarge", RHEL, f"us-gov-west-{az[0]}{az[1]}".replace("west-2", "west-1"), f"10.40.{10+2*(i-1)}.{21}", "esc-prod", STIG_R, "Splunk Enterprise 10.0.2", "SOC Platform Team"); n += 1
_add(n, "escp-splk-es01", "Splunk Enterprise Security dedicated search head", "m6i.8xlarge", RHEL, "us-gov-west-1a", "10.40.10.25", "esc-prod", STIG_R, "Splunk Enterprise 10.0.2; Splunk ES 8.1.1", "SOC Platform Team"); n += 1
for i in range(1, 7):
    az = ["a", "b", "c"][(i - 1) % 3]
    _add(n, f"escp-splk-idx0{i}", "Splunk indexer (cluster peer, SmartStore to S3)", "i4i.4xlarge", RHEL, f"us-gov-west-1{az}", f"10.40.{10+2*((i-1)%3)}.{40+i}", "esc-prod", STIG_R, "Splunk Enterprise 10.0.2", "SOC Platform Team"); n += 1
_add(n, "escp-splk-cm01", "Splunk indexer cluster manager", "m6i.xlarge", RHEL, "us-gov-west-1a", "10.40.0.30", "esc-prod", STIG_R, "Splunk Enterprise 10.0.2", "SOC Platform Team"); n += 1
_add(n, "escp-splk-dep01", "Splunk SHC deployer / deployment server / license manager", "m6i.xlarge", RHEL, "us-gov-west-1b", "10.40.1.31", "esc-prod", STIG_R, "Splunk Enterprise 10.0.2", "SOC Platform Team"); n += 1
for i in (1, 2):
    _add(n, f"escp-splk-hf0{i}", "Splunk heavy forwarder (syslog-ng TLS, HEC, API inputs)", "c6i.2xlarge", RHEL, f"us-gov-west-1{'ab'[i-1]}", f"10.40.{10+2*(i-1)}.{60+i}", "esc-prod", STIG_R, "Splunk Enterprise 10.0.2; syslog-ng 4.8", "SOC Platform Team"); n += 1
_add(n, "escp-soar01", "Splunk SOAR (On-prem) orchestration server", "m6i.2xlarge", RHEL, "us-gov-west-1a", "10.40.10.70", "esc-prod", STIG_R, "Splunk SOAR 6.4.1", "SOC Automation Team"); n += 1
_add(n, "escp-tsc01", "Tenable Security Center (vulnerability management console)", "m6i.2xlarge", RHEL, "us-gov-west-1a", "10.40.10.80", "esc-prod", STIG_R, "Tenable Security Center 6.6.0", "Vulnerability Mgmt Team"); n += 1
for i, az in enumerate("abc", 1):
    _add(n, f"escp-nessus0{i}", "Nessus scanner (managed by Tenable SC)", "c6i.xlarge", RHEL, f"us-gov-west-1{az}", f"10.40.{10+2*(i-1)}.{81+i}", "esc-prod", STIG_R, "Nessus Professional/Managed Scanner 10.9.3", "Vulnerability Mgmt Team"); n += 1
_add(n, "escp-nnm01", "Tenable Nessus Network Monitor (passive, GWLB mirror)", "c6i.2xlarge", RHEL, "us-gov-west-1b", "10.40.12.85", "esc-prod", STIG_R, "Nessus Network Monitor 6.5.1", "Vulnerability Mgmt Team"); n += 1
_add(n, "escp-cavault01", "CyberArk Digital Vault (primary)", "m6i.xlarge", WIN, "us-gov-west-1a", "10.40.20.10", "esc-prod", "CyberArk Vault hardening + STIG_W (ESC-BL-VAULT-v1)", "CyberArk PAS Vault 14.6", "IAM / PAM Team"); n += 1
for i in (1, 2):
    _add(n, f"escp-capvwa0{i}", "CyberArk Password Vault Web Access", "m6i.large", WIN, f"us-gov-west-1{'ab'[i-1]}", f"10.40.{i-1}.{40+i}", "esc-prod", STIG_W, "CyberArk PVWA 14.6; IIS 10", "IAM / PAM Team"); n += 1
for i in (1, 2):
    _add(n, f"escp-cacpm0{i}", "CyberArk Central Policy Manager", "m6i.large", WIN, f"us-gov-west-1{'ab'[i-1]}", f"10.40.{i-1}.{50+i}", "esc-prod", STIG_W, "CyberArk CPM 14.6", "IAM / PAM Team"); n += 1
for i in (1, 2):
    _add(n, f"escp-capsm0{i}", "CyberArk Privileged Session Manager (RDP)", "m6i.xlarge", WIN, f"us-gov-west-1{'ab'[i-1]}", f"10.40.{i-1}.{60+i}", "esc-prod", STIG_W, "CyberArk PSM 14.6; RD Session Host", "IAM / PAM Team"); n += 1
_add(n, "escp-capsmp01", "CyberArk PSM for SSH", "m6i.large", RHEL, "us-gov-west-1c", "10.40.2.65", "esc-prod", STIG_R, "CyberArk PSMP 14.6", "IAM / PAM Team"); n += 1
for i, az in enumerate("abc", 1):
    _add(n, f"escp-eks-wn0{i}", "EKS worker node – ESC Portal & integration microservices", "m6i.2xlarge", "Amazon EKS-optimized AL2023 (FIPS) – EKS 1.33", f"us-gov-west-1{az}", f"10.40.{10+2*(i-1)}.{100+i}", "esc-prod", CIS_AL, "containerd 2.0; ESC Portal 2.3", "ESC Dev Team", cat="Server (EC2 / EKS node)"); n += 1
for i, az in enumerate("ab", 1):
    _add(n, f"escn-pafw0{i}", "Palo Alto VM-Series NGFW (GWLB inspection)", "c6in.2xlarge", "PAN-OS 11.2.7-h1 (FIPS-CC mode)", f"us-gov-west-1{az}", f"10.10.0.{70+i}", "esc-network", "ESC-BL-PANOS-v2 (DISA PAN NDM/ALG STIG)", "Palo Alto VM-Series VM-300 BYOL", "Network Security Team", cat="Network Appliance (virtual)"); n += 1
for i, az in enumerate("ab", 3):
    _add(n, f"escn-pafw0{i}", "Palo Alto VM-Series NGFW (GWLB inspection)", "c6in.2xlarge", "PAN-OS 11.2.7-h1 (FIPS-CC mode)", f"us-gov-west-1{az}", f"10.10.1.{70+i}", "esc-network", "ESC-BL-PANOS-v2 (DISA PAN NDM/ALG STIG)", "Palo Alto VM-Series VM-300 BYOL", "Network Security Team", cat="Network Appliance (virtual)"); n += 1
_add(n, "escs-panorama01", "Palo Alto Panorama (management)", "m6i.4xlarge", "Panorama 11.2.7 (FIPS-CC mode)", "us-gov-west-1a", "10.20.1.15", "esc-shared-svcs", "ESC-BL-PANOS-v2", "Panorama 11.2.7", "Network Security Team", cat="Network Appliance (virtual)"); n += 1
_add(n, "escs-imgbld01", "EC2 Image Builder golden AMI pipeline runner", "c6i.large", AL, "us-gov-west-1b", "10.20.2.20", "esc-shared-svcs", CIS_AL, "EC2 Image Builder; Packer 1.12", "Cloud Platform Team"); n += 1
_add(n, "escd-splk-aio01", "Splunk dev/test all-in-one (content development)", "m6i.2xlarge", RHEL, "us-gov-west-1a", "10.60.1.10", "esc-devtest", STIG_R, "Splunk Enterprise 10.0.2; ES 8.1.1", "SOC Platform Team"); n += 1
_add(n, "escd-tsc01", "Tenable SC test instance", "m6i.large", RHEL, "us-gov-west-1a", "10.60.1.20", "esc-devtest", STIG_R, "Tenable Security Center 6.6.0", "Vulnerability Mgmt Team"); n += 1
for i in (1, 2):
    _add(n, f"escr-splk-idx0{i}", "DR Splunk indexer (warm standby, SmartStore replica)", "i4i.2xlarge", RHEL, f"us-gov-east-1{'ab'[i-1]}", f"10.140.10.{40+i}", "esc-dr", STIG_R, "Splunk Enterprise 10.0.2", "SOC Platform Team"); n += 1
_add(n, "escr-splk-sh01", "DR Splunk ES search head (warm standby)", "m6i.4xlarge", RHEL, "us-gov-east-1a", "10.140.10.21", "esc-dr", STIG_R, "Splunk Enterprise 10.0.2; ES 8.1.1", "SOC Platform Team"); n += 1
_add(n, "escr-cavault02", "CyberArk DR Vault (replicated)", "m6i.xlarge", WIN, "us-gov-east-1b", "10.140.20.10", "esc-dr", "ESC-BL-VAULT-v1", "CyberArk PAS Vault 14.6", "IAM / PAM Team"); n += 1
HW_COUNT_EC2 = n - 1

MANAGED = [  # managed AWS services / non-EC2 components
    ("ESC-SVC-001", "esc-prod-alb-int", "Internal Application Load Balancer (TLS 1.2+ FIPS policy ELBSecurityPolicy-TLS13-1-2-FIPS-2023-04)", "Elastic Load Balancing", "esc-prod", "us-gov-west-1 (3 AZ)"),
    ("ESC-SVC-002", "esc-portal-db", "Amazon RDS for PostgreSQL 16.6 Multi-AZ, db.r6g.xlarge, KMS CMK encrypted", "Amazon RDS", "esc-prod", "us-gov-west-1a/1b"),
    ("ESC-SVC-003", "esc-eks-prod", "Amazon EKS 1.33 control plane (private endpoint only, envelope encryption of secrets)", "Amazon EKS", "esc-prod", "us-gov-west-1"),
    ("ESC-SVC-004", "esc-splk-smartstore-*", "S3 buckets – Splunk SmartStore warm/cold (SSE-KMS, versioning, Block Public Access)", "Amazon S3", "esc-prod", "us-gov-west-1 (CRR to us-gov-east-1)"),
    ("ESC-SVC-005", "esc-log-archive-*", "S3 log archive – CloudTrail, Config, VPC Flow, ALB logs (Object Lock compliance, 1-yr hot / 2.5-yr Glacier)", "Amazon S3 / Glacier", "esc-log-archive", "us-gov-west-1"),
    ("ESC-SVC-006", "esc-kms-cmk-*", "AWS KMS customer-managed keys (FIPS 140-3 L3 HSMs), annual automatic rotation", "AWS KMS", "all", "both regions"),
    ("ESC-SVC-007", "esc-tgw-west", "AWS Transit Gateway (hub), appliance mode on inspection attachment", "AWS Transit Gateway", "esc-network", "us-gov-west-1"),
    ("ESC-SVC-008", "esc-gwlb-insp", "Gateway Load Balancer fronting VM-Series", "Elastic Load Balancing (GWLB)", "esc-network", "us-gov-west-1a/1b"),
    ("ESC-SVC-009", "esc-dx-01/02", "AWS Direct Connect – 2× 10 Gbps dedicated, MACsec, diverse locations", "AWS Direct Connect", "esc-network", "us-gov-west-1"),
    ("ESC-SVC-010", "esc-mad", "AWS Managed Microsoft AD (Enterprise edition) – esc.fea.example.gov", "AWS Directory Service", "esc-shared-svcs", "us-gov-west-1a/1b"),
    ("ESC-SVC-011", "esc-guardduty", "Amazon GuardDuty (all accounts, S3/EKS/RDS/Malware Protection)", "Amazon GuardDuty", "esc-security", "both regions"),
    ("ESC-SVC-012", "esc-securityhub", "AWS Security Hub CSPM – NIST SP 800-53 Rev 5 standard, FSBP", "AWS Security Hub", "esc-security", "both regions"),
    ("ESC-SVC-013", "esc-config", "AWS Config – org conformance pack 'Operational Best Practices for NIST 800-53 Rev 5'", "AWS Config", "esc-security", "both regions"),
    ("ESC-SVC-014", "esc-org-trail", "AWS CloudTrail – organization trail, log file validation, KMS", "AWS CloudTrail", "esc-org-mgmt", "both regions"),
    ("ESC-SVC-015", "esc-inspector", "Amazon Inspector (EC2, ECR, Lambda)", "Amazon Inspector", "esc-security", "both regions"),
    ("ESC-SVC-016", "esc-waf-int", "AWS WAF on internal ALB (AWS managed rule groups + custom)", "AWS WAF", "esc-prod", "us-gov-west-1"),
    ("ESC-SVC-017", "esc-backup-vault", "AWS Backup vault (Vault Lock, cross-region copy to us-gov-east-1)", "AWS Backup", "esc-prod", "both regions"),
    ("ESC-SVC-018", "esc-ecr", "Amazon ECR private registry (scan on push, immutable tags)", "Amazon ECR", "esc-shared-svcs", "us-gov-west-1"),
    ("ESC-SVC-019", "esc-r53-resolver", "Route 53 Resolver inbound/outbound endpoints, DNS Firewall, DNSSEC validation", "Amazon Route 53", "esc-network", "us-gov-west-1"),
    ("ESC-SVC-020", "esc-secrets", "AWS Secrets Manager (application secrets, 90-day rotation)", "AWS Secrets Manager", "esc-prod", "us-gov-west-1"),
    ("ESC-SVC-021", "esc-ssm", "AWS Systems Manager – Session Manager, Patch Manager, Inventory, State Manager", "AWS Systems Manager", "all", "both regions"),
    ("ESC-SVC-022", "esc-yubikey-hsm", "Hardware: FIPS 140-validated YubiKey 5 FIPS tokens for break-glass root accounts (qty 6, safe-stored)", "Physical authenticator", "esc-org-mgmt", "FEA HQ SCIF safe, Room 4B-112"),
]

def hardware():
    return _HW

# --------------------------------------------------------------------------------------------
# Software inventory
# --------------------------------------------------------------------------------------------
# (id, vendor, product, version, category, function, license, deployed, fips, eol, approval, cots_monitor)
SOFTWARE = [
    ("Splunk LLC (Cisco)", "Splunk Enterprise", "10.0.2", "SIEM platform", "Log collection, indexing, search, correlation", "Ingest license 3 TB/day (term)", "SH, IDX, CM, deployer, HF", "Yes – FIPS mode (SPLUNK_FIPS=1)", "2027-07-28", True),
    ("Splunk LLC (Cisco)", "Splunk Enterprise Security (ES)", "8.1.1", "SIEM / UEBA", "Correlation searches, risk-based alerting, notable events, threat intel", "Premium app (term)", "escp-splk-es01, DR SH", "Inherits Splunk FIPS mode", "2027-09-30", True),
    ("Splunk LLC (Cisco)", "Splunk SOAR (On-premises)", "6.4.1", "SOAR", "Automated playbooks: enrichment, containment, ticketing", "Term – 25 users", "escp-soar01", "Yes – RHEL FIPS provider", "2027-04-30", True),
    ("Splunk LLC (Cisco)", "Splunk Universal Forwarder", "10.0.2", "Log agent", "Forwards OS/app logs from ESC and agency endpoints", "Included", "All ESC hosts + ~38k agency endpoints", "Yes – FIPS mode", "2027-07-28", False),
    ("CrowdStrike, Inc.", "CrowdStrike Falcon Insight XDR (sensor)", "7.27.19907 (N-1 policy)", "EDR / NGAV", "Endpoint detection & response, NGAV, device control, FIM", "Subscription – 40,000 endpoints", "All ESC hosts + agency endpoints", "Yes – FIPS-validated crypto module in sensor", "SaaS (continuous)", True),
    ("CrowdStrike, Inc.", "Falcon Spotlight / Discover / Identity Protection (modules)", "SaaS", "Exposure & identity threat detection", "Agentless vuln assessment, asset discovery, AD threat detection", "Subscription", "SaaS (Falcon GovCloud)", "Vendor FedRAMP High", "SaaS (continuous)", True),
    ("CrowdStrike, Inc.", "Falcon SIEM Connector / Event Streams Add-on for Splunk", "4.2.0", "Integration", "Streams Falcon detections into Splunk", "Included", "escp-splk-hf01/02", "TLS 1.2 FIPS ciphers", "SaaS", False),
    ("Tenable, Inc.", "Tenable Security Center", "6.6.0", "Vulnerability management", "Scan orchestration, ARC/assurance reports, CDM feeds", "Perpetual + maintenance, 45,000 IPs", "escp-tsc01, escd-tsc01", "Yes – FIPS mode (OpenSSL 3 FIPS provider)", "2027-12-31", True),
    ("Tenable, Inc.", "Nessus Managed Scanner", "10.9.3", "Vulnerability scanner", "Credentialed/non-credentialed and compliance (STIG/CIS) scanning", "Included with SC", "escp-nessus01-03", "Yes – FIPS mode", "2027-12-31", True),
    ("Tenable, Inc.", "Nessus Network Monitor", "6.5.1", "Passive network monitoring", "Passive asset/vulnerability discovery from GWLB traffic mirror", "Included with SC", "escp-nnm01", "Yes – FIPS mode", "2027-06-30", True),
    ("Palo Alto Networks", "PAN-OS (VM-Series VM-300)", "11.2.7-h1", "NGFW / IDS/IPS", "Ingress/egress inspection, App-ID, Threat Prevention, URL/DNS Security, decryption", "BYOL – 4 units + Threat/URL/DNS/WildFire subs", "escn-pafw01-04", "Yes – FIPS-CC mode", "2027-11-01", True),
    ("Palo Alto Networks", "Panorama", "11.2.7", "Firewall management", "Centralized policy, log collection, forwarding to Splunk", "1 VM + log collector", "escs-panorama01", "Yes – FIPS-CC mode", "2027-11-01", False),
    ("CyberArk Software", "CyberArk Privileged Access Manager – Self-Hosted (Vault, PVWA, CPM, PSM, PSMP)", "14.6", "PAM", "Credential vaulting/rotation, session isolation & recording, dual control", "Perpetual + maintenance – 60 privileged users", "escp-ca*", "Yes – FIPS 140 mode", "2028-03-31", True),
    ("Wiz, Inc.", "Wiz for Gov (CNAPP)", "SaaS", "Cloud security posture / CNAPP", "Agentless CSPM, CWPP, IaC scanning, attack-path analysis across ESC accounts", "Subscription – workload based", "SaaS (read-only cross-account IAM role)", "Vendor FedRAMP authorized", "SaaS (continuous)", True),
    ("Red Hat", "Red Hat Enterprise Linux", "9.6", "Operating system", "Server OS", "Subscription (Cloud Access BYOS)", "Linux EC2 hosts", "Yes – FIPS mode enabled at install", "2032-05-31", False),
    ("Microsoft", "Windows Server 2022 Datacenter", "21H2 (OS build 20348.x)", "Operating system", "Server OS (CyberArk components)", "License-included AMI", "CyberArk hosts", "Yes – FIPS GPO", "2031-10-14", False),
    ("Amazon Web Services", "Amazon Linux 2023 / EKS-optimized AMI", "2023.9", "Operating system", "EKS node & build host OS", "Included", "EKS nodes, image builder", "Yes – FIPS mode", "2029-06-30", False),
    ("Amazon Web Services", "Amazon SSM Agent", "3.3.x (auto-update)", "Management agent", "Session Manager, Patch Manager, Inventory", "Included", "All EC2", "Uses FIPS endpoints", "Continuous", False),
    ("Amazon Web Services", "Amazon CloudWatch Agent", "1.300x", "Monitoring agent", "OS metrics and logs to CloudWatch", "Included", "All EC2", "Uses FIPS endpoints", "Continuous", False),
    ("Amazon Web Services", "Amazon Inspector / SSM Inventory plugin", "Managed", "Vulnerability scanning", "Agent-based CVE detection for EC2/ECR", "Pay-as-you-go", "All EC2, ECR", "AWS FedRAMP High", "Continuous", False),
    ("Kubernetes / AWS", "Amazon EKS (Kubernetes)", "1.33", "Container orchestration", "Hosts ESC Portal and integration services", "Included", "esc-eks-prod", "FIPS endpoints; Bottlerocket/AL2023 FIPS", "2026-07-29 (std) / 2027-07-29 (ext)", False),
    ("PostgreSQL Global Dev Group / AWS", "Amazon RDS for PostgreSQL", "16.6", "Database", "ESC Portal & SOAR metadata store", "Included", "esc-portal-db", "TLS + KMS at rest", "2029-02-28", False),
    ("FEA OCIO (in-house)", "ESC Portal (custom web app – React/FastAPI)", "2.3.0", "Custom application", "Component-scoped risk dashboards, POA&M/CDM views, metrics", "Government-owned", "esc-eks-prod", "Python cryptography w/ OpenSSL 3 FIPS provider", "N/A", False),
    ("Balabit / One Identity", "syslog-ng Open Source Edition", "4.8.1", "Log collection", "TLS syslog receiver on heavy forwarders", "Open source (GPL/LGPL)", "escp-splk-hf01/02", "OpenSSL FIPS provider", "Community", False),
    ("OpenSSL Project / Red Hat", "OpenSSL (RHEL FIPS provider)", "3.0.7-x (RHEL 9 validated)", "Cryptographic library", "TLS & crypto services", "Included", "All RHEL hosts", "FIPS 140-3 validated module (RHEL 9)", "With RHEL 9", False),
    ("Microsoft", "Microsoft Edge (PSM connection component)", "142.x (Extended Stable)", "Browser", "Web-based privileged sessions via PSM", "Included", "escp-capsm01/02", "Windows CNG FIPS", "Continuous", False),
    ("HashiCorp (IBM)", "Terraform", "1.12.x", "Infrastructure as Code", "Provisioning of all ESC AWS resources via pipeline", "Business Source License (internal use)", "Build pipeline (CodeBuild)", "N/A (build-time)", "Continuous", False),
    ("HashiCorp (IBM)", "Packer", "1.12.x", "Image build", "Golden AMI creation (STIG-hardened)", "BSL", "escs-imgbld01", "N/A (build-time)", "Continuous", False),
    ("GitLab Inc.", "GitLab Dedicated for Government (SaaS)", "18.x", "Source control / CI", "Code, detection-as-code, Terraform repos, CI pipelines", "Subscription", "SaaS (agency tenant)", "Vendor FedRAMP authorized", "SaaS", False),
    ("Anchore / OSS", "Syft & Grype", "1.2x / 0.9x", "SBOM / container scanning", "SBOM generation and image vulnerability gating in CI", "Open source (Apache 2.0)", "CI pipeline", "N/A", "Community", False),
    ("Python Software Foundation", "Python", "3.12.x", "Runtime", "Splunk/SOAR apps, ESC Portal backend", "PSF", "Splunk, SOAR, EKS images", "Linked to OpenSSL FIPS provider", "2028-10-31", False),
    ("Eclipse Adoptium", "Temurin OpenJDK", "21.0.x LTS", "Runtime", "Tenable SC & Splunk DB Connect dependencies", "GPLv2+CE", "escp-tsc01, SH", "Uses OS FIPS provider", "2029-12-31", False),
    ("Splunk LLC (Cisco)", "Splunk Add-on for AWS", "7.10.0", "Integration", "CloudTrail, GuardDuty, Security Hub, Config, VPC Flow ingestion via SQS-based S3", "Included", "escp-splk-hf01/02", "Uses AWS FIPS endpoints", "Vendor supported", False),
    ("Splunk LLC (Cisco)", "Splunk Add-on for Palo Alto Networks", "2.1.x", "Integration", "PAN-OS traffic/threat log parsing", "Included", "SH, IDX, HF", "N/A", "Vendor supported", False),
    ("Tenable, Inc.", "Tenable Add-on for Splunk", "7.1.x", "Integration", "Vulnerability data into Splunk ES asset & identity framework", "Included", "SH, HF", "N/A", "Vendor supported", False),
    ("CyberArk Software", "CyberArk Application Add-on for Splunk", "3.0.x", "Integration", "PAM audit and session events to Splunk", "Included", "SH, HF", "N/A", "Vendor supported", False),
    ("ServiceNow", "ServiceNow app for Splunk SOAR", "2.6.x", "Integration", "Ticket creation/update from SOAR playbooks", "Included", "escp-soar01", "TLS FIPS ciphers", "Vendor supported", False),
    ("Yubico", "YubiKey 5 FIPS firmware", "5.4.x", "Authenticator firmware", "Root/break-glass hardware MFA", "Hardware", "6 tokens", "FIPS 140-2 L2 (overall)", "Hardware lifecycle", False),
]

def software():
    rows = []
    for i, s in enumerate(SOFTWARE, 1):
        rows.append(dict(uid=f"ESC-SW-{i:03d}", vendor=s[0], product=s[1], version=s[2], category=s[3], func=s[4],
                         license=s[5], deployed=s[6], fips=s[7], eol=s[8], cots=s[9],
                         ccb=f"CCB-2026-{100+i*3:04d}"))
    return rows

COTS_MONITORING = [s for s in SOFTWARE if s[9]]

# --------------------------------------------------------------------------------------------
# POA&M
# --------------------------------------------------------------------------------------------
D = dt.date
POAM = [
    dict(id="ESC-POAM-2026-001", controls="SI-2, RA-5", weakness="Splunk Enterprise indexers missing vendor security patch (SVD-2026-1003 class – remote DoS in splunkd)",
         desc="Tenable plugin SYN-219xxx detected Splunk Enterprise 10.0.1 on 6 indexers; vendor fixed in 10.0.2. Rolling upgrade blocked pending indexer cluster maintenance window.",
         source="Tenable Security Center – credentialed scan", srcid="Tenable SYN-219044", assets="ESC-HW-005 – ESC-HW-010",
         poc="SOC Platform Team (R. Iyer)", resources="Internal labor (24 hrs)", plan="Execute rolling indexer upgrade to 10.0.2 using searchable rolling restart; validate replication factor; rescan.",
         detected=D(2026, 9, 18), due=D(2026, 10, 18), milestones="1) Change approved CCB-2026-0417 (2026-09-25) ✔; 2) Upgrade idx01–06 (2026-10-08) ✔; 3) Validation rescan (2026-10-10) ✔",
         changes="", vendor="No", risk="High", adj="High", status="Closed", closed=D(2026, 10, 10), comments="Rescan 2026-10-10 confirms remediation; closure evidence EV-0417."),
    dict(id="ESC-POAM-2026-002", controls="IA-2(1), IA-2(12), AC-6(5)", weakness="Two AWS break-glass IAM users authenticate with virtual MFA rather than phishing-resistant hardware tokens",
         desc="Assessment found 2 of 8 break-glass identities in esc-devtest and esc-dr accounts registered with TOTP virtual MFA instead of FIPS-validated FIDO2 tokens.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-ESC-2026-F07", assets="esc-devtest, esc-dr root/break-glass",
         poc="Cloud Platform Team (S. Restrepo)", resources="2 additional YubiKey 5 FIPS tokens ($180)", plan="Procure/enroll hardware tokens, remove virtual MFA devices, update break-glass SOP and test quarterly.",
         detected=D(2026, 10, 2), due=D(2026, 12, 31), milestones="1) Tokens procured (2026-11-05) ✔; 2) Enroll & remove virtual MFA (2026-11-30); 3) Break-glass test & SOP update (2026-12-15)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-003", controls="CP-4, CP-4(1)", weakness="Contingency plan functional test to us-gov-east-1 not yet performed",
         desc="ISCP tabletop exercise completed 2026-08-20, but the required annual functional failover test of Splunk ES and CyberArk to the DR region has not been executed.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-ESC-2026-F02", assets="ESC (system-wide), esc-dr",
         poc="ISSO (P. Natarajan) / SOC Platform Team", resources="Internal labor (80 hrs); DR compute uplift ≈ $6.5K", plan="Conduct functional failover test with measured RTO/RPO; document after-action report; update ISCP.",
         detected=D(2026, 10, 2), due=D(2027, 2, 28), milestones="1) Test plan approved (2026-12-15); 2) Functional test (2027-01-28); 3) AAR & ISCP update (2027-02-28)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-004", controls="CM-6, CM-2", weakness="RHEL 9 STIG CAT II deviations on CyberArk PSMP and Nessus scanners",
         desc="SCAP/Nessus compliance scan shows 11 CAT II findings (e.g., RHEL-09-255040 SSH ClientAliveInterval, RHEL-09-653035 audit rule for privileged commands) on 4 hosts built from an older AMI.",
         source="Nessus STIG compliance audit", srcid="DISA RHEL 9 STIG V2R5", assets="ESC-HW-028, ESC-HW-017 – ESC-HW-019",
         poc="Cloud Platform Team (A. Kowalczyk)", resources="Internal labor (16 hrs)", plan="Rebuild hosts from current golden AMI ami-ESC-RHEL9-2026.10; apply Ansible STIG role; rescan.",
         detected=D(2026, 9, 30), due=D(2026, 12, 29), milestones="1) Rebuild Nessus scanners (2026-11-04) ✔; 2) Rebuild PSMP (2026-11-25); 3) Rescan & close (2026-12-05)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments="3 of 4 hosts remediated."),
    dict(id="ESC-POAM-2026-005", controls="SC-8(1), SC-13", weakness="Legacy agency syslog sources sending cleartext UDP/514 to heavy forwarders",
         desc="17 legacy network devices in two field-office enclaves cannot natively support syslog over TLS; temporary UDP/514 listener on HF is permitted only from those /32s.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-ESC-2026-F11", assets="ESC-HW-013, ESC-HW-014; external field-office devices",
         poc="Network Security Team (J. Abernathy)", resources="Device refresh funded under FEA FY27 network modernization ($210K, external)", plan="Deploy local TLS-capable syslog relays in field offices as interim; retire listener after device refresh.",
         detected=D(2026, 10, 2), due=D(2027, 6, 30), milestones="1) Relay design approved (2026-11-30); 2) Relays deployed (2027-01-31); 3) UDP/514 listener removed (2027-06-30)",
         changes="", vendor="Yes – depends on field-office hardware refresh", risk="Moderate", adj="Low",
         adjust="Compensating: traffic traverses private MACsec Direct Connect & agency WAN only; listener restricted by SG + Palo Alto policy to 17 source IPs; data is integrity-checked downstream.",
         status="Risk Accepted (pending AO) – Ongoing", closed=None, comments="Risk adjustment requested in Deviation Request DR-ESC-003."),
    dict(id="ESC-POAM-2026-006", controls="AU-6, AU-6(1), SI-4", weakness="Correlation search coverage gap for AWS EKS audit logs",
         desc="EKS control-plane audit logs are collected but no Splunk ES correlation searches exist for privileged Kubernetes RBAC changes or exec into pods.",
         source="Internal threat-informed coverage review (MITRE ATT&CK containers matrix)", srcid="ESC-DETCOV-2026-Q3", assets="ESC-SVC-003",
         poc="Detection Engineering (L. Fontaine)", resources="Internal labor (40 hrs)", plan="Develop and tune 6 detections mapped to T1609, T1610, T1611, T1613; peer review and promote via detection-as-code pipeline.",
         detected=D(2026, 8, 14), due=D(2026, 11, 30), milestones="1) Detections drafted (2026-09-30) ✔; 2) Tuning in dev (2026-10-31) ✔; 3) Promotion to prod (2026-11-30)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments="On track."),
    dict(id="ESC-POAM-2026-007", controls="RA-5, SI-2", weakness="Outdated Temurin OpenJDK 21.0.4 on Tenable Security Center host (multiple CVEs)",
         desc="Tenable SC bundles a JRE that lags current CPU release; vendor fix delivered in SC 6.6.1.",
         source="Amazon Inspector", srcid="Inspector finding SYN-JDK-2026-07", assets="ESC-HW-016",
         poc="Vulnerability Mgmt Team (T. Haddad)", resources="Vendor patch", plan="Upgrade Tenable SC to 6.6.1 once released for FIPS mode builds; validate scan policies.",
         detected=D(2026, 10, 21), due=D(2027, 1, 19), milestones="1) Vendor release (est. 2026-12-01); 2) Test in escd-tsc01 (2026-12-15); 3) Prod upgrade (2027-01-10)",
         changes="", vendor="Yes – Tenable SC 6.6.1 (FIPS build)", risk="Moderate", adj="Moderate", status="Ongoing – Vendor Dependency", closed=None,
         comments="Monthly vendor check-in logged per FedRAMP vendor-dependency guidance."),
    dict(id="ESC-POAM-2026-008", controls="AC-2(3), AC-2(13)", weakness="Inactive Splunk local accounts not disabled within 90 days",
         desc="4 Splunk native (non-SAML) accounts created for vendor support in 2026-03 remained enabled > 90 days without use.",
         source="ISSO monthly account review", srcid="ACCT-REV-2026-08", assets="Splunk SHC (ESC-HW-001 – 004)",
         poc="ISSO (P. Natarajan)", resources="None", plan="Disable accounts; enforce SAML-only auth; add SOAR playbook to auto-disable local accounts idle > 35 days.",
         detected=D(2026, 8, 29), due=D(2026, 9, 28), milestones="1) Accounts disabled (2026-08-30) ✔; 2) SAML-only enforced (2026-09-12) ✔; 3) Auto-disable playbook (2026-09-25) ✔",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Closed", closed=D(2026, 9, 25), comments="Evidence EV-0388."),
    dict(id="ESC-POAM-2026-009", controls="AU-11, SI-12", weakness="Splunk retention for 'cloud_network' index set to 180 days vs. 12-month hot requirement (OMB M-21-31 EL1)",
         desc="Index-level frozenTimePeriodInSecs misconfigured during migration; S3 archive still holds data but searchable retention short of requirement.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-ESC-2026-F05", assets="Splunk indexer cluster",
         poc="SOC Platform Team (R. Iyer)", resources="Additional SmartStore S3 capacity ≈ $1.1K/month", plan="Update indexes.conf via cluster bundle; validate retention with dbinspect; add Config rule check.",
         detected=D(2026, 10, 2), due=D(2026, 11, 15), milestones="1) Bundle change approved (2026-10-15) ✔; 2) Bundle pushed (2026-10-20) ✔; 3) Validation (2026-11-14)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments="Validation scheduled."),
    dict(id="ESC-POAM-2026-010", controls="SR-3, SR-6, SA-9", weakness="Supply chain risk assessments not documented for two SaaS providers (Wiz, GitLab Dedicated)",
         desc="FEA SCRM C-SCRM questionnaire and FedRAMP package review not on file for two leveraged services.",
         source="ISSM package review", srcid="ISSM-REV-2026-14", assets="ESC-SW-014, ESC-SW-029",
         poc="ISSM (D. Brightwater)", resources="SCRM office support (20 hrs)", plan="Obtain FedRAMP packages via USDA Connect/OMB MAX, complete C-SCRM assessment, record in SCRM register.",
         detected=D(2026, 7, 10), due=D(2026, 10, 31), milestones="1) Package requests (2026-08-01) ✔; 2) Wiz assessment (2026-09-30) ✔; 3) GitLab assessment (2026-10-31) ✘ slipped",
         changes="Milestone 3 moved to 2026-12-15: vendor package access delayed.", vendor="Yes – package access", risk="Low", adj="Low", status="Delayed", closed=None, comments="Late; AO notified 2026-11-01."),
    dict(id="ESC-POAM-2026-011", controls="SC-7, SC-7(5), AC-4", weakness="Overly permissive security group on EKS worker nodes (0.0.0.0/0 → TCP 10250 within VPC)",
         desc="Wiz and Security Hub (EC2.18/EC2.19) flagged a node SG rule allowing kubelet port from the VPC-wide CIDR rather than the EKS control-plane SG only.",
         source="Wiz CNAPP / AWS Security Hub", srcid="Wiz-ISSUE-SYN-4471; SecurityHub EC2.18", assets="ESC-HW-029 – ESC-HW-031",
         poc="ESC Dev Team (K. Osei)", resources="Internal labor (4 hrs)", plan="Restrict rule to cluster SG reference via Terraform; add OPA/conftest policy to CI to block CIDR-based node rules.",
         detected=D(2026, 10, 27), due=D(2026, 12, 26), milestones="1) Terraform PR merged (2026-11-20); 2) Conftest policy (2026-12-05)",
         changes="", vendor="No", risk="Moderate", adj="Moderate", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-012", controls="IR-3, IR-3(2)", weakness="Annual incident response test did not include ransomware scenario coordination with FEA COOP",
         desc="IR test (2026-06) covered phishing & insider scenarios but not coordinated with agency COOP/CP as required by IR-3(2).",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-ESC-2026-F09", assets="ESC (programmatic)",
         poc="IR Lead (V. Moreau)", resources="Internal labor (60 hrs)", plan="Conduct joint IR/COOP ransomware tabletop with CSOD, FEA COOP office and CISA liaison.",
         detected=D(2026, 10, 2), due=D(2027, 3, 31), milestones="1) Scenario design (2027-01-15); 2) Exercise (2027-03-04); 3) AAR (2027-03-31)",
         changes="", vendor="No", risk="Low", adj="Low", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-013", controls="CM-8, CM-8(3)", weakness="Inventory reconciliation gap: 3 EC2 instances in esc-devtest absent from integrated inventory",
         desc="Monthly reconciliation of AWS Config vs. inventory workbook identified 3 short-lived test instances lacking required tags (ESC:AssetID, ESC:Owner).",
         source="ISSO monthly ConMon", srcid="CONMON-2026-10", assets="esc-devtest i-0ab..., i-0c4..., i-0f9...",
         poc="Cloud Platform Team (S. Restrepo)", resources="None", plan="Terminate untagged instances; enforce tag policy via SCP and AWS Config auto-remediation.",
         detected=D(2026, 10, 15), due=D(2026, 11, 14), milestones="1) Instances terminated (2026-10-16) ✔; 2) Tag-enforcement SCP (2026-11-07) ✔",
         changes="", vendor="No", risk="Low", adj="Low", status="Closed", closed=D(2026, 11, 7), comments="Evidence EV-0452."),
    dict(id="ESC-POAM-2026-014", controls="AT-3", weakness="Role-based training incomplete for 7 privileged users",
         desc="7 of 34 privileged users had not completed annual role-based security training (FEA RBT-200) by the due date.",
         source="ISSO training records review", srcid="TRN-2026-Q3", assets="Personnel (n/a)",
         poc="ISSM (D. Brightwater)", resources="None", plan="Suspend privileged access for non-compliant users after 2026-11-30; track completion in LMS.",
         detected=D(2026, 10, 1), due=D(2026, 11, 30), milestones="1) Notices sent (2026-10-03) ✔; 2) 5 of 7 complete (2026-11-10) ✔; 3) Remaining or suspend (2026-11-30)",
         changes="", vendor="No", risk="Low", adj="Low", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-015", controls="SC-28(1), SC-12", weakness="CyberArk PSM session recordings stored on EBS volume encrypted with AWS-managed key instead of CMK",
         desc="Recordings safe uses local EBS staging volume encrypted with aws/ebs default key; FEA policy requires customer-managed KMS keys with key-policy separation.",
         source="Security Control Assessment (SAR 2026)", srcid="SAR-ESC-2026-F13", assets="ESC-HW-026, ESC-HW-027",
         poc="IAM / PAM Team (N. Varga)", resources="Internal labor (8 hrs)", plan="Snapshot/re-encrypt volumes with esc-kms-cmk-pam; enable EBS default encryption with CMK at account level.",
         detected=D(2026, 10, 2), due=D(2026, 12, 31), milestones="1) Account default CMK set (2026-11-10) ✔; 2) PSM01 volume re-encrypted (2026-11-20); 3) PSM02 (2026-12-04)",
         changes="", vendor="No", risk="Low", adj="Low", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-016", controls="SA-22, CM-8", weakness="Amazon EKS 1.33 approaching end of standard support",
         desc="EKS 1.33 standard support ends 2026-07-29 and cluster is in extended support; upgrade to 1.35 required to avoid unsupported state by 2027-07.",
         source="ISSO lifecycle review", srcid="LIFECYCLE-2026-09", assets="ESC-SVC-003, ESC-HW-029 – 031",
         poc="ESC Dev Team (K. Osei)", resources="Internal labor (60 hrs); extended support fee ≈ $430/month until upgraded", plan="Upgrade 1.33 → 1.34 → 1.35 with blue/green node groups; validate add-ons and Portal.",
         detected=D(2026, 9, 2), due=D(2027, 3, 31), milestones="1) 1.34 in devtest (2026-12-10); 2) 1.34 prod (2027-01-20); 3) 1.35 prod (2027-03-31)",
         changes="", vendor="No", risk="Low", adj="Low", status="Ongoing", closed=None, comments=""),
    dict(id="ESC-POAM-2026-017", controls="PL-2, CA-5", weakness="SSP Appendix (ISCP & IRP) references outdated system contacts",
         desc="Annual review identified 3 contacts in ISCP call tree and IRP no longer in role.",
         source="ISSO annual document review", srcid="DOC-REV-2026", assets="Documentation",
         poc="ISSO (P. Natarajan)", resources="None", plan="Update call trees and re-baseline documents in GRC tool.",
         detected=D(2026, 9, 10), due=D(2026, 10, 10), milestones="1) Documents updated & approved (2026-10-06) ✔",
         changes="", vendor="No", risk="Low", adj="Low", status="Closed", closed=D(2026, 10, 6), comments=""),
    dict(id="ESC-POAM-2026-018", controls="SI-4(4), SC-7", weakness="TLS decryption not enabled for egress to two uncategorized SaaS destinations",
         desc="Palo Alto decryption policy exempts Splunkbase and Tenable plugin feed due to certificate pinning; content inspection of those flows is not possible.",
         source="Internal architecture review", srcid="ARCH-REV-2026-04", assets="ESC-HW-032 – ESC-HW-035",
         poc="Network Security Team (J. Abernathy)", resources="None", plan="Operational requirement – apply FQDN allow-list, App-ID enforcement, and WildFire file analysis on downloaded packages; validate hashes before install.",
         detected=D(2026, 6, 12), due=D(2027, 6, 12), milestones="1) FQDN allow-list enforced (2026-06-30) ✔; 2) Hash-verification step in pipeline (2026-08-15) ✔; 3) Annual re-review (2027-06-12)",
         changes="", vendor="Yes – certificate pinning", risk="Low", adj="Low", oprq="Yes",
         adjust="Operational Requirement OR-ESC-001 approved by AO 2026-08-20.", status="Operational Requirement – Ongoing", closed=None, comments=""),
]

def poam():
    return POAM

# --------------------------------------------------------------------------------------------
# NIST SP 800-53 Rev 5 Moderate baseline (SP 800-53B) – control list with titles
# --------------------------------------------------------------------------------------------
FAMILIES = {
    "AC": "Access Control", "AT": "Awareness and Training", "AU": "Audit and Accountability",
    "CA": "Assessment, Authorization, and Monitoring", "CM": "Configuration Management", "CP": "Contingency Planning",
    "IA": "Identification and Authentication", "IR": "Incident Response", "MA": "Maintenance", "MP": "Media Protection",
    "PE": "Physical and Environmental Protection", "PL": "Planning", "PS": "Personnel Security", "RA": "Risk Assessment",
    "SA": "System and Services Acquisition", "SC": "System and Communications Protection",
    "SI": "System and Information Integrity", "SR": "Supply Chain Risk Management",
}

_CTL = """
AC-1|Policy and Procedures
AC-2|Account Management
AC-2(1)|Automated System Account Management
AC-2(2)|Automated Temporary and Emergency Account Management
AC-2(3)|Disable Accounts
AC-2(4)|Automated Audit Actions
AC-2(5)|Inactivity Logout
AC-2(13)|Disable Accounts for High-risk Individuals
AC-3|Access Enforcement
AC-4|Information Flow Enforcement
AC-5|Separation of Duties
AC-6|Least Privilege
AC-6(1)|Authorize Access to Security Functions
AC-6(2)|Non-privileged Access for Nonsecurity Functions
AC-6(5)|Privileged Accounts
AC-6(7)|Review of User Privileges
AC-6(9)|Log Use of Privileged Functions
AC-6(10)|Prohibit Non-privileged Users from Executing Privileged Functions
AC-7|Unsuccessful Logon Attempts
AC-8|System Use Notification
AC-11|Device Lock
AC-11(1)|Pattern-hiding Displays
AC-12|Session Termination
AC-14|Permitted Actions Without Identification or Authentication
AC-17|Remote Access
AC-17(1)|Monitoring and Control
AC-17(2)|Protection of Confidentiality and Integrity Using Encryption
AC-17(3)|Managed Access Control Points
AC-17(4)|Privileged Commands and Access
AC-18|Wireless Access
AC-18(1)|Authentication and Encryption
AC-18(3)|Disable Wireless Networking
AC-19|Access Control for Mobile Devices
AC-19(5)|Full Device or Container-based Encryption
AC-20|Use of External Systems
AC-20(1)|Limits on Authorized Use
AC-20(2)|Portable Storage Devices — Restricted Use
AC-21|Information Sharing
AC-22|Publicly Accessible Content
AT-1|Policy and Procedures
AT-2|Literacy Training and Awareness
AT-2(2)|Insider Threat
AT-2(3)|Social Engineering and Mining
AT-3|Role-based Training
AT-4|Training Records
AU-1|Policy and Procedures
AU-2|Event Logging
AU-3|Content of Audit Records
AU-3(1)|Additional Audit Information
AU-4|Audit Log Storage Capacity
AU-5|Response to Audit Logging Process Failures
AU-6|Audit Record Review, Analysis, and Reporting
AU-6(1)|Automated Process Integration
AU-6(3)|Correlate Audit Record Repositories
AU-7|Audit Record Reduction and Report Generation
AU-7(1)|Automatic Processing
AU-8|Time Stamps
AU-9|Protection of Audit Information
AU-9(4)|Access by Subset of Privileged Users
AU-11|Audit Record Retention
AU-12|Audit Record Generation
CA-1|Policy and Procedures
CA-2|Control Assessments
CA-2(1)|Independent Assessors
CA-3|Information Exchange
CA-5|Plan of Action and Milestones
CA-6|Authorization
CA-7|Continuous Monitoring
CA-7(1)|Independent Assessment
CA-7(4)|Risk Monitoring
CA-9|Internal System Connections
CM-1|Policy and Procedures
CM-2|Baseline Configuration
CM-2(2)|Automation Support for Accuracy and Currency
CM-2(3)|Retention of Previous Configurations
CM-2(7)|Configure Systems and Components for High-risk Areas
CM-3|Configuration Change Control
CM-3(2)|Testing, Validation, and Documentation of Changes
CM-3(4)|Security and Privacy Representatives
CM-4|Impact Analyses
CM-4(2)|Verification of Controls
CM-5|Access Restrictions for Change
CM-6|Configuration Settings
CM-7|Least Functionality
CM-7(1)|Periodic Review
CM-7(2)|Prevent Program Execution
CM-7(5)|Authorized Software — Allow-by-exception
CM-8|System Component Inventory
CM-8(1)|Updates During Installation and Removal
CM-8(3)|Automated Unauthorized Component Detection
CM-9|Configuration Management Plan
CM-10|Software Usage Restrictions
CM-11|User-installed Software
CM-12|Information Location
CM-12(1)|Automated Tools to Support Information Location
CP-1|Policy and Procedures
CP-2|Contingency Plan
CP-2(1)|Coordinate with Related Plans
CP-2(3)|Resume Mission and Business Functions
CP-2(8)|Identify Critical Assets
CP-3|Contingency Training
CP-4|Contingency Plan Testing
CP-4(1)|Coordinate with Related Plans
CP-6|Alternate Storage Site
CP-6(1)|Separation from Primary Site
CP-6(3)|Accessibility
CP-7|Alternate Processing Site
CP-7(1)|Separation from Primary Site
CP-7(2)|Accessibility
CP-7(3)|Priority of Service
CP-8|Telecommunications Services
CP-8(1)|Priority of Service Provisions
CP-8(2)|Single Points of Failure
CP-9|System Backup
CP-9(1)|Testing for Reliability and Integrity
CP-9(8)|Cryptographic Protection
CP-10|System Recovery and Reconstitution
CP-10(2)|Transaction Recovery
IA-1|Policy and Procedures
IA-2|Identification and Authentication (Organizational Users)
IA-2(1)|Multi-factor Authentication to Privileged Accounts
IA-2(2)|Multi-factor Authentication to Non-privileged Accounts
IA-2(8)|Access to Accounts — Replay Resistant
IA-2(12)|Acceptance of PIV Credentials
IA-3|Device Identification and Authentication
IA-4|Identifier Management
IA-4(4)|Identify User Status
IA-5|Authenticator Management
IA-5(1)|Password-based Authentication
IA-5(2)|Public Key-based Authentication
IA-5(6)|Protection of Authenticators
IA-6|Authentication Feedback
IA-7|Cryptographic Module Authentication
IA-8|Identification and Authentication (Non-organizational Users)
IA-8(1)|Acceptance of PIV Credentials from Other Agencies
IA-8(2)|Acceptance of External Authenticators
IA-8(4)|Use of Defined Profiles
IA-11|Re-authentication
IA-12|Identity Proofing
IA-12(2)|Identity Evidence
IA-12(3)|Identity Evidence Validation and Verification
IA-12(5)|Address Confirmation
IR-1|Policy and Procedures
IR-2|Incident Response Training
IR-3|Incident Response Testing
IR-3(2)|Coordination with Related Plans
IR-4|Incident Handling
IR-4(1)|Automated Incident Handling Processes
IR-5|Incident Monitoring
IR-6|Incident Reporting
IR-6(1)|Automated Reporting
IR-6(3)|Supply Chain Coordination
IR-7|Incident Response Assistance
IR-7(1)|Automation Support for Availability of Information and Support
IR-8|Incident Response Plan
MA-1|Policy and Procedures
MA-2|Controlled Maintenance
MA-3|Maintenance Tools
MA-3(1)|Inspect Tools
MA-3(2)|Inspect Media
MA-3(3)|Prevent Unauthorized Removal
MA-4|Nonlocal Maintenance
MA-5|Maintenance Personnel
MA-6|Timely Maintenance
MP-1|Policy and Procedures
MP-2|Media Access
MP-3|Media Marking
MP-4|Media Storage
MP-5|Media Transport
MP-6|Media Sanitization
MP-7|Media Use
PE-1|Policy and Procedures
PE-2|Physical Access Authorizations
PE-3|Physical Access Control
PE-4|Access Control for Transmission
PE-5|Access Control for Output Devices
PE-6|Monitoring Physical Access
PE-6(1)|Intrusion Alarms and Surveillance Equipment
PE-8|Visitor Access Records
PE-9|Power Equipment and Cabling
PE-10|Emergency Shutoff
PE-11|Emergency Power
PE-12|Emergency Lighting
PE-13|Fire Protection
PE-13(1)|Detection Systems — Automatic Activation and Notification
PE-14|Environmental Controls
PE-15|Water Damage Protection
PE-16|Delivery and Removal
PE-17|Alternate Work Site
PL-1|Policy and Procedures
PL-2|System Security and Privacy Plans
PL-4|Rules of Behavior
PL-4(1)|Social Media and External Site/Application Usage Restrictions
PL-8|Security and Privacy Architectures
PL-10|Baseline Selection
PL-11|Baseline Tailoring
PS-1|Policy and Procedures
PS-2|Position Risk Designation
PS-3|Personnel Screening
PS-4|Personnel Termination
PS-5|Personnel Transfer
PS-6|Access Agreements
PS-7|External Personnel Security
PS-8|Personnel Sanctions
PS-9|Position Descriptions
RA-1|Policy and Procedures
RA-2|Security Categorization
RA-3|Risk Assessment
RA-3(1)|Supply Chain Risk Assessment
RA-5|Vulnerability Monitoring and Scanning
RA-5(2)|Update Vulnerabilities to Be Scanned
RA-5(5)|Privileged Access
RA-5(11)|Public Disclosure Program
RA-7|Risk Response
RA-9|Criticality Analysis
SA-1|Policy and Procedures
SA-2|Allocation of Resources
SA-3|System Development Life Cycle
SA-4|Acquisition Process
SA-4(1)|Functional Properties of Controls
SA-4(2)|Design and Implementation Information for Controls
SA-4(9)|Functions, Ports, Protocols, and Services in Use
SA-4(10)|Use of Approved PIV Products
SA-5|System Documentation
SA-8|Security and Privacy Engineering Principles
SA-9|External System Services
SA-9(2)|Identification of Functions, Ports, Protocols, and Services
SA-10|Developer Configuration Management
SA-11|Developer Testing and Evaluation
SA-15|Development Process, Standards, and Tools
SA-22|Unsupported System Components
SC-1|Policy and Procedures
SC-2|Separation of System and User Functionality
SC-4|Information in Shared System Resources
SC-5|Denial-of-service Protection
SC-7|Boundary Protection
SC-7(3)|Access Points
SC-7(4)|External Telecommunications Services
SC-7(5)|Deny by Default — Allow by Exception
SC-7(7)|Split Tunneling for Remote Devices
SC-7(8)|Route Traffic to Authenticated Proxy Servers
SC-8|Transmission Confidentiality and Integrity
SC-8(1)|Cryptographic Protection
SC-10|Network Disconnect
SC-12|Cryptographic Key Establishment and Management
SC-13|Cryptographic Protection
SC-15|Collaborative Computing Devices and Applications
SC-17|Public Key Infrastructure Certificates
SC-18|Mobile Code
SC-20|Secure Name/Address Resolution Service (Authoritative Source)
SC-21|Secure Name/Address Resolution Service (Recursive or Caching Resolver)
SC-22|Architecture and Provisioning for Name/Address Resolution Service
SC-23|Session Authenticity
SC-28|Protection of Information at Rest
SC-28(1)|Cryptographic Protection
SC-39|Process Isolation
SI-1|Policy and Procedures
SI-2|Flaw Remediation
SI-2(2)|Automated Flaw Remediation Status
SI-3|Malicious Code Protection
SI-4|System Monitoring
SI-4(2)|Automated Tools and Mechanisms for Real-time Analysis
SI-4(4)|Inbound and Outbound Communications Traffic
SI-4(5)|System-generated Alerts
SI-5|Security Alerts, Advisories, and Directives
SI-7|Software, Firmware, and Information Integrity
SI-7(1)|Integrity Checks
SI-7(7)|Integration of Detection and Response
SI-8|Spam Protection
SI-8(2)|Automatic Updates
SI-10|Information Input Validation
SI-11|Error Handling
SI-12|Information Management and Retention
SI-16|Memory Protection
SR-1|Policy and Procedures
SR-2|Supply Chain Risk Management Plan
SR-2(1)|Establish SCRM Team
SR-3|Supply Chain Controls and Processes
SR-5|Acquisition Strategies, Tools, and Methods
SR-6|Supplier Assessments and Reviews
SR-8|Notification Agreements
SR-10|Inspection of Systems or Components
SR-11|Component Authenticity
SR-11(1)|Anti-counterfeit Training
SR-11(2)|Configuration Control for Component Service and Repair
SR-12|Component Disposal
"""

CONTROLS = [tuple(l.split("|")) for l in _CTL.strip().splitlines()]

# Responsibility / origination
INH = "Inherited – AWS GovCloud (FedRAMP High P-ATO)"
COM = "Common – FEA Enterprise (OCIO)"
SYS = "System-Specific"
HYB = "Hybrid (System-Specific + Common)"
SHR = "Shared – ESC / AWS GovCloud"

def origination(cid):
    fam = cid[:2]
    if cid.endswith("-1"):
        return HYB
    if fam == "PE":
        return SYS if cid == "PE-17" else INH
    if fam in ("PS",) or cid in ("AT-2", "AT-2(2)", "AT-2(3)", "AT-4", "PL-4", "PL-4(1)", "IA-12", "IA-12(2)", "IA-12(3)", "IA-12(5)", "SR-11(1)", "SA-2", "RA-5(11)", "AC-18", "AC-18(1)", "AC-18(3)", "AC-19", "AC-19(5)", "SC-15"):
        return COM
    if fam == "MA" or cid in ("MP-2", "MP-4", "MP-5", "MP-6", "MP-7", "CP-6", "CP-6(1)", "CP-7", "CP-7(1)", "CP-8", "CP-8(1)", "CP-8(2)", "SC-5", "SC-39", "SR-10", "SR-11", "SR-11(2)", "SR-12", "SC-4", "SC-20", "SC-22"):
        return SHR
    if cid in ("AT-3", "IR-2", "IR-7", "IR-7(1)", "IR-6", "SR-2", "SR-2(1)", "SR-5", "SR-8", "RA-3(1)", "CA-2(1)", "CA-7(1)", "AC-20", "AC-20(1)", "AC-20(2)", "IA-4(4)", "SA-4(10)", "MP-3"):
        return HYB
    return SYS

def poam_map():
    m = {}
    for p in POAM:
        if p["status"].startswith("Closed"):
            continue
        for c in [x.strip() for x in p["controls"].split(",")]:
            m.setdefault(c, []).append(p["id"])
    return m

def status_for(cid):
    pm = poam_map()
    if cid in pm:
        return "Partially Implemented", ", ".join(pm[cid])
    return "Implemented", ""

# Control-specific implementation narratives (others fall back to family templates)
NARR = {
 "AC-2": "ESC accounts are provisioned only through the FEA ServiceNow access request workflow (form ESC-AR-01) requiring supervisor, System Owner and ISSO approval. All interactive human access is federated from FEA Entra ID via SAML 2.0 to AWS IAM Identity Center, Splunk, Tenable SC, SOAR, CyberArk PVWA and the ESC Portal; local accounts are prohibited except vaulted break-glass and vendor-required service accounts. Account types (individual, privileged, service, emergency) are defined in the ESC Account Management SOP. The ISSO reviews all accounts monthly (privileged) and quarterly (non-privileged) using a Splunk report that joins IdP, CyberArk and AWS IAM data. Accounts are disabled within 24 hours of separation notification from the FEA HR feed.",
 "AC-2(1)": "Account lifecycle is automated: Entra ID group membership drives SCIM provisioning into IAM Identity Center and SAML role mapping in Splunk/Tenable/SOAR; CyberArk onboarding is automated via the CyberArk REST API from the ServiceNow workflow.",
 "AC-2(2)": "Temporary and emergency accounts are created only as CyberArk-vaulted, time-bound accounts with an automated expiration (≤ 72 hours) enforced by CPM; IAM Identity Center temporary elevated access requests expire automatically after 8 hours.",
 "AC-2(3)": "Accounts inactive for 35 days are automatically disabled by a SOAR playbook (Entra ID sign-in activity + application last-login). Accounts are disabled upon expiration, policy violation, or when no longer associated with a user/function. See ESC-POAM-2026-008 (closed).",
 "AC-2(4)": "Account creation, modification, enabling, disabling and removal events from Entra ID, IAM Identity Center (CloudTrail), CyberArk and Splunk audit are ingested into Splunk ES; the 'ESC – Account Lifecycle Change' correlation search notifies the ISSO and account managers in real time.",
 "AC-2(5)": "Users are logged out after 15 minutes of inactivity in all web applications (Splunk Web, Tenable SC, PVWA, SOAR, ESC Portal) and after 15 minutes for privileged PSM sessions.",
 "AC-2(13)": "Upon notification from FEA Insider Threat Program or Personnel Security of a high-risk individual, accounts are disabled within 1 hour via the SOAR 'Emergency Disable' playbook, which revokes IdP sessions, IAM Identity Center sessions and CyberArk access.",
 "AC-3": "Logical access is enforced by role-based access control in each component: IAM Identity Center permission sets and SCPs in AWS; Splunk roles with index-level restrictions (srchIndexesAllowed); Tenable SC organizational groups and repositories; CyberArk safe membership; Kubernetes RBAC and ESC Portal attribute-based policies scoped by FEA organizational unit.",
 "AC-4": "Information flows are enforced by Palo Alto VM-Series policies in the Inspection VPC (App-ID/User-ID, default-deny), AWS security groups and NACLs, Transit Gateway route-table segmentation (prod, devtest and shared isolated), and VPC endpoint policies restricting S3/KMS access to ESC organization principals (aws:PrincipalOrgID).",
 "AC-5": "Duties are separated between Detection Engineering (content authors), SOC Platform Team (deployers), Cloud Platform Team (infrastructure), PAM administrators and the ISSO (audit). Production changes require a different approver than the author in GitLab merge requests; CyberArk enforces dual control for Vault administration.",
 "AC-6": "Least privilege is enforced through role-specific permission sets, Splunk capability-limited roles, CyberArk just-in-time privileged access, and SCPs denying high-risk actions (e.g., disabling CloudTrail, leaving the Organization, modifying the log-archive account).",
 "AC-6(1)": "Access to security functions (firewall policy, Splunk ES correlation content, CyberArk safes, KMS key policies, GuardDuty/Security Hub configuration) is restricted to named privileged roles listed in the ESC Privileged Role Matrix.",
 "AC-6(2)": "Privileged users maintain separate non-privileged accounts for e-mail and general use; privileged credentials are only usable through CyberArk PSM/PSMP sessions.",
 "AC-6(5)": "Privileged accounts are restricted to personnel in High Risk (Tier 4) positions; root user credentials for all AWS accounts are protected by hardware FIDO2 tokens stored in a GSA-approved safe (see ESC-POAM-2026-002).",
 "AC-6(7)": "The ISSO reviews privileges for all privileged roles monthly and non-privileged roles quarterly; IAM Access Analyzer unused-access findings are reviewed weekly.",
 "AC-6(9)": "All privileged function use is logged: CloudTrail (management + data events), CyberArk session recordings and keystroke logs, Linux auditd execve rules, Windows Event IDs 4672/4688, and Splunk _audit index.",
 "AC-6(10)": "Non-privileged users are prevented from executing privileged functions via sudoers restrictions, Windows UAC and restricted groups, Splunk capability restrictions, and SCPs.",
 "AC-7": "Authentication is federated to FEA Entra ID, which locks accounts after 3 consecutive invalid attempts within 15 minutes for 30 minutes (common control). Local OS and break-glass accounts enforce the same threshold via pam_faillock and Windows account lockout policy.",
 "AC-8": "The FEA-approved system use notification banner is displayed at the IdP sign-in, on all ESC web application login pages, and via /etc/issue and Windows legal notice on all hosts; users must acknowledge before access.",
 "AC-11": "Device lock is enforced on FEA GFE endpoints after 15 minutes of inactivity (common control); PSM sessions and Windows hosts initiate session lock after 15 minutes.",
 "AC-12": "Web sessions terminate after 15 minutes of inactivity or 12 hours absolute; AWS console sessions are limited to 1 hour for privileged permission sets; SSM Session Manager idle timeout is 15 minutes.",
 "AC-14": "No user actions are permitted without identification and authentication except viewing the system use notification banner and IdP login page.",
 "AC-17": "There is no direct remote access from the Internet. Users access ESC from FEA GFE via agency VPN (FIPS-validated, always-on) and the FEA network over Direct Connect. Administrative access occurs only through CyberArk PSM/PSMP or AWS SSM Session Manager.",
 "AC-17(1)": "Remote sessions are monitored via VPN, Palo Alto, PSM and SSM logs correlated in Splunk ES.",
 "AC-17(2)": "All remote access uses TLS 1.2/1.3 with FIPS-validated cryptographic modules; Direct Connect circuits additionally use MACsec (AES-256-GCM).",
 "AC-17(3)": "Remote access is routed through two managed access control points: the FEA TIC 3.0 access point and the ESC Inspection VPC.",
 "AC-17(4)": "Privileged commands via remote access are authorized only for documented operational needs, executed through CyberArk PSM with session recording, and documented in the SSP/Privileged Role Matrix.",
 "AU-2": "ESC logs the event types defined in the FEA Logging Standard and OMB M-21-31 EL1–EL2 requirements, including authentication, authorization changes, privileged actions, configuration changes, object access to sensitive indexes, and security tool alerts. The event list is reviewed annually and after major incidents.",
 "AU-3": "Audit records contain event type, timestamp (UTC), source/destination, outcome, and identity of the subject (user/role/session). Splunk CIM normalization is applied to all security-relevant sourcetypes.",
 "AU-3(1)": "Additional information captured includes session ID, MFA method, source ASN/geolocation, AWS principal ARN, process command line and parent process (CrowdStrike), and full request URI for web applications.",
 "AU-4": "Splunk SmartStore on S3 provides elastic capacity; indexer hot/warm EBS volumes are monitored with CloudWatch alarms at 70%/85%. Daily ingest license (3 TB/day) is monitored with alerts at 80%.",
 "AU-5": "Logging failures (forwarder silence > 15 min, CloudTrail StopLogging, license violations, indexer cluster RF/SF not met) generate high-urgency notable events and PagerDuty/SMS alerts to the SOC Platform on-call engineer and ISSO.",
 "AU-6": "SOC analysts review notable events 24×7; the ISSO reviews privileged-activity and audit-failure reports weekly. Findings are reported to the ISSM and, when warranted, handled per the ESC IRP. See ESC-POAM-2026-006 for EKS detection coverage.",
 "AU-6(1)": "Audit review is integrated through Splunk ES risk-based alerting, SOAR playbooks, and ServiceNow incident integration.",
 "AU-6(3)": "Audit repositories (CloudTrail, VPC Flow, Palo Alto, CrowdStrike, CyberArk, Entra ID, OS logs) are correlated in Splunk ES using CIM data models and the asset & identity framework fed by Tenable and Entra ID.",
 "AU-7": "Splunk provides on-demand search, reporting, data-model acceleration and summary indexing without altering original records.",
 "AU-8": "All instances synchronize to the Amazon Time Sync Service (169.254.169.123) via chrony; time stamps are recorded in UTC with millisecond granularity.",
 "AU-9": "Audit data is protected by S3 Object Lock (compliance mode) in the dedicated log-archive account, Splunk index-level RBAC, KMS encryption, and SCPs preventing deletion or modification of trails and log buckets.",
 "AU-9(4)": "Management of audit logging functionality is restricted to the SOC Platform admin role and log-archive account administrators (3 individuals), distinct from system administrators.",
 "AU-11": "Audit records are retained 12 months in searchable hot/warm storage and 18 additional months in Glacier per OMB M-21-31, then disposed per NARA GRS 3.2 unless under legal hold. See ESC-POAM-2026-009.",
 "AU-12": "Audit generation is configured on all components via golden AMI (auditd, Windows Advanced Audit Policy), Splunk UF deployment server classes, CloudTrail organization trail, and service-native logging enforced by AWS Config rules.",
 "CA-2": "An independent assessor (Northwind Assurance Group) conducted the initial assessment (2026-09-08 to 2026-10-02) using the SAP derived from SP 800-53A Rev 5. Annual assessments of one-third of controls plus all core controls occur under the ConMon plan.",
 "CA-3": "Information exchanges are authorized through ISAs/MOUs listed in SSP §9, reviewed annually.",
 "CA-5": "The POA&M is maintained in the FEA GRC tool and updated monthly; overdue items are escalated to the AO. See attached POA&M.",
 "CA-6": "The FEA CIO is the Authorizing Official. ESC is requesting a 3-year ATO with ongoing authorization contingent on ConMon performance.",
 "CA-7": "ESC implements continuous monitoring per the FEA ISCM Strategy: monthly authenticated vulnerability scans (weekly for internet-facing components), continuous Security Hub/AWS Config/Wiz posture monitoring, monthly POA&M and inventory updates, and quarterly ConMon reports to the AO.",
 "CA-9": "Internal connections (Splunk forwarding, scan traffic, PAM connectors, EKS service mesh) are documented in the PPS table and approved through the CCB.",
 "CM-2": "Baseline configurations are defined as code: Terraform modules for AWS resources, Packer/Ansible-built STIG-hardened golden AMIs, Panorama templates, and Splunk app bundles in GitLab. See the Security Baseline workbook.",
 "CM-2(2)": "Baselines are maintained automatically via EC2 Image Builder monthly AMI refresh, AWS Config drift detection, SSM State Manager, and Terraform plan drift checks in CI.",
 "CM-2(3)": "The previous three versions of each baseline (AMIs, Terraform state, Panorama config snapshots) are retained to support rollback.",
 "CM-2(7)": "Not applicable for routine travel – ESC is administered only from FEA GFE; GFE travel configuration is a common control provided by FEA OCIO.",
 "CM-3": "All changes are governed by the ESC Change Control Board (weekly). Changes are submitted as ServiceNow change requests linked to GitLab merge requests, categorized (standard/normal/emergency), and approved by the CCB including the ISSO.",
 "CM-3(2)": "Changes are tested in esc-devtest, validated by automated pipeline tests (tflint, checkov, conftest, Splunk AppInspect) and documented in the change record before production deployment.",
 "CM-4": "Security impact analyses are completed by the ISSO for each normal change using the ESC SIA template; significant changes trigger AO notification.",
 "CM-5": "Production change permissions are restricted to the CI/CD deploy role; humans cannot modify production infrastructure outside the pipeline except via break-glass.",
 "CM-6": "Configuration settings follow DISA STIGs (RHEL 9, Windows Server 2022, PAN-OS) and CIS Benchmarks (Amazon Linux 2023, EKS, AWS Foundations). Compliance is scanned monthly with Nessus audit files and continuously via Security Hub. Approved deviations are recorded in the baseline workbook. See ESC-POAM-2026-004.",
 "CM-7": "Hosts run only required services; unnecessary ports/protocols are disabled per the PPS table; containers run from minimal distroless images.",
 "CM-7(2)": "CrowdStrike Falcon prevention policies block execution of known-malicious and unsigned binaries; fapolicyd enforces allow-listing on RHEL hosts; AppLocker on CyberArk Windows hosts.",
 "CM-7(5)": "Software allow-listing is enforced via fapolicyd (RHEL), AppLocker (Windows), and admission control (Kyverno) permitting only signed images from the ESC ECR registry.",
 "CM-8": "ESC maintains an integrated inventory (attached) reconciled monthly against AWS Config, SSM Inventory, CrowdStrike host lists and Tenable asset data. Required tags: ESC:AssetID, ESC:Owner, ESC:Environment, ESC:DataClass.",
 "CM-8(1)": "Inventory is updated automatically on instance launch/termination via AWS Config and EventBridge → Splunk lookups.",
 "CM-8(3)": "Unauthorized components are detected by AWS Config untagged-resource rules, Nessus Network Monitor passive discovery and CrowdStrike Falcon Discover; detections alert the SOC within 15 minutes.",
 "CM-9": "The ESC Configuration Management Plan v1.2 (2026-07) defines roles, CCB processes, configuration items and baselines.",
 "CM-10": "Software licenses are tracked in the FEA SAM tool; only CCB-approved software listed in the software inventory may be installed.",
 "CM-11": "Users cannot install software; installation is restricted to the CI/CD pipeline and golden AMI process.",
 "CM-12": "ESC information (log data, vulnerability data, credentials) is located in documented S3 buckets, EBS volumes, RDS and CyberArk Vault in AWS GovCloud only; Macie and Wiz data discovery monitor for unexpected locations.",
 "CP-2": "The ESC Information System Contingency Plan (ISCP) v1.1 defines RTO 12 hours / RPO 1 hour for Splunk ES and CyberArk, with warm standby in us-gov-east-1. See ESC-POAM-2026-003.",
 "CP-4": "The ISCP is tested annually. A tabletop exercise was conducted 2026-08-20; the functional failover test is tracked in ESC-POAM-2026-003.",
 "CP-6": "Backups and SmartStore buckets are replicated to us-gov-east-1 (≈ 2,000 miles from us-gov-west-1), satisfying geographic separation; physical site protections are inherited from AWS.",
 "CP-7": "us-gov-east-1 serves as the alternate processing site with warm-standby Splunk, CyberArk DR Vault and Terraform-deployable infrastructure.",
 "CP-9": "AWS Backup performs daily snapshots (35-day retention) and weekly (1-year retention) of EBS, RDS and EKS persistent volumes with cross-region copy; CyberArk Vault backups via PAReplicate daily.",
 "CP-9(1)": "Backup restoration is tested quarterly for at least one Tier 1 component; results are recorded in the ConMon report.",
 "CP-9(8)": "Backups are encrypted with KMS CMKs (FIPS 140-3 validated HSMs); vault access is restricted by AWS Backup Vault Lock.",
 "CP-10": "Recovery procedures rebuild infrastructure from Terraform and golden AMIs, restore data from backups/SmartStore, and validate security controls before returning to service.",
 "IA-2": "All organizational users are uniquely identified and authenticated through FEA Entra ID with PIV-based certificate authentication (CBA) federated to ESC applications.",
 "IA-2(1)": "Privileged accounts require PIV (phishing-resistant, AAL3) MFA at the IdP plus CyberArk MFA for vault access. AWS root/break-glass use FIDO2 hardware tokens (see ESC-POAM-2026-002).",
 "IA-2(2)": "Non-privileged users authenticate with PIV certificate-based MFA via FEA Entra ID.",
 "IA-2(8)": "Replay-resistant authentication is provided by PIV/FIDO2 challenge-response and Kerberos/TLS-protected protocols.",
 "IA-2(12)": "ESC accepts and electronically verifies PIV credentials via FEA Entra ID CBA with OCSP/CRL checks against the Federal PKI.",
 "IA-3": "Devices are authenticated using mutual TLS certificates (Splunk forwarders, Panorama-managed firewalls), IAM instance roles, and EKS IRSA/Pod Identity.",
 "IA-5": "Authenticators are managed per the FEA Identity Standard; service-account passwords are vaulted in CyberArk and rotated every 60 days (30 days for privileged), API keys in Secrets Manager rotated every 90 days.",
 "IA-5(1)": "Where passwords are used (break-glass, service), they meet FEA policy: minimum 15 characters, screened against compromised-password list, stored only as salted hashes; CyberArk generates 32-character random values.",
 "IA-5(2)": "PKI-based authentication validates certification paths to the Federal Common Policy CA G2, enforces private key protection on PIV, and maps certificates to user accounts.",
 "IA-7": "Authentication mechanisms to cryptographic modules use FIPS 140-validated modules (RHEL OpenSSL FIPS provider, Windows CNG, AWS KMS HSMs).",
 "IA-8": "Non-organizational users are not permitted interactive access to ESC. Vendor support is provided via screen-share supervised sessions only.",
 "IR-4": "Incident handling follows the ESC IRP aligned to NIST SP 800-61 Rev 3 and the CISA Federal IR Playbooks: preparation, detection & analysis (Splunk ES/CrowdStrike), containment (SOAR + Falcon network containment), eradication, recovery and post-incident activity.",
 "IR-4(1)": "SOAR playbooks automate enrichment (Tenable, CrowdStrike, Entra ID, threat intel), host containment via Falcon, account disablement, and ServiceNow ticket creation.",
 "IR-5": "Incidents are tracked in ServiceNow SecOps with full timeline, artifacts and disposition.",
 "IR-6": "Personnel report suspected incidents to the FEA SOC within 1 hour; the SOC reports to US-CERT/CISA within 1 hour of confirmation per the Federal Incident Notification Guidelines.",
 "IR-8": "The ESC Incident Response Plan v2.0 (2026-06) is approved by the CISO and distributed to IR personnel; reviewed annually.",
 "RA-2": "ESC is categorized Moderate (C-M, I-M, A-M) per FIPS 199 and SP 800-60; categorization approved by the AO on 2026-04-14.",
 "RA-3": "A system risk assessment (SP 800-30 Rev 1) was completed 2026-08 and is updated annually or upon significant change.",
 "RA-5": "Tenable SC performs credentialed scans of all ESC hosts monthly (weekly for perimeter), Amazon Inspector continuously scans EC2/ECR, Wiz scans cloud configuration, and CrowdStrike Spotlight provides agent-based assessment. Remediation SLAs: Critical 15 days, High 30 days, Moderate 90 days, Low 180 days.",
 "RA-5(2)": "Vulnerability feeds are updated daily (Tenable plugins, Inspector, Falcon Spotlight) and before each scan.",
 "RA-5(5)": "Privileged scan credentials are vaulted in CyberArk and retrieved by Tenable SC through the CyberArk integration at scan time.",
 "SA-9": "External services (AWS GovCloud, CrowdStrike Falcon GovCloud, Wiz for Gov, GitLab Dedicated, ServiceNow) must be FedRAMP authorized at Moderate or higher and are documented in SSP §5 with responsibility matrices.",
 "SA-22": "Unsupported components are identified by the ISSO lifecycle review and Tenable unsupported-software plugins; replacement is tracked in POA&M (see ESC-POAM-2026-016).",
 "SC-7": "The ESC boundary is protected by the FEA TIC 3.0 access point, the ESC Inspection VPC with Palo Alto VM-Series behind GWLB (Threat Prevention, URL/DNS Security, WildFire), AWS WAF on the internal ALB, security groups and NACLs. No ESC component has a public IP; all ingress arrives via Direct Connect.",
 "SC-7(5)": "All firewall policies and security groups deny by default and permit by exception per the approved PPS table.",
 "SC-7(7)": "Agency VPC clients enforce full-tunnel always-on VPN; split tunneling is disabled (common control).",
 "SC-7(8)": "All outbound internet traffic is routed through the Palo Alto egress policy with FQDN/URL filtering; there are no direct Internet gateways in workload VPCs.",
 "SC-8": "All data in transit is protected using TLS 1.2 or 1.3 with FIPS-approved cipher suites; internal Splunk, CyberArk and database connections require TLS. See ESC-POAM-2026-005 for a legacy syslog exception.",
 "SC-8(1)": "Cryptographic protection uses FIPS 140-validated modules (RHEL 9 OpenSSL FIPS provider, Windows CNG, PAN-OS FIPS-CC, AWS FIPS endpoints).",
 "SC-12": "Keys are managed in AWS KMS (customer-managed CMKs, annual automatic rotation, key-policy separation of key administrators and users) and CyberArk Vault server keys in a protected key store; certificates are issued by the FEA PKI and AWS Private CA.",
 "SC-13": "FIPS-validated cryptography is used for all encryption, hashing and signing; FIPS mode is enabled on all operating systems and COTS products that support it (see software inventory).",
 "SC-17": "Server certificates are issued by the FEA enterprise PKI (Federal PKI cross-certified) or AWS Private CA for internal mTLS, with 1-year validity and automated renewal.",
 "SC-23": "Session authenticity is protected by TLS, secure/HttpOnly/SameSite cookies, CSRF tokens and session invalidation on logout.",
 "SC-28": "All data at rest (EBS, S3, RDS, EFS, backups) is encrypted with AES-256 via KMS CMKs; S3 bucket policies deny unencrypted PUTs. See ESC-POAM-2026-015.",
 "SC-28(1)": "Cryptographic protection at rest uses FIPS 140-3 Level 3 validated HSMs underlying AWS KMS.",
 "SI-2": "Flaws are remediated per RA-5 SLAs: OS patches via SSM Patch Manager (monthly maintenance window, emergency patches within 72 hours for KEV), monthly golden AMI rebuilds, and vendor upgrades through the CCB. CISA KEV items are remediated per BOD 22-01 timelines.",
 "SI-2(2)": "Flaw remediation status is tracked automatically via SSM Patch Compliance, Tenable SC remediation dashboards and Security Hub, reported monthly.",
 "SI-3": "CrowdStrike Falcon NGAV/EDR is deployed on all ESC hosts with real-time scanning, machine-learning prevention and automatic content updates; Palo Alto WildFire analyzes files at the boundary; GuardDuty Malware Protection scans EBS on detection.",
 "SI-4": "ESC monitors itself and the FEA enterprise using Splunk ES, CrowdStrike Falcon, Palo Alto Threat Prevention, Tenable NNM, Amazon GuardDuty, Security Hub and Wiz. Monitoring objectives are defined in the ESC Monitoring Strategy and mapped to MITRE ATT&CK.",
 "SI-4(2)": "Real-time analysis is provided by Splunk ES correlation searches, CrowdStrike Falcon cloud analytics, and GuardDuty ML-based detections.",
 "SI-4(4)": "Inbound and outbound traffic is monitored by Palo Alto VM-Series (with SSL decryption except documented exemptions – ESC-POAM-2026-018), VPC Flow Logs, Route 53 Resolver query logs and DNS Firewall.",
 "SI-4(5)": "System-generated alerts for indicators of compromise are sent to the SOC queue (Splunk ES Incident Review) and high-severity alerts page the on-call analyst.",
 "SI-5": "The ISSO and SOC receive CISA advisories, KEV updates, vendor PSIRT notices (Splunk, CrowdStrike, Tenable, Palo Alto, CyberArk) and AWS Security Bulletins; actions are tracked in ServiceNow.",
 "SI-7": "Integrity is verified via CrowdStrike FIM, AIDE on RHEL hosts, signed AMIs and container images (cosign), CloudTrail log-file validation, and S3 Object Lock.",
 "SI-7(1)": "Integrity checks run at startup and daily (AIDE), continuously (CrowdStrike FIM), and on every deployment (image signature verification by Kyverno).",
 "SI-7(7)": "Unauthorized integrity changes generate Splunk ES notable events and are handled per the IRP.",
 "SI-10": "The ESC Portal validates all input using server-side schema validation (Pydantic), parameterized queries and output encoding; AWS WAF provides additional input filtering.",
 "SI-11": "Error messages displayed to users are generic; detailed errors are logged only to Splunk with restricted access.",
 "SI-12": "ESC information is managed and retained per NARA GRS 3.2, FEA records schedules and OMB M-21-31.",
 "SR-3": "ESC applies FEA C-SCRM processes: FedRAMP-authorized SaaS only, vendor attestation (CISA Secure Software Development Attestation Form) for COTS, SBOM collection for in-house code, and hash verification of all vendor packages. See ESC-POAM-2026-010.",
 "SR-6": "Supplier assessments are performed prior to acquisition and annually for critical suppliers (AWS, Splunk, CrowdStrike, Tenable, Palo Alto, CyberArk, Wiz).",
 "PL-2": "This SSP is developed per FEA policy and NIST SP 800-18, reviewed annually and upon significant change, and approved by the System Owner and AO.",
 "PL-8": "ESC's security architecture applies zero-trust principles (OMB M-22-09): identity-centric access with PIV, device posture via CrowdStrike Zero Trust Assessment, micro-segmented VPCs, encryption everywhere, and centralized inspection.",
 "PL-10": "The Moderate baseline from SP 800-53B was selected based on the FIPS 199 categorization.",
 "PL-11": "Tailoring decisions (e.g., AC-18/AC-19 as common controls; PE controls fully inherited; PT family addressed by the FEA privacy program) are documented in the Security Baseline workbook.",
 "SA-4(10)": "Only FIPS 201-approved products on the GSA APL are used for PIV authentication (FEA Entra ID CBA; FEA PIV card management system).",
 "SC-10": "Network connections are terminated after 15 minutes of inactivity (SSH ClientAliveInterval, PSM, ALB idle timeout 900 s for analyst sessions).",
}

FAMILY_DEFAULT = {
 "AC": "ESC enforces {t} through FEA Entra ID federation, IAM Identity Center permission sets, application RBAC and CyberArk-managed privileged access, as documented in the ESC Access Control SOP.",
 "AT": "{t} is provided by the FEA enterprise security awareness program (LMS course SAT-100, annual) with ESC-specific supplements delivered by the ISSO.",
 "AU": "ESC implements {t} using centralized collection into Splunk Enterprise with KMS-encrypted SmartStore, CloudTrail organization trail and the immutable log-archive account.",
 "CA": "ESC addresses {t} in accordance with the FEA Security Assessment & Authorization Handbook and the ESC Continuous Monitoring Plan.",
 "CM": "ESC implements {t} through infrastructure-as-code (Terraform), STIG-hardened golden AMIs, the ESC Change Control Board and AWS Config continuous compliance.",
 "CP": "ESC implements {t} per the ESC Information System Contingency Plan v1.1 with warm standby in us-gov-east-1 and AWS Backup cross-region copies.",
 "IA": "ESC implements {t} using FEA Entra ID with PIV certificate-based authentication, AWS IAM Identity Center federation and CyberArk vaulting of non-person entity credentials.",
 "IR": "ESC implements {t} per the ESC Incident Response Plan v2.0, using Splunk ES, Splunk SOAR, CrowdStrike Falcon and ServiceNow SecOps.",
 "MA": "Physical hardware maintenance is inherited from AWS GovCloud. ESC performs logical maintenance ({t}) of OS, COTS and cloud services through approved change windows, SSM Session Manager and CyberArk PSM with full session recording.",
 "MP": "ESC uses no removable media; {t} for physical storage media is inherited from AWS GovCloud (NIST SP 800-88 sanitization). Logical media is protected via KMS encryption and crypto-shredding on decommission.",
 "PE": "{t} is fully inherited from the AWS GovCloud (US) FedRAMP High P-ATO; AWS data centers implement this control for all hosting facilities. FEA reviews the AWS CRM and SOC 2/FedRAMP package annually.",
 "PL": "ESC addresses {t} as part of the FEA security planning program and this SSP.",
 "PS": "{t} is a common control provided by FEA Human Capital and Personnel Security (FEA Personnel Security Handbook); ESC verifies status before granting access.",
 "RA": "ESC implements {t} per the FEA Risk Management Framework handbook and the ESC Risk Assessment Report (2026-08).",
 "SA": "ESC implements {t} through FEA acquisition policy (FAR/FEA clauses), the ESC SDLC and GitLab-based secure development pipeline.",
 "SC": "ESC implements {t} using AWS GovCloud network controls, Palo Alto VM-Series inspection, FIPS-validated TLS and AWS KMS encryption.",
 "SI": "ESC implements {t} using CrowdStrike Falcon, Tenable, AWS SSM Patch Manager, Splunk ES and Amazon GuardDuty.",
 "SR": "ESC implements {t} via the FEA Cyber Supply Chain Risk Management (C-SCRM) Plan and FedRAMP-authorized supplier requirements.",
}

def narrative(cid, title):
    if cid in NARR:
        return NARR[cid]
    fam = cid[:2]
    if cid.endswith("-1") and "(" not in cid:
        return (f"FEA OCIO publishes the enterprise {FAMILIES[fam]} Policy (FEA Directive 4300-{fam}, rev. 2025). ESC-specific "
                f"{FAMILIES[fam].lower()} procedures are documented in the ESC {fam} SOP, reviewed annually by the ISSO and after significant changes, "
                f"and approved by the System Owner. The ISSM is designated to manage development and dissemination.")
    return FAMILY_DEFAULT[fam].format(t=title)

def control_rows():
    rows = []
    for cid, title in CONTROLS:
        st, refs = status_for(cid)
        rows.append(dict(cid=cid, title=title, fam=cid[:2], famname=FAMILIES[cid[:2]],
                         enh="Enhancement" if "(" in cid else "Base",
                         orig=origination(cid), status=st, poam=refs, narr=narrative(cid, title)))
    return rows

CONFIG_BASELINES = [
    ("ESC-BL-RHEL9-v3", "Red Hat Enterprise Linux 9.6", "DISA RHEL 9 STIG V2R5", "Packer + Ansible (RHEL9-STIG role)", "Nessus SCAP/Audit (monthly); OpenSCAP in pipeline", 26, 96.8, "CAT I: 0 / CAT II: 11 open (ESC-POAM-2026-004)", "2026-10"),
    ("ESC-BL-WS22-v2", "Windows Server 2022 Datacenter", "DISA Windows Server 2022 STIG V2R4 + MS Security Baseline", "Packer + GPO (AWS Managed AD)", "Nessus SCAP/Audit (monthly)", 9, 98.1, "CAT I: 0 / CAT II: 0 (2 approved deviations)", "2026-10"),
    ("ESC-BL-AL2023-v1", "Amazon Linux 2023 / EKS-optimized AL2023", "CIS Amazon Linux 2023 Benchmark L2 v1.0", "EC2 Image Builder (CIS component)", "Amazon Inspector CIS scans; Nessus", 4, 97.4, "0 open", "2026-10"),
    ("ESC-BL-PANOS-v2", "PAN-OS 11.2 / Panorama", "DISA Palo Alto NDM & ALG STIG", "Panorama template stack 'ESC-Base'", "Nessus PAN-OS audit; Panorama config audit", 5, 99.0, "0 open", "2026-10"),
    ("ESC-BL-EKS-v1", "Amazon EKS 1.33", "CIS Amazon EKS Benchmark v1.7 + NSA/CISA K8s Hardening", "Terraform EKS module + Kyverno policies", "Wiz K8s posture; kube-bench (CI)", 1, 95.2, "1 open (4.1.8 – bind/escalate review) tracked internally", "2026-10"),
    ("ESC-BL-AWS-v2", "AWS GovCloud accounts (8)", "CIS AWS Foundations v3.0 + AWS FSBP + NIST 800-53 r5 conformance pack", "Terraform landing-zone + SCPs + Config conformance packs", "AWS Security Hub / Config (continuous); Wiz", 8, 97.9, "Security Hub EC2.18 (ESC-POAM-2026-011)", "2026-11"),
    ("ESC-BL-SPLUNK-v2", "Splunk Enterprise 10.0 / ES 8.1", "Splunk Hardening Guide + ESC app standard (FIPS, TLS mTLS, SAML-only)", "Splunk cluster bundle / SHC deployer (GitLab)", "Splunk config checks + AppInspect", 15, 98.5, "Retention misconfiguration (ESC-POAM-2026-009)", "2026-10"),
    ("ESC-BL-VAULT-v1", "CyberArk PAM Self-Hosted 14.6", "CyberArk Vault Security Standard + DISA WS2022 STIG", "CyberArk hardening scripts + GPO", "Nessus; CyberArk Health Check", 2, 99.3, "0 open", "2026-10"),
    ("ESC-BL-TENABLE-v1", "Tenable SC 6.6 / Nessus 10.9", "Vendor hardening guide + RHEL 9 STIG", "Ansible role", "Nessus self-audit", 6, 97.0, "JDK version (ESC-POAM-2026-007)", "2026-10"),
]

DEVIATIONS = [
    ("DR-ESC-001", "ESC-BL-WS22-v2", "WN22-CC-000210 (Windows Defender SmartScreen)", "Not applicable – CyberArk PSM hosts run hardened Edge only for PSM connectors; SmartScreen conflicts with PSM web connectors.", "CrowdStrike NGAV and AppLocker allow-list compensate.", "Approved – ISSM 2026-07-22"),
    ("DR-ESC-002", "ESC-BL-WS22-v2", "WN22-00-000200 (Windows Server Backup operators)", "CyberArk Vault requires dedicated backup user per vendor architecture.", "Account vaulted with dual control; monitored in Splunk.", "Approved – ISSM 2026-07-22"),
    ("DR-ESC-003", "ESC-BL-SPLUNK-v2", "Syslog over TLS required", "17 legacy field-office devices send UDP/514 (see ESC-POAM-2026-005).", "Restricted listener, private MACsec circuits.", "Pending AO"),
    ("DR-ESC-004", "ESC-BL-RHEL9-v3", "RHEL-09-215015 (remove tftp-client) – N/A", "Package not installed in ESC AMI; finding false positive in older plugin.", "Verified by rpm -q.", "False Positive – ISSO 2026-10-12"),
    ("DR-ESC-005", "ESC-BL-PANOS-v2", "SSL decryption of all egress", "Certificate pinning for Splunkbase & Tenable feed (OR-ESC-001).", "FQDN allow-list, App-ID, WildFire and hash verification.", "Approved – AO 2026-08-20"),
]
