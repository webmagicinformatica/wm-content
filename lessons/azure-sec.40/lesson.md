# Defender for Servers settings: endpoint detection and response, vulnerability assessment and agentless scanning

You've enabled Defender for Servers Plan 2 on a subscription. A week later, someone asks three questions. Would we see ransomware starting on a VM? Which VMs have a critical vulnerability? Is anyone leaving passwords in files on disk? The answers depend on the components you switched on, and on knowing where each one reports.

## The settings page

In **Defender for Cloud > Environment settings > your subscription > Defender plans**, select **Settings** on the Servers row. The **Settings and monitoring** page lists the plan's components. The names shift a little over time, but you'll find:

| Component | What it does |
|---|---|
| **Endpoint protection** | Provisions Microsoft Defender for Endpoint (EDR) |
| **Vulnerability assessment for machines** | Microsoft Defender Vulnerability Management, through the Defender for Endpoint sensor |
| **Agentless scanning for machines** | Disk snapshot scanning, no agent needed |
| **File integrity monitoring** | Change tracking for files and registry keys (Plan 2) |
| **Guest Configuration agent** | Deploys the Azure Machine Configuration extension for OS baseline checks |

Agentless scanning is on by default with Plan 2, and Defender Vulnerability Management is on by default for machines that have the Defender for Endpoint extension. File integrity monitoring isn't on by default.

## Endpoint detection and response

With **Endpoint protection** on, Defender for Cloud deploys the Defender for Endpoint sensor to supported servers. That gives you endpoint detection and response (EDR): the sensor records process, file, network and registry activity and raises alerts on attacker behaviour.

Alerts appear in Defender for Cloud, and they are correlated into **incidents in Defender XDR** in the Microsoft Defender portal. From there you can let **automated investigation** examine the evidence and propose remediation, and you can **isolate a device**: cut it off from the network, except for its connection to Defender, while you investigate.

## Vulnerability assessment

Vulnerability assessment for machines is **Microsoft Defender Vulnerability Management**. It's built in: no extra licence and no separate agent, because it uses the Defender for Endpoint sensor or agentless scanning. The old Qualys-based scanner is retired. If you already pay for another scanner, you can **bring your own vulnerability assessment** solution; check the current documentation for supported partners.

Findings appear in the recommendation **Machines should have vulnerability findings resolved**. Open it to see each CVE, the affected machines and the fix.

## Agentless scanning

Agentless scanning needs **Defender for Servers Plan 2** or **Defender CSPM**. It works like this:

1. Defender for Cloud takes a **snapshot** of the OS and data disks.
2. It analyses the snapshot **out of band**, in an isolated scanning environment in the same region. The VM isn't touched and performance isn't affected.
3. It sends the metadata to the scanning engines and deletes the snapshot, typically within minutes.

It finds **software inventory**, **vulnerabilities**, **plain-text secrets** and, with Plan 2 only, **malware**. Scans run once every 24 hours on a fixed schedule, and only for machines that are running at the time.

Limits to know:

- Azure VMs with up to 14 disks and a combined size of 4 TB or less are scanned fully; above 4 TB only the OS disk is.
- Ultra disks, Premium SSD v2 and AKS ephemeral OS disks aren't supported.
- Disks with **customer-managed keys** are supported once you give the scanner, **Microsoft Defender for Cloud Servers Scanner Resource Provider**, access to the key: **Get**, **Wrap Key** and **Unwrap Key** in access policies, or the **Key Vault Crypto Service Encryption User** role with Azure RBAC.

Agentless scanning also works on AWS EC2 and GCP instances through their connectors. Check the current documentation for how to exclude specific machines.

## File integrity monitoring

File integrity monitoring (FIM) tracks changes to OS files, registry keys and application files, which compliance standards such as PCI DSS often require. It now uses the **Defender for Endpoint** sensor (near real time) and agentless scanning (every 24 hours). You choose a Log Analytics workspace for the change events. Older FIM based on the Log Analytics agent or Azure Monitor Agent must be migrated.

## Where results show

- **Recommendations**: vulnerability findings, EDR configuration, secrets found on machines.
- **Inventory**: each machine with its plan, agents and software.
- **Attack paths** (with Defender CSPM): a vulnerable, internet-exposed VM becomes a step on a path to sensitive data.
- **Security alerts** and **Defender XDR incidents** for threats.

## Worked example

A Linux VM, `vm-api01`, has a customer-managed key on its disks.

1. On Settings and monitoring, confirm Endpoint protection, Vulnerability assessment and Agentless scanning are **On**.
2. In the key vault (Azure RBAC), give the scanner the **Key Vault Crypto Service Encryption User** role.
3. Next day, **Machines should have vulnerability findings resolved** lists `vm-api01` with a critical OpenSSL CVE.
4. The secrets recommendation shows an SSH private key in a home directory.
5. You patch, delete the key, and both findings clear after the next scan.

## Try it

1. In a test subscription with Plan 2, open **Settings and monitoring** for Servers and note which components are on.
2. Open **Recommendations** and search for "vulnerability findings".
3. Open **Inventory**, filter to virtual machines and check the agent and plan columns.
4. Clean up: if you enabled Plan 2 only for this, set Servers back to **Off**.

## Exam tips

- Vulnerability assessment is **Defender Vulnerability Management**: built in, no extra licence; Qualys is retired.
- Agentless scanning uses **disk snapshots**, needs Plan 2 or Defender CSPM; malware scanning needs Plan 2.
- CMK disks: give the scanner access to the key.
- Isolate a device and investigate incidents in the **Defender portal**.

## Key terms

- **EDR**: endpoint detection and response, behaviour-based threat detection on the machine.
- **Out-of-band scan**: analysis of a disk snapshot outside the running VM.
- **FIM**: file integrity monitoring.
