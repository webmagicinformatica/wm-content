# Shared Azure lessons for the Azure courses (CB26 AZ-104, CB27 AZ-305, CB28 AZ-400, CB30 AZ-900, CB37 AI-200)

Wave 6 (23 Dec 2026) builds four Azure exam courses at the same time. They share one set of Azure fundamentals
lessons instead of four copies (one lesson, one video, many courses: README "One lesson, many courses"). This file
registers the shared keys so no two sessions write the same lesson under different keys.

**Rule:** before writing a new Azure lesson, look here and in `lessons/` on `main`. If a key below fits, list it in
your course (with your own `exam` tags) instead of writing a new one. If you need a shared lesson that isn't here,
take the next free number in a module (or a new module, e.g. `az-admin.*`, `az-arch.*`, `az-devops.*`), add a row
here in the same pull request, and merge it to `main` early. Never change a key another course already lists.

Already written before wave 6 (reuse as written): `az-ai.*` (Azure AI, CB18/CB19), `core-exam.01`-`.08`,
`core-security.*`, `core-obs.*`, `core-cicd.*`, `core-git.*`. The `azure-foundation.*` lessons belong to the Azure
Foundation course (reading text only in the LMS database, its own importer): don't list them in another course.

## `az-core.*`: planned by CB30 (AZ-900), written by the CB30 session

Overview depth (what it is, when to use it, the main options and limits), current names as of Dec 2026, 5-7 minutes,
course-neutral: no course name, no "in this course", no exam domain names in the script. Deeper administrator,
architect or DevOps lessons build on these under their own keys.

| Key | Title | Minutes |
|---|---|---|
| `az-core.01` | Your Azure account for hands-on practice: free account, budget alert and clean-up | 6 |
| `az-core.02` | Azure regions, region pairs and sovereign regions | 6 |
| `az-core.03` | Availability zones and Azure datacenters | 5 |
| `az-core.04` | Azure resources, resource groups and subscriptions | 6 |
| `az-core.05` | Management groups and the Azure resource hierarchy | 5 |
| `az-core.06` | Compute on Azure compared: virtual machines, containers and functions | 6 |
| `az-core.07` | Virtual machine options: Azure Virtual Machines, Virtual Machine Scale Sets, availability sets and Azure Virtual Desktop | 7 |
| `az-core.08` | Hosting applications on Azure: Azure App Service, containers and virtual machines | 6 |
| `az-core.09` | Azure Virtual Network: address spaces, subnets and network security groups | 6 |
| `az-core.10` | Connecting virtual networks: peering and Azure DNS | 6 |
| `az-core.11` | Hybrid connectivity: Azure VPN Gateway and ExpressRoute | 6 |
| `az-core.12` | Public and private endpoints: reaching Azure services privately with Azure Private Link | 6 |
| `az-core.13` | Azure Storage services compared: Blob Storage, Azure Files, Queue Storage, Table Storage and Azure Disk Storage | 6 |
| `az-core.14` | Storage accounts: types, performance and blob access tiers | 6 |
| `az-core.15` | Azure Storage redundancy: LRS, ZRS, GRS, GZRS and read access | 6 |
| `az-core.16` | Microsoft Entra ID and Microsoft Entra Domain Services | 6 |
| `az-core.17` | Authentication methods: single sign-on, multifactor authentication and passwordless | 6 |
| `az-core.18` | External identities and Microsoft Entra Conditional Access | 6 |
| `az-core.19` | Azure role-based access control: roles, scopes and role assignments | 6 |
| `az-core.20` | Zero Trust and defense in depth | 6 |
| `az-core.21` | Microsoft Defender for Cloud: secure score, recommendations and workload protection | 6 |
| `az-core.22` | Microsoft Cost Management: cost analysis, budgets and alerts | 6 |
| `az-core.23` | Tags: organising Azure resources for cost, ownership and governance | 5 |
| `az-core.24` | Azure Policy: policy definitions, initiatives and compliance | 6 |
| `az-core.25` | Resource locks: CanNotDelete and ReadOnly | 5 |
| `az-core.26` | Microsoft Purview: data governance, risk and compliance | 6 |
| `az-core.27` | The Azure portal: finding, creating and organising resources | 5 |
| `az-core.28` | Azure Cloud Shell, Azure CLI and Azure PowerShell | 6 |
| `az-core.29` | Azure Arc: managing servers and Kubernetes outside Azure | 6 |
| `az-core.30` | Infrastructure as code on Azure: Azure Resource Manager, ARM templates and Bicep | 7 |
| `az-core.31` | Azure Advisor: recommendations for cost, security, reliability, performance and operations | 5 |
| `az-core.32` | Azure Service Health: Azure status, service health and resource health | 5 |
| `az-core.33` | Azure Monitor: metrics, Log Analytics, alerts and Application Insights | 7 |

