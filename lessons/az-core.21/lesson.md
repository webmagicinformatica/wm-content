# Microsoft Defender for Cloud: secure score, recommendations and workload protection

You've built a handful of virtual machines, a storage account and a database. Is any storage account open to the internet? Is a VM missing patches? Is someone trying to guess a password right now? Checking all of that by hand doesn't scale. **Microsoft Defender for Cloud** does it for you.

## What Defender for Cloud is

**Microsoft Defender for Cloud** is a **cloud-native application protection platform (CNAPP)**. It helps you **assess**, **secure** and **protect** workloads running in **Azure**, **on-premises** and in **other clouds** (Amazon Web Services and Google Cloud).

It does two broad jobs:

| Job | What it does | Cost |
|---|---|---|
| **Cloud security posture management (CSPM)** | Continuously assesses your resources, shows recommendations and a secure score | **Foundational CSPM is free** and on by default |
| **Cloud workload protection (Defender plans)** | Detects threats against specific workloads and raises security alerts | **Paid**, enabled per workload |

## Secure score and recommendations

Defender for Cloud checks your resources against security best practice and lists **recommendations**, such as "Storage accounts should restrict network access" or "Machines should have vulnerability findings resolved". Each recommendation explains the risk and how to fix it, and many have a **Fix** button.

The **secure score** sums up your posture as a **percentage**. Fixing recommendations raises the score. It's a quick way to see whether security is improving over time and to decide what to fix first.

## Regulatory compliance

The **regulatory compliance dashboard** shows how your resources measure against standards. The default is the **Microsoft cloud security benchmark**; you can add others, such as ISO 27001 or PCI DSS, to see which controls pass and which fail.

## Defender plans

When you need threat detection, you turn on **Defender plans** for specific workloads, including:

- **Defender for Servers**: threat detection and vulnerability assessment for Windows and Linux machines.
- **Defender for Storage**: detects unusual access and malware uploads.
- **Defender for SQL** (databases): detects SQL injection and suspicious activity.
- **Defender for Containers**: protects Kubernetes clusters and container images.
- **Defender for App Service** and **Defender for Key Vault**, and more.

When a plan detects a threat, it raises a **security alert** with details and suggested steps.

## Hybrid and multicloud

- **Azure Arc** brings **on-premises** and other-cloud servers into Azure so Defender for Cloud can assess and protect them.
- **Connectors** bring **AWS** and **Google Cloud** accounts in, so you see one view across clouds.

## A worked example

1. A team opens Defender for Cloud and sees a secure score of 48%.
2. The top recommendation says a storage account allows public network access; they restrict it with the Fix button.
3. They enable **MFA** for owners as recommended. The score climbs over the next day.
4. They turn on **Defender for Servers** for production VMs, and get an alert when someone tries a brute-force sign-in.
5. They connect their AWS account, so all their clouds appear in one dashboard.

## Try it

1. In the Azure portal, search for **Microsoft Defender for Cloud**.
2. Open **Overview** to see your secure score (it can take up to a day to appear on a new subscription).
3. Open **Recommendations** and read one. Don't enable paid plans in a practice subscription unless you mean to.

## Exam tips

- Defender for Cloud protects **Azure, on-premises and multicloud** (AWS, Google Cloud).
- **Secure score** and recommendations come from **free** foundational CSPM.
- **Defender plans** (paid) add **threat detection** per workload.
- Don't confuse it with **Azure Advisor**, which gives broader best-practice advice, including cost and performance.

## Key terms

- **CSPM**: cloud security posture management.
- **Secure score**: a percentage measure of security posture.
- **Security alert**: a notification of a detected threat.
