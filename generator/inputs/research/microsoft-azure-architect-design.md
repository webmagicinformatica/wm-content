# AZ-305 (Designing Microsoft Azure Infrastructure Solutions) research notes

Researched 23 Dec 2026 from official Microsoft pages (Microsoft Learn, Azure product pages, Microsoft Tech Community
announcements). The exam guide itself is transcribed in `generator/inputs/exam-guides/microsoft-azure-architect-design.md`.
Where sources disagreed, lessons say "check the current docs" rather than state a date.

## Exam
- Study guide (updated 2026-11-30): "Skills measured as of April 17, 2026", four functional groups 25–30 / 20–25 /
  15–20 / 30–35; change log lists only the audience profile ("Minor"). Pass 700. Mostly GA features, commonly used
  Preview features possible. New Practice Assessment on AI Skills Navigator (aka.ms/AZ305-PA).
- Exam page (updated 2026-11-05): retirement date none; 10 languages; price by country; course AZ-305T00.
- Certification page: Microsoft Certified: Azure Solutions Architect Expert; prerequisite certification Microsoft
  Certified: Azure Administrator Associate (AZ-104); renew yearly, free, online.

## Current state to teach (Dec 2026)
- **Networking:** default outbound access for VMs retired for new VNets: VNets created with API 2025-07-01 or later
  get private subnets by default (`defaultOutboundAccess = false`) from 31 March 2026; design explicit outbound with
  Azure NAT Gateway (or Load Balancer outbound rules, Azure Firewall). Basic SKU Load Balancer and Basic public IP
  retired (30 Sep 2025): Standard only. Hub-and-spoke or Azure Virtual WAN; Azure Firewall (Basic/Standard/Premium);
  Azure DDoS Protection (Network / IP protection); Azure Front Door (Standard/Premium; Front Door classic and Azure CDN
  from Microsoft classic are retiring: teach Front Door Standard/Premium); Application Gateway v2 with WAF; Traffic
  Manager; Azure Route Server; Azure Bastion; Private Link and private endpoints; network security perimeter (for
  PaaS); Azure Virtual Network Manager.
- **Identity:** Microsoft Entra ID (never "Azure AD"); Microsoft Entra Connect Sync vs Microsoft Entra Cloud Sync
  (Microsoft's 2026 guidance: evaluate Cloud Sync first for new deployments, Connect Sync for features Cloud Sync
  lacks); password hash sync, pass-through authentication, federation; Microsoft Entra External ID (external tenants
  for customers; Azure AD B2C closed to new customers May 2025); B2B collaboration; Conditional Access; phishing-
  resistant MFA (passkeys / FIDO2, Windows Hello for Business, certificate-based auth); mandatory MFA for Azure
  sign-ins; managed identities (system and user assigned); workload identity federation; Microsoft Entra Domain
  Services; Microsoft Entra Private Access and application proxy for on-premises apps (Global Secure Access);
  Azure Arc-enabled servers for hybrid.
- **Identity governance:** Microsoft Entra ID Governance: entitlement management (access packages), access reviews,
  Privileged Identity Management (PIM), lifecycle workflows.
- **Secrets:** Azure Key Vault (Standard/Premium), Azure Key Vault Managed HSM, Azure Cloud HSM (Dedicated HSM's
  successor); Azure RBAC is the recommended permission model for Key Vault (access policies legacy); soft delete always
  on, purge protection; key rotation policies; certificate auto-renewal.
- **Governance:** management groups (6 levels below root), subscriptions as scale and billing units, Azure landing
  zones (platform and application landing zones, CAF), Azure Policy (definitions, initiatives, effects incl. deny,
  audit, modify, deployIfNotExists), regulatory compliance in Microsoft Defender for Cloud, tags (not inherited by
  default: use Policy to inherit), resource locks, Microsoft Purview.
- **Monitoring:** Azure Monitor; Log Analytics workspace design (fewest workspaces that meet needs; region, data
  sovereignty, access via resource-context RBAC / table-level RBAC); table plans Analytics / Basic / Auxiliary;
  interactive retention up to 2 years, total retention up to 12 years; data collection rules and the Azure Monitor
  Agent (the legacy Log Analytics agent retired 31 Aug 2024); diagnostic settings to Log Analytics, Storage, Event
  Hubs or a partner; Microsoft Sentinel; Application Insights (workspace-based; OpenTelemetry), Azure Monitor
  workbooks, Managed Grafana, alerts and action groups, VM insights, Container insights, Network Watcher, Azure Monitor
  managed service for Prometheus.
- **Relational:** Azure SQL Database (vCore General Purpose, Business Critical, Hyperscale; serverless compute;
  DTU legacy-ish but still sold; elastic pools), Azure SQL Managed Instance (General Purpose, Business Critical,
  Next-gen General Purpose; instance pools; managed instance link), SQL Server on Azure VMs, Azure Database for
  PostgreSQL flexible server and Azure Database for MySQL flexible server (single server retired). Scale: read
  scale-out, Hyperscale named replicas, elastic database tools / sharding. Protection: TDE (service- or customer-
  managed keys), Always Encrypted (with secure enclaves), dynamic data masking, row-level security, auditing,
  Microsoft Defender for SQL, Microsoft Entra authentication, ledger.