## `az-arch.*`: planned and written by CB27 (AZ-305)

Architecture lessons at design depth (how to choose, trade-offs, the clue words that point to each answer),
course-neutral, current names as of Dec 2026. Other Azure courses may list them where a design overview fits.

| Key | Title | Minutes |
|---|---|---|
| `az-arch.01` | Azure Well-Architected Framework: the five pillars and their trade-offs | 7 |
| `az-arch.02` | Cloud Adoption Framework for Azure: strategy, plan, ready, adopt, govern, secure and manage | 6 |
| `az-arch.03` | Azure landing zones: platform and application landing zones | 7 |
| `az-arch.04` | Recovery objectives: RTO, RPO, SLAs and composite availability | 6 |
| `az-arch.05` | Messaging and events compared: Azure Service Bus, Queue Storage, Event Hubs and Event Grid | 7 |
| `az-arch.06` | Choosing a load-balancing and routing service: Load Balancer, Application Gateway, Front Door and Traffic Manager | 7 |

## `az-admin.*`: planned by CB26 (AZ-104), written by the CB26 session

Administrator depth: how to configure, operate and troubleshoot the service in the portal and the CLI, with the
settings, limits and gotchas an administrator meets. They build on the `az-core.*` overviews above (CB26 lists
`az-core.01`-`.05`, `.14`, `.15`, `.19`, `.22`-`.25`, `.28`, `.31` before them). Course-neutral, current names as of Dec 2026.
Architect (AZ-305) and DevOps (AZ-400) courses can list them wherever they need hands-on depth.

