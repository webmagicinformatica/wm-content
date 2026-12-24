# Network and data protection: VPC, VPN, Interconnect, Cloud Armor, IAP, Sensitive Data Protection and Confidential Computing

An online travel agency runs its booking site on Google Cloud. Customers arrive from the internet, staff need internal
tools, the head office has to reach cloud systems, and the databases hold passport numbers. Each of those paths and
places needs a different kind of protection. Google Cloud offers a product for each, and the skill is knowing which one
solves which problem.

## Your private network: VPC and firewall rules

A **Virtual Private Cloud (VPC)** is your own private network on Google Cloud. Your VMs, containers and databases
connect inside it, separated from other customers. **VPC firewall rules** allow or deny traffic to and from resources,
based on where it comes from, where it goes and which ports and protocols it uses. A common rule: allow web traffic to
the web servers only, and nothing from the internet to the databases.

## Connecting your own sites: Cloud VPN and Cloud Interconnect

- **Cloud VPN** creates **encrypted tunnels over the internet** between your network (an office or data centre) and your
  VPC. It is quick to set up and suits moderate traffic.
- **Cloud Interconnect** provides **dedicated private connections** between your network and Google, not over the public
  internet. It suits high bandwidth and predictable performance, for example a data centre moving large amounts of data
  every day.

## Protecting web applications: Cloud Armor

**Cloud Armor** protects applications that sit behind Google Cloud's load balancers. It defends against **DDoS** attacks
at Google's network edge and acts as a **web application firewall (WAF)**, blocking common attacks such as SQL injection
and cross-site scripting. You can also block or allow traffic by location or address, and limit request rates.

Cloud Armor is not the same as VPC firewall rules: Cloud Armor inspects web requests arriving from the internet at the
edge; VPC firewall rules control network traffic to and from resources inside your network.

## Access to applications: Identity-Aware Proxy

**Identity-Aware Proxy (IAP)** gives **zero-trust access** to applications and VMs. Instead of joining a VPN, a user
signs in, and IAP checks their identity (and, with the right setup, their device and context) before letting each
request through. Staff can use internal tools from anywhere, and the tools are never exposed openly to the internet.

## Who can do what, and the record of it: IAM and Cloud Logging

- **Identity and Access Management (IAM)** controls **who can do what on which resource**, by granting roles to users,
  groups and service accounts.
- **Cloud Logging** collects logs, including **audit logs** that record who did what, where and when. They are how you
  investigate an incident and prove compliance.

## Protecting the data itself

- **Sensitive Data Protection** discovers, classifies and protects sensitive data such as names, card numbers and ID
  numbers. It can **mask** or **tokenise** values so data can be used for analytics or AI without exposing them.
- **Certificate Manager** obtains, deploys and renews **TLS certificates**, which make HTTPS connections encrypted and
  trusted, so certificates don't expire unnoticed.
- **Confidential Computing** protects **data in use**. Confidential VMs keep data **encrypted in memory** while it is
  being processed, completing the picture with encryption **at rest** (on by default) and **in transit**.

## Summary table

| Problem | Product |
|---|---|
| A private network with traffic rules | VPC and VPC firewall rules |
| Encrypted link over the internet to an office | Cloud VPN |
| Dedicated, high-bandwidth private link | Cloud Interconnect |
| DDoS and web attacks on a public site | Cloud Armor |
| Staff access to internal apps without a VPN | Identity-Aware Proxy |
| Who can do what | IAM |
| Who did what | Cloud Logging (audit logs) |
| Find and mask personal data | Sensitive Data Protection |
| Manage TLS certificates | Certificate Manager |
| Protect data while it is processed | Confidential Computing |

## A worked example

The travel agency puts **Cloud Armor** in front of its booking site to absorb DDoS attacks and block SQL injection.
Its web and database servers sit in a **VPC** with firewall rules that let only the web tier reach the databases. Head
office connects over **Cloud Interconnect**; a small regional office uses **Cloud VPN**. Staff open the admin portal
through **IAP**. **IAM** roles limit who can change the databases, and **audit logs** record every change. **Sensitive
Data Protection** masks passport numbers before data reaches analysts, **Certificate Manager** keeps HTTPS certificates
current, and fraud scoring runs on **Confidential VMs**.

## Try it

1. Copy the summary table and cover the right-hand column.
2. For each problem, write the product from memory.
3. Check your answers, then write one real situation where you would use each product you missed.

## Exam tips

- **Cloud Armor** protects web apps from DDoS and web attacks at the edge; it is **not** a VPC firewall.
- **Cloud VPN** is encrypted over the internet; **Cloud Interconnect** is dedicated and private.
- **IAP** gives zero-trust access to apps **without a VPN**.
- **Confidential Computing** protects data **in use**; Sensitive Data Protection finds and masks sensitive data.

## Key terms

- **VPC**: a private network on Google Cloud.
- **WAF**: web application firewall, which filters web requests for attacks.
- **Zero-trust access**: checking identity and context on every request rather than trusting the network.
- **Data in use**: data being processed in memory.
- **TLS certificate**: a credential that enables encrypted, trusted HTTPS connections.
