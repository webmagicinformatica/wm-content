# Security foundations: shared responsibility, Security Command Center and VPC Service Controls

An engineer's laptop is stolen, and with it a valid credential for your project. Google's data centres were never at risk, and your data is encrypted. Yet the thief could still copy your customer table to their own bucket, because to Google Cloud that looks like a normal, authorised request. Security in the cloud is a partnership: Google builds and guards the bank; you choose who gets keys to your safe deposit box and what you keep in it.

## Shared responsibility, or shared fate

Google secures the **infrastructure**: data centres, hardware, the network and the services it runs. You secure what you put on top: **identities and access**, **configuration**, your **data** and your **code**.

Where the line falls depends on the service:

- **IaaS** (Compute Engine): you also patch the operating system and secure everything inside the VM.
- **PaaS** (Cloud Run, App Engine): Google runs the platform; you secure your code, configuration and access.
- **SaaS** (Google Workspace): you mostly manage users, access and data settings.

Google calls its approach **shared fate**: besides doing its part, it provides secure defaults, blueprints and tools to help you do yours.

## Security by default

- Data is **encrypted at rest** and **in transit** within Google's network, with no setup.
- **Titan** security chips establish a hardware root of trust for Google's servers.
- Google maintains **hardened images** for VMs and GKE nodes.
- **Shielded VMs** use secure boot, a virtual trusted platform module and integrity monitoring to detect boot-level tampering.
- **Confidential VMs** keep data encrypted even **in use**, in memory, with hardware-based protection.

## Security Command Center

**Security Command Center (SCC)** is Google Cloud's central security and risk service. It provides:

- An **asset inventory** of your resources.
- **Misconfiguration findings** from **Security Health Analytics**, such as a public bucket, an open firewall port or a service account key.
- **Vulnerability findings**, such as known vulnerabilities in VMs and container images.
- **Threat findings**, such as crypto-mining or unusual access.
- **Attack path simulation**, showing how an attacker could reach your valuable resources, so you fix the riskiest issues first.

SCC comes in **Standard**, **Premium** and **Enterprise** tiers with increasing features; check the documentation and pricing page for what each includes.

## VPC Service Controls

IAM answers "who may do this?". It can't stop someone who **has** valid credentials. **VPC Service Controls** adds a second line: a **service perimeter** around projects that stops data leaving Google APIs such as **Cloud Storage** and **BigQuery**.

- Inside the perimeter, services and clients can use the protected APIs normally.
- A request that would move data across the perimeter, such as copying to a bucket in an outside project, is **blocked even with valid credentials**.
- **Access levels** allow specific requests from outside, for example from your corporate IP range or managed devices.
- **Dry-run mode** logs what would be blocked without blocking it, so you can test a perimeter before enforcing it.

## More layers

- **Cloud Armor** adds **web application firewall** (WAF) rules and **DDoS** protection to external load balancers.
- **Identity-Aware Proxy (IAP)** lets users reach an app or a VM based on their **identity** and context, instead of a VPN or a public IP.
- **Sensitive Data Protection** finds personal data, such as card numbers, and can mask or de-identify it.
- **Cloud Audit Logs** are the record of **who did what, where and when**.

## A starter checklist

1. **Organization policies** for guardrails, such as no service account keys and no public buckets.
2. **Groups** and **least privilege**: grant roles to groups, with the narrowest roles that work.
3. **No keys**: use attached service accounts, impersonation and workload identity federation.
4. **Private networking**: private IPs, Cloud NAT, IAP for admin access.
5. **CMEK** where regulations require you to control encryption keys.
6. **Logging and alerts**: audit logs kept and routed, alerts on risky changes.
7. **SCC findings reviewed** regularly, and fixed in order of risk.

## Worked example

A company puts its analytics projects in a VPC Service Controls perimeter that restricts Cloud Storage and BigQuery, first in dry-run mode. After a week of logs shows no legitimate traffic would be blocked, it enforces the perimeter. Later, a stolen credential is used to copy a table to an outside bucket; the request is denied and the attempt appears in the audit logs. Meanwhile, SCC flags a service account key; the team deletes it and adds an organization policy that blocks new keys.

```bash
gcloud scc findings list projects/my-project --filter="state=\"ACTIVE\""
gcloud access-context-manager perimeters dry-run create data-perimeter \
    --policy=POLICY_ID --perimeter-title="Data perimeter" --perimeter-type=regular \
    --perimeter-resources=projects/123456789012 \
    --perimeter-restricted-services=storage.googleapis.com,bigquery.googleapis.com
```

## Try it

1. Open **Security > Security Command Center** in the console and look at the **Findings** page. If SCC is not activated, read the activation options without enabling a paid tier.
2. Filter findings by **Security Health Analytics** and open one to read its explanation and recommended fix.
3. Open **Compute Engine > VM instances**, select a VM's details, and find its Shielded VM settings.
4. Nothing to clean up, as nothing was created.

## Exam tips

- Google secures the infrastructure; you secure identities, configuration, data and code. Your share grows from SaaS to PaaS to IaaS.
- Stopping data exfiltration from Cloud Storage or BigQuery even with valid credentials: VPC Service Controls.
- Central view of misconfigurations, vulnerabilities and threats: Security Command Center.
- Web attacks and DDoS at the load balancer: Cloud Armor; identity-based app access without a VPN: IAP.

## Key terms

- **Shared fate**: Google's model of shared responsibility plus active help.
- **Security Health Analytics**: SCC's misconfiguration scanner.
- **Service perimeter**: a VPC Service Controls boundary around projects.
- **Access level**: a condition that allows requests into a perimeter.
- **Confidential VM**: a VM that encrypts data in use.
