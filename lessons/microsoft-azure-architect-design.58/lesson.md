# Final review: the design decisions that come up most

AZ-305 asks you to choose, again and again, between services that look similar. Most questions turn on a small set of decisions and a handful of clue words. This review collects them by domain, so you can check your recall before booking the exam.

## Domain 1: identity, governance and monitoring (25–30%)

| Requirement | Decision |
|---|---|
| Admin rights only when needed, with approval | **Privileged Identity Management** |
| Confirm regularly that people still need access | **Access reviews** |
| Bundle access for a project, with expiry, for guests too | **Entitlement management access packages** |
| MFA only in risky or unmanaged situations | **Conditional Access** |
| Sync on-premises AD users, new deployment | **Entra Cloud Sync** (Connect Sync for features Cloud Sync lacks) |
| An app needs to reach Azure resources without secrets | **Managed identity** |
| Secrets for apps, least privilege | **Key Vault with Azure RBAC** |
| How many log workspaces | **As few as possible**, split for sovereignty or separation |
| Collect resource logs everywhere | **Diagnostic settings deployed by Azure Policy** |
| Fix non-compliant resources automatically | Policy **DeployIfNotExists** or **Modify** with remediation |

## Domain 2: data storage (20–25%)

| Requirement | Decision |
|---|---|
| Least admin effort for a new relational app | **Azure SQL Database** |
| SQL Agent, cross-database queries, no code change | **SQL Managed Instance** |
| OS access or unsupported features | **SQL Server on an Azure VM** |
| Intermittent use; hundreds of tenants; 50 TB | **Serverless**; **elastic pool**; **Hyperscale** |
| Global NoSQL with guaranteed latency | **Cosmos DB**, high-cardinality partition key |
| Users see their own writes | **Session** consistency |
| Rarely read, kept for years | **Lifecycle** rules to cold or archive |
| Survive zone and region failure | **GZRS** (RA-GZRS for reads) |
| Nobody may alter records | **Locked immutability policy** |
| Orchestrate data movement; Spark at scale | **Data Factory** or **Fabric Data Factory**; **Azure Databricks** |

## Domain 3: business continuity (15–20%)

| Requirement | Decision |
|---|---|
| Set targets | **RTO** (how long down) and **RPO** (how much data lost), per tier |
| Back up VMs, SQL, files, protected from ransomware | **Azure Backup**, **immutable vaults**, soft delete, MUA |
| Replicate VMs to another region | **Azure Site Recovery** |
| Restore a database to a moment last week | **Point-in-time restore** (up to 35 days) |
| Keep database backups for years | **Long-term retention** |
| Restore a database in another region, hours of RPO accepted | **Geo-restore** |
| Automatic database failover between regions, one endpoint | **Failover groups** |
| Survive a datacentre failure | **Availability zones** |

## Domain 4: infrastructure (30–35%)

| Requirement | Decision |
|---|---|
| Choose compute | The **decision tree**: control needed (VMs), containers (Container Apps or AKS), events (Functions), web apps (App Service) |
| Event-driven code that scales to zero | **Functions Flex Consumption** |
| Microservices without managing Kubernetes | **Container Apps**; full Kubernetes control: **AKS** |
| Reliable business messages, ordering, transactions | **Service Bus** |
| React to events in Azure | **Event Grid**; ingest millions of events a second: **Event Hubs** |
| Publish APIs with keys, quotas and a portal | **API Management** |
| Cache hot data | **Azure Managed Redis** |
| Discover and assess servers; migrate databases | **Azure Migrate**; **Database Migration Service** |
| Private, reliable link to on premises | **ExpressRoute**, with VPN as backup |
| Global HTTP routing with WAF | **Front Door**; regional HTTP with WAF: **Application Gateway**; TCP/UDP: **Load Balancer**; DNS-based: **Traffic Manager** |

## Clue words

- **"Least administrative effort"**: the most managed service that meets the need.
- **"Minimise cost"**: the cheapest option that still meets every requirement, such as serverless, LRS or cool tiers.
- **"No code changes"**: compatibility wins: Managed Instance, lift and shift, the same API.
- **"Must not" and "at all times"**: hard constraints that rule out options, such as strong consistency or read-access redundancy.
- **"Recommend"**: there may be several working answers; pick the one that fits every stated requirement.

## Before you book

Take the **two AZ-305 practice exams** under exam conditions. Review every answer, right and wrong, and add each gap to a **gap list** with the lesson to revisit. Retake after studying the gaps. Book the real exam when you score well above the pass mark on both, consistently.

## Try it

1. Cover the right-hand column of each table above and say the decision for each requirement.
2. Mark any you hesitated on, and revisit those lessons.
3. Take a practice exam and add every miss to your gap list.
4. Nothing to clean up.

## Exam tips

- Look for the **clue word**; it usually eliminates two options.
- Check **every requirement** in the question against your answer.
- Prefer **managed** services unless a requirement needs control.
- Know the current replacements: **Azure Managed Redis** (for Azure Cache for Redis), **Flex Consumption** (for Linux Consumption) and **Cloud Sync** first for new hybrid deployments.

## Key terms

- **Clue word:** a phrase in a question that points to one kind of answer.
- **Gap list:** your list of weak topics and lessons to revisit.
- **Decision tree:** a set of questions that leads to a service choice.
- **Hard constraint:** a requirement no answer may break.
- **Practice exam:** a timed mock test in the real exam's style.