| Key | Title | Minutes |
|---|---|---|
| `az-admin.01` | Microsoft Entra users and groups: creating users, group types, dynamic membership and bulk operations | 7 |
| `az-admin.02` | Microsoft Entra licences and self-service password reset | 7 |
| `az-admin.03` | Managing external users: B2B invitations, guest settings and cross-tenant access | 6 |
| `az-admin.04` | Azure built-in roles and role assignments at every scope | 7 |
| `az-admin.05` | Interpreting access: Check access, effective permissions, deny assignments and Entra roles vs Azure roles | 6 |
| `az-admin.06` | Managing subscriptions, management groups and resource groups: moves, limits and deletion | 7 |
| `az-admin.07` | Azure Policy in practice: effects, parameters, exemptions and remediation | 8 |
| `az-admin.08` | Resource locks and tags in practice: lock behaviour, tag inheritance and tagging at scale | 6 |
| `az-admin.09` | Configuring storage accounts: encryption, redundancy changes and object replication | 7 |
| `az-admin.10` | Moving data with Azure Storage Explorer and AzCopy | 6 |
| `az-admin.11` | Access keys, shared access signatures and stored access policies | 8 |
| `az-admin.12` | Storage firewalls, virtual network rules and private access to storage | 6 |
| `az-admin.13` | Identity-based access for Azure Files: AD DS, Microsoft Entra Domain Services and Microsoft Entra Kerberos | 6 |
| `az-admin.14` | Blob Storage containers, access tiers and lifecycle management | 7 |
| `az-admin.15` | Blob data protection: soft delete, versioning, snapshots and point-in-time restore | 6 |
| `az-admin.16` | Azure Files shares: tiers, snapshots and soft delete | 6 |
| `az-admin.17` | ARM templates: structure, parameters, variables, resources and outputs | 7 |
| `az-admin.18` | Bicep files: syntax, parameters, modules and modifying a file | 7 |
| `az-admin.19` | Deploying and exporting templates: scopes, modes, what-if, export and decompile to Bicep | 7 |
| `az-admin.20` | Creating Azure virtual machines: images, sizes and resizing | 7 |
| `az-admin.21` | Managed disks and encryption at host: disk types, data disks, snapshots and server-side encryption | 7 |
| `az-admin.22` | Moving virtual machines between resource groups, subscriptions and regions | 6 |
| `az-admin.23` | VM availability: availability sets, availability zones and SLAs | 6 |
| `az-admin.24` | Virtual Machine Scale Sets: orchestration modes, autoscale and upgrades | 7 |
| `az-admin.25` | Azure Container Registry: SKUs, pushing images, tasks and access | 6 |
| `az-admin.26` | Azure Container Instances: container groups, sizing and restart policies | 6 |
| `az-admin.27` | Azure Container Apps: environments, revisions, ingress and scale rules | 7 |
| `az-admin.28` | App Service plans: pricing tiers, scale up and autoscale | 6 |
| `az-admin.29` | Creating an App Service web app and using deployment slots | 7 |
| `az-admin.30` | App Service custom domains, certificates and TLS | 6 |
| `az-admin.31` | App Service backup and networking: VNet integration, access restrictions and private endpoints | 7 |
| `az-admin.32` | Virtual networks and subnets: address spaces, planning and private subnets | 7 |
| `az-admin.33` | Public IP addresses and outbound connectivity: Standard SKU, static addresses and NAT Gateway | 6 |
| `az-admin.34` | Virtual network peering: regional, global, gateway transit and non-transitive routing | 6 |
| `az-admin.35` | User-defined routes: route tables, next hop types and forced tunnelling | 7 |
| `az-admin.36` | Network security groups and application security groups: rules, priorities and effective security rules | 8 |
| `az-admin.37` | Azure Bastion: SKUs and secure RDP and SSH without public IPs | 6 |
| `az-admin.38` | Service endpoints and private endpoints for Azure PaaS services | 7 |
| `az-admin.39` | Azure DNS: public zones, private zones, record sets and delegation | 7 |
| `az-admin.40` | Azure Load Balancer: public and internal, health probes, rules and outbound rules | 7 |
| `az-admin.41` | Troubleshooting load balancing and network connectivity | 6 |
| `az-admin.42` | Azure Monitor metrics, the activity log and diagnostic settings | 7 |
| `az-admin.43` | Querying logs with KQL in Log Analytics | 7 |
| `az-admin.44` | Azure Monitor alerts: alert rules, action groups and alert processing rules | 7 |
| `az-admin.45` | Azure Monitor Insights: VM insights, Storage insights and Network insights | 6 |
| `az-admin.46` | Azure Network Watcher: connection troubleshoot, IP flow verify, next hop, flow logs and Connection Monitor | 7 |
| `az-admin.47` | Azure Backup vaults and policies: Recovery Services vault vs Backup vault | 7 |
| `az-admin.48` | Backing up and restoring with Azure Backup: VMs, files, blobs, reports and alerts | 7 |
| `az-admin.49` | Azure Site Recovery: replicating Azure VMs and failing over to another region | 7 |

## `az-devops.*`: planned by CB28 (AZ-401; was AZ-400), written by the CB28 session

DevOps depth on Azure DevOps, GitHub-to-Azure delivery, deployment, identity for automation and monitoring. Current
names as of Dec 2026, 5-8 minutes, course-neutral (no course name, no "in this course", no exam domain names in the
script). They build on `az-core.*` (RBAC `az-core.19`, Defender for Cloud `.21`, IaC `.30`, Azure Monitor `.33`) and reuse CB26's `az-admin.*` for
Bicep (`.17`-`.19`), ACR (`.25`), Container Apps (`.27`), App Service slots (`.29`), Monitor, KQL and Insights (`.42`-`.45`).
The rows marked "general" are useful beyond DevOps (AZ-104, AZ-305, AZ-204): reuse them instead of writing another.

