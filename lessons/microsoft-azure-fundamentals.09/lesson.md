# Security, governance and manageability benefits of the cloud

A hospital group wants to move to the cloud, but it has strict rules: patient data must be protected, every system must meet health regulations, and a small IT team must manage hundreds of servers. Three questions follow. Is it **secure**? Can we **govern** it? Can we **manage** it? The exam lists all three as **benefits of using cloud services**.

## Governance

**Governance** means making sure your cloud resources follow your **corporate standards** and **regulatory requirements**. The cloud helps in several ways:

- **Templates** let you deploy resources the same, approved way every time, so new environments start compliant.
- **Policies** can check every resource against your rules, and **block** or **flag** anything that breaks them, such as a resource in an unapproved region or a storage account open to the internet.
- **Auditing** shows which resources don't comply, and many issues can be **fixed automatically**.
- Cloud providers offer **compliance offerings** and **audit reports** for standards such as ISO 27001 and many industry and national regulations, which help you prove compliance.

## Security

Cloud services let you **choose how much security you manage yourself**:

- With **IaaS**, you get the **most control**: you manage the operating system, patching and software, and configure security exactly as you want.
- With **PaaS** and **SaaS**, the provider handles **patching** and maintenance of more of the stack, so there's less for you to keep up to date, and fewer places to make mistakes.

The provider also brings security that's hard for one organisation to match:

- **Physical security** of datacenters: guards, cameras, access controls and secure disposal of disks.
- **Patching and updates at scale** for the platform.
- **Built-in protection** against **distributed denial-of-service (DDoS)** attacks at the platform level, with extra protection available to buy.
- Security tools that watch for threats and recommend improvements.

Remember the **shared responsibility model**: the provider secures the cloud's infrastructure, and you secure your data, identities and access.

## Manageability

Manageability comes in two kinds.

### Management of the cloud

This is about managing **your resources**, and the cloud does a lot automatically:

- **Autoscale** resources up and down with demand.
- **Deploy** resources from **preconfigured templates**, so you don't build by hand.
- **Monitor** the health of resources and get **alerts** when something needs attention.
- **Automatically replace** failed resources.

### Management in the cloud

This is about **how** you manage, and you have choices:

- The **web portal**, with point-and-click management.
- A **command-line interface (CLI)** for scripts.
- **APIs**, so your own tools and code can manage resources.
- **PowerShell**, for people who prefer its scripting.

All of them manage the same resources, so each person or team can use what suits them.

## A worked example

1. The hospital group uses **templates** to deploy every new environment the same approved way, and **policies** that block resources outside its approved regions (**governance**).
2. It moves its patient portal to **PaaS**, so the provider patches the platform; it keeps control of patient data and staff access (**security**).
3. **Autoscale** handles busy clinic hours, **alerts** warn the team of problems, and failed instances are replaced automatically (**management of the cloud**).
4. Administrators use the **portal** for one-off tasks and **scripts** for repeatable ones (**management in the cloud**).

## Exam tips

- **"Meet regulatory standards"** or **"enforce corporate policies"** = **governance**.
- **"Choose how much security you manage"**, **"provider patches the platform"**, **"DDoS protection"** = **security**.
- **"Manage with a script"**, **"portal, CLI, API or PowerShell"**, **"autoscale and alerts"** = **manageability**.

## Key terms

- **Governance**: keeping resources within standards and regulations.
- **DDoS attack**: flooding a service with traffic to make it unavailable.
- **Manageability**: how easily you can deploy, monitor and control resources.
