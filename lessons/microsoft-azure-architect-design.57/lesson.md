# Case study walkthrough: a full design across all four domains

The AZ-305 exam includes case studies: a long description of a company, its current environment and its requirements, followed by several questions. The skill is reading the requirements carefully and matching each one to a design decision. This walkthrough does that for one company, across all four domains.

## The scenario

**Contoso Manufacturing** has two datacentres in Germany and the Netherlands, **Active Directory** with 4,000 users, **SQL Server** databases, Windows **file servers** in 12 plants, a public **web shop** and **IoT telemetry** from factory machines. Requirements:

1. All customer and employee data must stay in the **EU**.
2. Users sign in with their existing accounts; admin access must be **just in time**.
3. Sign-ins from unmanaged devices need **phishing-resistant MFA**.
4. The web shop must survive a **region failure** with an **RTO of 1 hour** and an **RPO of 5 minutes**; internal systems can accept an RTO of 8 hours.
5. Plants keep fast access to files; the datacentres will close within 18 months.
6. Orders must never be lost, even when the order service is down.
7. Partners call the shop through **APIs** with quotas.
8. Minimise administrative effort and cost where requirements allow.

## Identity and governance (domain 1)

- **Microsoft Entra Cloud Sync** with **password hash sync** (Cloud Sync first for new deployments): users keep their accounts (req. 2).
- **Conditional Access**: require **phishing-resistant MFA** (passkeys, Windows Hello for Business) for unmanaged devices (req. 3).
- **Privileged Identity Management** for just-in-time admin roles, with **access reviews** (req. 2).
- **Azure landing zones** with management groups; **Azure Policy** for **allowed locations** (EU regions only) and required tags (req. 1).
- A **Log Analytics** workspace in the EU, with diagnostic settings deployed by policy and **Microsoft Sentinel**.

## Data (domain 2)

- Web shop database: **Azure SQL Database Business Critical**, with zone redundancy, for the lowest latency and the least administration; General Purpose with zone redundancy would be the cheaper choice if latency allowed it.
- Plant files: **Azure Files** with **Azure File Sync**, keeping a cache on a small server in each plant (req. 5).
- Telemetry: **Azure Event Hubs** into **Microsoft Fabric Real-Time Intelligence** for dashboards and analysis.
- Historic data and exports: Blob Storage with lifecycle rules.

## Business continuity (domain 3)

- Define **RTO and RPO per tier**: the shop is tier 1; internal apps tier 2 (req. 4).
- Shop database: a **failover group** to a second EU region (RPO in seconds, well within 5 minutes).
- **Azure Backup** with **immutable vaults** and soft delete for VMs, SQL and Azure Files.
- Remaining VMs that can't move to PaaS yet: **Azure Site Recovery** to the paired region, meeting the 8-hour RTO.

## Infrastructure (domain 4)

- The shop's services run on **Azure Container Apps** (serverless containers, less to manage than AKS) in two regions (req. 8).
- Orders go through **Azure Service Bus** queues, so orders wait safely if the order service is down (req. 6).
- **Azure API Management** publishes partner APIs with subscription keys and **rate-limit and quota** policies (req. 7).
- **Hub-and-spoke** networking with **Azure Firewall** in each hub; **ExpressRoute** to the datacentres during migration, with a **site-to-site VPN** as backup.
- **Azure Front Door Premium** with **WAF** routes customers to the healthy region (req. 4).
- Migration: **Azure Migrate** for discovery and server moves, **Azure Database Migration Service** for SQL Server, the Managed Instance link where a database needs instance features.

## The review

Check the design against the **Well-Architected** pillars: reliability (two regions, failover groups, Front Door), security (Conditional Access, PIM, WAF, private endpoints), cost (Container Apps, serverless where possible, reservations for steady VMs, Hybrid Benefit), operational excellence (landing zones, policy, IaC), performance (Business Critical, caching). Record the **trade-offs**: a second active region roughly doubles shop compute cost, accepted for the RTO; Fabric adds a new platform for the data team.

## How to read a case study in the exam

- Read the **requirements** first, then the current environment.
- Underline the **clue words**: "must", "minimise", "no code changes", "at all times".
- Map each requirement to **one decision**, and check you haven't broken another requirement.
- You can't go back to a case study once you leave it, so answer all its questions in one pass.

## Try it

1. Without looking at the design above, take the eight requirements and write your own choice for each on paper.
2. Compare with the walkthrough. For each difference, write which requirement decides it.
3. Draw the architecture in any diagram tool, showing regions, hubs and spokes.
4. Nothing to clean up: no Azure resources are created.

## Exam tips

- Map **every requirement** to a decision; the wrong answers usually ignore one.
- "Minimise administrative effort" favours **PaaS and serverless**.
- "Must never lose" messages means a **queue** (Service Bus).
- Data residency means **Azure Policy allowed locations** and EU-only regions, pairs included.

## Key terms

- **Case study:** an exam scenario with several related questions.
- **Requirement mapping:** linking each requirement to a design decision.
- **Tier:** a group of workloads with the same RTO and RPO.
- **Trade-off:** a cost or limitation accepted to meet a requirement.
- **Well-Architected review:** checking a design against the five pillars.