| Key | Title | Minutes | Note |
|---|---|---|---|
| `az-devops.01` | Azure DevOps services: Boards, Repos, Pipelines, Test Plans and Artifacts | 6 | |
| `az-devops.02` | Azure DevOps organizations, projects and teams, and access levels: Basic, Stakeholder and Visual Studio subscribers | 7 | |
| `az-devops.03` | Azure DevOps permissions: security groups, inheritance, allow and deny | 7 | |
| `az-devops.04` | Azure Boards: process templates, work item types, backlogs and sprints | 7 | |
| `az-devops.05` | Azure Boards queries, charts and dashboards | 6 | |
| `az-devops.06` | Linking work and code: Azure Boards with GitHub, AB# mentions and traceability | 6 | |
| `az-devops.07` | Project wikis: Markdown, Mermaid diagrams and publishing code as a wiki | 6 | |
| `az-devops.08` | Azure Repos: Git repositories, branch policies and pull requests | 7 | |
| `az-devops.09` | Azure Pipelines YAML: stages, jobs, steps and tasks | 7 | |
| `az-devops.10` | Pipeline triggers: CI, pull request, scheduled and pipeline-completion triggers | 6 | |
| `az-devops.11` | Agents and parallel jobs: Microsoft-hosted, self-hosted, scale set agents and Managed DevOps Pools | 7 | |
| `az-devops.12` | Variables, variable groups, runtime parameters and expressions | 7 | |
| `az-devops.13` | Reusable pipelines: step, job and stage templates, extends templates and task groups | 7 | |
| `az-devops.14` | Multi-stage pipelines: dependsOn, conditions, parallel jobs and matrix | 6 | |
| `az-devops.15` | Environments, deployment jobs, checks and approvals | 7 | |
| `az-devops.16` | Service connections and workload identity federation | 7 | |
| `az-devops.17` | Secrets in Azure Pipelines: secret variables, Azure Key Vault and secure files | 6 | |
| `az-devops.18` | Azure Artifacts: feeds, views, upstream sources and package versioning | 7 | |
| `az-devops.19` | Tests and code coverage in Azure Pipelines, and Azure Test Plans | 7 | |
| `az-devops.20` | Pipeline artifacts, retention policies and pipeline health analytics | 6 | |
| `az-devops.21` | Building GitHub repositories with Azure Pipelines | 6 | |
| `az-devops.22` | GitHub Advanced Security for Azure DevOps | 7 | |
| `az-devops.23` | Microsoft Defender for Cloud DevOps security: connecting Azure DevOps and GitHub | 6 | |
| `az-devops.24` | Notifications, service hooks and Microsoft Teams integration | 6 | |
| `az-devops.25` | Service principals and managed identities: system-assigned and user-assigned | 7 | general |
| `az-devops.26` | Azure Key Vault for applications and pipelines: secrets, keys, certificates and access | 7 | general |
| `az-devops.27` | Feature flags with Azure App Configuration | 6 | general |
| `az-devops.28` | Application Insights: requests, dependencies, distributed tracing and availability | 7 | general |
| `az-devops.29` | Configuration management for application infrastructure: Azure App Configuration, Key Vault references and Azure Machine Configuration | 6 | general |
| `az-devops.30` | Database changes in a pipeline: DACPAC, migrations and safe rollouts | 6 | |

## `az-dev.*`: planned and written by CB37 (AI-200; was AZ-204)

