# Defender Vulnerability Management for Azure VMs and Defender External Attack Surface Management

A penetration tester sends you a report. The first finding is not on any of your patched VMs. It is `old-promo.contoso.com`, a marketing site from three years ago, still running on a forgotten host with an expired certificate. Your VM scanner never saw it because nobody knew it existed. You need two views: **inside-out**, the vulnerabilities on machines you know about, and **outside-in**, everything on the internet that belongs to you.

## Defender Vulnerability Management in Defender for Servers

**Microsoft Defender Vulnerability Management (MDVM)** is the vulnerability assessment built into **Defender for Servers**. It replaced the retired Qualys-based option. It finds vulnerabilities in two ways:

- **Agent-based**, through **Microsoft Defender for Endpoint**. MDVM is enabled by default on machines with the Defender for Endpoint extension, in Plan 1 and Plan 2.
- **Agentless**, in **Plan 2**. Defender for Cloud snapshots the VM's disks and scans them, with nothing installed. Agentless scanning is on by default when you enable Plan 2.

In **Environment settings > (subscription) > Defender plans > Servers > Settings**, you check that the **vulnerability assessment** component is on and uses Defender Vulnerability Management, and that **agentless scanning** is on.

### What MDVM gives you

- **Software inventory**: every application and version on each machine.
- **Weaknesses**: the CVEs that affect that software, with severity and exploit information.
- **Security recommendations**: grouped fixes, such as "Update Contoso Web Server to a fixed version", ranked by exposure.
- **Remediation requests**: tickets you raise from a recommendation, with a due date, to track the fix (they can create Intune tasks when Intune is connected).

**Premium capabilities** are included with **Defender for Servers Plan 2**, and are used in the Defender portal: **security baselines assessment** (benchmarks such as CIS), **browser extensions** assessment, and **certificate inventory** (find expiring or weak certificates), among others.

### Where to view and export

- **Defender portal > Vulnerability management**: dashboard, recommendations, inventories, weaknesses, remediation.
- **Defender for Cloud > Recommendations**: the recommendation **Machines should have vulnerability findings resolved**, with findings per VM.
- Export: query findings with Azure Resource Graph, stream them with **continuous export**, or use advanced hunting tables such as `DeviceTvmSoftwareVulnerabilities`.

## Defender External Attack Surface Management (EASM)

**Microsoft Defender External Attack Surface Management (Defender EASM)** is an **Azure resource** you create in a subscription. It continuously discovers and maps your **internet-facing** infrastructure, the way an attacker would.

### Discovery from seeds

You give EASM **discovery seeds**: known legitimate assets such as **domains**, **IP blocks**, **hosts**, **email contacts**, **ASNs** (autonomous system numbers) and **WHOIS organizations**. EASM finds strong connections to those seeds, then recurses to build your attack surface: subdomains, IP addresses, web pages, SSL certificates and third-party dependencies.

### Inventory states

| State | Meaning |
|---|---|
| **Approved** | Confirmed as yours; fully monitored. The default view |
| **Candidate** | Possibly yours; review it |
| **Dependency** | Third-party infrastructure your assets rely on |
| **Monitor only** | Relevant, but not directly managed by you |
| **Requires investigation** | Ownership is unclear |

### Dashboards

- **Attack surface summary** and **attack surface priorities** (high, medium, low).
- **Security posture**: CVE exposure on discovered hosts, open ports, expired certificates.
- **OWASP Top 10**, **CWE Top 25** and **GDPR compliance** dashboards.

### Data and cost

**Data connections** send EASM data to a **Log Analytics** workspace (for Microsoft Sentinel) or to **Azure Data Explorer**. EASM is billed per **billable asset** in your inventory; check the current pricing page. Access uses Azure roles: Owner or Contributor to manage, Reader to view.

### Why EASM matters

Attackers scan the internet constantly. **Shadow IT**, **forgotten subdomains**, test sites and **expired certificates** are often the first thing they find, and they are invisible to tools that only scan known VMs.

## Worked example

Contoso creates a Defender EASM resource with seeds `contoso.com`, its IP block `203.0.113.0/24` and its WHOIS organization.

1. Discovery returns 340 assets. `old-promo.contoso.com` appears as **Candidate**, on an IP outside Azure.
2. The security posture dashboard shows that host with an expired certificate and a web server version with a critical CVE.
3. The team approves the asset, so it is monitored, then decommissions the site and removes the DNS record.
4. Inside Azure, MDVM shows `vm-web01` missing a fix for a critical CVE. A remediation request goes to the server team with a two-week due date.
5. A data connection sends EASM data to the Log Analytics workspace, so a Sentinel rule alerts when a new Candidate host appears.

## Try it

1. On a test subscription with Defender for Servers, open **Defender plans > Servers > Settings** and confirm vulnerability assessment and agentless scanning.
2. In the Defender portal, open **Vulnerability management > Recommendations** and pick one.
3. Optional: create a Defender EASM resource with one domain you own as a seed (check the trial terms and pricing first), and review the Candidate assets.
4. Clean up: delete the EASM resource and turn off any plan you enabled only for this.

## Exam tips

- Vulnerability assessment for VMs is **Defender Vulnerability Management**; agentless scanning needs **Defender for Servers Plan 2**.
- Security baselines assessment, browser extensions and certificate inventory are **premium** MDVM capabilities, included with **Plan 2**.
- "Unknown internet-facing assets", "shadow IT" or "forgotten subdomains" point to **Defender EASM**, which starts from **seeds**.
- EASM data reaches Sentinel through a **data connection** to Log Analytics.

## Key terms

- **Discovery seed**: a known asset EASM starts from.
- **Candidate**: a discovered asset not yet confirmed as yours.
- **Remediation request**: a tracked fix raised from an MDVM recommendation.