- **Semi-structured / unstructured:** Azure Cosmos DB (NoSQL, MongoDB vCore and RU, Apache Cassandra, Table,
  Apache Gremlin; PostgreSQL via Azure Cosmos DB for PostgreSQL — check status); partition keys, consistency levels
  (strong, bounded staleness, session, consistent prefix, eventual), provisioned / autoscale / serverless throughput;
  Azure Blob Storage, Data Lake Storage (hierarchical namespace), Azure Files, Azure NetApp Files, Azure Managed Lustre;
  access tiers hot / cool / cold / archive; lifecycle management; redundancy LRS/ZRS/GRS/GZRS and RA-; soft delete,
  versioning, point-in-time restore, immutability (time-based retention, legal hold), Azure Backup for blobs
  (operational and vaulted).
- **Data integration / analysis:** Azure Data Factory; Microsoft Fabric (Data Factory in Fabric, OneLake, Lakehouse,
  Data Warehouse, Real-Time Intelligence, Power BI); Azure Databricks; Azure Synapse Analytics remains supported, but
  Microsoft positions Fabric as the path for new and modernizing work; Azure Stream Analytics; Azure Data Explorer;
  Azure Event Hubs.
- **Backup / DR:** RTO, RPO; Azure Backup (Recovery Services vault and Backup vault; immutable vaults, soft delete,
  multi-user authorization, cross-region restore, enhanced policy for VMs), Azure Site Recovery (Azure-to-Azure, VMware
  and physical to Azure, Hyper-V); SQL automated backups, PITR, LTR, geo-restore, failover groups, active
  geo-replication; Cosmos DB continuous vs periodic backup; zone-redundant and geo-redundant design; composite SLAs.
- **Compute:** VMs (series, Spot, Dedicated Host, reserved instances and savings plans), Virtual Machine Scale Sets
  (Flexible orchestration recommended), availability zones vs availability sets, Azure Compute Gallery, Azure Virtual
  Desktop; AKS (node pools, AKS Automatic), Azure Container Apps (jobs, dedicated workload profiles), Azure Container
  Instances, Azure Container Registry; Azure App Service; Azure Functions — Flex Consumption is the recommended
  serverless plan; Linux Consumption is legacy (frozen since Sep 2025, retiring 30 Sep 2028); Premium and Dedicated
  plans; Durable Functions; Azure Logic Apps (Consumption and Standard); Azure Batch, Container Apps jobs, HPC.
- **App architecture:** Azure Service Bus (queues, topics, sessions, dead-letter), Azure Queue Storage, Azure Event
  Hubs, Azure Event Grid (namespaces with MQTT and pull delivery), Azure API Management (classic and v2 tiers;
  self-hosted gateway; workspaces), Azure Managed Redis (Azure Cache for Redis retiring: Enterprise / Enterprise Flash
  on 31 Mar 2027; Basic / Standard / Premium on 30 Sep 2028; new caches blocked since 2026), Azure Front Door caching,
  Azure App Configuration (feature flags, Key Vault references), Bicep, deployment stacks, template specs,
  GitHub Actions, Azure Pipelines, Azure Developer CLI, Azure Deployment Environments.
- **Migration:** Cloud Adoption Framework (Strategy, Plan, Ready, Adopt (Migrate, Modernize, Innovate), Govern,
  Secure, Manage); migration strategies rehost, replatform, refactor, rearchitect, rebuild, replace, retire, retain;
  Azure Migrate (discovery and assessment, dependency analysis, business case, server migration); Azure App Service
  migration assistant; Azure Database Migration Service; SQL Server enabled by Azure Arc for assessment; Data
  Migration Assistant retired 15 Jul 2025 and Azure Data Studio retired 28 Feb 2026 (with its Azure SQL migration
  extension): don't teach them except to say they retired; managed instance link; AzCopy, Azure Storage Mover, Azure
  Data Box, Azure File Sync.

## Sources (read 23 Dec 2026)
- learn.microsoft.com/credentials/certifications/resources/study-guides/az-305
- learn.microsoft.com/credentials/certifications/exams/az-305
- learn.microsoft.com/credentials/certifications/azure-solutions-architect
- learn.microsoft.com/azure/azure-cache-for-redis/retirement-faq
- learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access
- learn.microsoft.com/azure/azure-monitor/logs/logs-table-plans and data-retention-configure
- learn.microsoft.com/azure-data-studio/whats-happening-azure-data-studio; Microsoft Data Migration blog (DMA retirement)
- learn.microsoft.com/azure/azure-functions/functions-scale and consumption-plan
- learn.microsoft.com/fabric/data-warehouse/migration-synapse-dedicated-sql-pool-warehouse
- learn.microsoft.com/entra/identity/hybrid/cloud-sync/connect-to-cloud-sync-decision-guide