Developer depth for AI back ends on Azure in Python: SDKs and credentials, ACR Tasks and image versioning, containers on
App Service, Container Apps and AKS, Cosmos DB for NoSQL (queries, RUs, vector search, change feed), PostgreSQL with
pgvector, Azure Managed Redis, Service Bus, Event Grid, Azure Functions (Python v2 model), Key Vault and App
Configuration from code, OpenTelemetry and KQL for application telemetry. Current names as of Dec 2026, 6-7 minutes,
course-neutral (no course name, no "in this course", no exam domain names in the script). They build on `az-admin.25`
(ACR), `.27` (Container Apps), `.28`/`.29` (App Service), `.43` (KQL), `az-devops.25`/`.26`/`.28`/`.29` (identities,
Key Vault, Application Insights, App Configuration), `az-arch.05` (messaging compared) and `core-ai.07`/`.08`.

| Key | Title | Minutes |
|---|---|---|
| `az-dev.01` | Azure SDKs for Python: client libraries, DefaultAzureCredential and retries | 7 |
| `az-dev.02` | ACR Tasks: quick builds, quick runs, automatic triggers and multi-step tasks | 7 |
| `az-dev.03` | Versioning container images: tags, digests, immutable tags, import and purge | 6 |
| `az-dev.04` | Deploying a container to Azure App Service: image pull, app settings and secrets | 7 |
| `az-dev.05` | Container Apps in practice: environments, revisions, traffic splitting and secrets | 7 |
| `az-dev.06` | Event-driven scaling with KEDA in Azure Container Apps | 7 |
| `az-dev.07` | Deploying to AKS with manifest files: clusters, ACR integration and kubectl apply | 7 |
| `az-dev.08` | Troubleshooting AKS and Container Apps: logs, events and end-to-end connectivity | 7 |
| `az-dev.09` | Azure Cosmos DB for NoSQL with the Python SDK: accounts, containers, items and queries | 7 |
| `az-dev.10` | Request units, indexing policies and consistency levels in Azure Cosmos DB | 7 |
| `az-dev.11` | Vector search in Azure Cosmos DB for NoSQL: vector policies, indexes and VectorDistance | 7 |
| `az-dev.12` | The Azure Cosmos DB change feed and the change feed processor | 6 |
| `az-dev.13` | Connecting to Azure Database for PostgreSQL flexible server from Python | 7 |
| `az-dev.14` | Modelling PostgreSQL schemas for AI workloads: tables, data types and indexes | 7 |
| `az-dev.15` | pgvector indexes: HNSW, IVFFlat, DiskANN and cutting query latency | 7 |
| `az-dev.16` | Sizing PostgreSQL flexible server for vector workloads: compute, memory and storage | 6 |
| `az-dev.17` | RAG with PostgreSQL: semantic retrieval with metadata filters | 7 |
| `az-dev.18` | Connection optimization for PostgreSQL: pooling, PgBouncer and latency | 6 |
| `az-dev.19` | Azure Managed Redis: caching patterns, expiration and invalidation | 7 |
| `az-dev.20` | Vector similarity search in Azure Managed Redis: indexes and semantic caching | 6 |
| `az-dev.21` | Azure Service Bus queues from Python: sending, receiving, peek-lock and settlement | 7 |
| `az-dev.22` | Service Bus topics, subscriptions, filters and dead-letter queues | 7 |
| `az-dev.23` | Azure Event Grid: system topics, custom topics, event schemas and filters | 7 |
| `az-dev.24` | Event Grid delivery: retries, dead-lettering, validation and idempotent handlers | 6 |
| `az-dev.25` | Azure Functions in Python: the v2 programming model, triggers and bindings | 7 |
| `az-dev.26` | Building serverless APIs with HTTP-triggered functions | 6 |
| `az-dev.27` | Configuring and deploying function apps: hosting plans, settings and identity-based connections | 7 |
| `az-dev.28` | Azure Key Vault from code: retrieving secrets, caching and rotation | 7 |
| `az-dev.29` | Azure App Configuration from code: keys, labels, Key Vault references and dynamic refresh | 7 |
| `az-dev.30` | Tracing Python apps with OpenTelemetry and the Azure Monitor OpenTelemetry Distro | 7 |
| `az-dev.31` | KQL for application telemetry: requests, dependencies, traces, exceptions and metrics | 7 |
