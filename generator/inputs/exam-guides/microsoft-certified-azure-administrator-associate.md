# Microsoft Azure Administrator (AZ-104): exam guide

Source: Microsoft Learn, "Study guide for Exam AZ-104: Microsoft Azure Administrator"
(learn.microsoft.com/credentials/certifications/resources/study-guides/az-104, page updated 30 Nov 2026) and the
certification page "Microsoft Certified: Azure Administrator Associate"
(learn.microsoft.com/credentials/certifications/azure-administrator, updated 3 Nov 2026). Read on 23 Dec 2026. The
functional groups, weights and skills below are transcribed from the study guide's "Skills measured as of April 17,
2026". Exam facts change, so lessons tell learners to check them on the exam page.

**What changed (17 Apr 2026):** minor changes only. The audience profile was reworded; "Configure Azure Files and
Azure Blob Storage", "Create and configure virtual machines", "Provision and manage containers in the Azure portal",
"Configure and manage virtual networks in Azure" and "Monitor resources in Azure" had minor wording changes. The five
functional groups and their weights are unchanged. Current names to teach: **Microsoft Entra ID** (formerly Azure
Active Directory), **Azure Monitor Agent** (the Log Analytics agent retired in 2024), **Connection Monitor** in
Network Watcher, **encryption at host** (Azure Disk Encryption retires on 15 Sep 2028), **Backup vault** next to the
Recovery Services vault. Platform changes since the last outline: subnets in new virtual networks are **private by
default** (no default outbound access) for networks created with API versions after 31 Mar 2026; Basic SKU public IP
addresses and the Basic Load Balancer retired on 30 Sep 2025 (Standard SKU only).

**Exam facts (23 Dec 2026):** associate (intermediate) level; 100 minutes; passing score 700 (scaled, 1 to 1,000);
proctored; may include interactive components; most questions cover generally available (GA) features, some may cover
commonly used Preview features. Languages: English, Chinese (Simplified), Korean, Japanese, French, Spanish, German,
Portuguese (Brazil), Chinese (Traditional), Italian; localized versions are updated about eight weeks after English,
and 30 extra minutes can be requested when the exam isn't in your language. Price depends on the country where it is
taken. Retake after 24 hours (longer for later retakes). A free Practice Assessment (AI Skills Navigator) and an exam
sandbox are available. The certification expires after 12 months and is renewed free with an online assessment on
Microsoft Learn.

**Audience profile:** subject matter expertise in implementing, managing and monitoring an organization's Microsoft
Azure environment, including virtual networks, storage, compute, identity, security and governance. Part of a larger
team implementing the organization's cloud infrastructure; coordinates with networking, security, database,
application development and DevOps roles. Familiar with operating systems, networking, servers and virtualization;
experience with PowerShell, Azure CLI, the Azure portal, ARM templates or Bicep files, and Microsoft Entra ID.

## Skills at a glance

| Tag | Functional group | Weight |
|---|---|---|
| D1 | Manage Azure identities and governance | 20-25% |
| D2 | Implement and manage storage | 15-20% |
| D3 | Deploy and manage Azure compute resources | 20-25% |
| D4 | Implement and manage virtual networking | 15-20% |
| D5 | Monitor and maintain Azure resources | 10-15% |

## D1 Manage Azure identities and governance (20-25%)

**Manage Microsoft Entra users and groups:** create users and groups; manage user and group properties; manage
licenses in Microsoft Entra ID; manage external users; configure self-service password reset (SSPR).

**Manage access to Azure resources:** manage built-in Azure roles; assign roles at different scopes; interpret access
assignments.

**Manage Azure subscriptions and governance:** implement and manage Azure Policy; configure resource locks; apply and
manage tags on resources; manage resource groups; manage subscriptions; manage costs by using alerts, budgets and Azure
Advisor recommendations; configure management groups.

## D2 Implement and manage storage (15-20%)

**Configure access to storage:** configure Azure Storage firewalls and virtual networks; create and use shared access
signature (SAS) tokens; configure stored access policies; manage access keys; configure identity-based access for
Azure Files.

**Configure and manage storage accounts:** create and configure storage accounts; configure Azure Storage redundancy;
configure object replication; configure storage account encryption; manage data by using Azure Storage Explorer and
AzCopy.

**Configure Azure Files and Azure Blob Storage:** create and configure a file share in Azure Files; create and
configure a container in Azure Blob Storage; configure storage tiers; configure soft delete for blobs and containers;
configure snapshots and soft delete for Azure Files; configure blob lifecycle management; configure blob versioning.

## D3 Deploy and manage Azure compute resources (20-25%)

**Automate deployment of resources by using ARM templates or Bicep files:** interpret an ARM template or a Bicep file;
modify an existing ARM template; modify an existing Bicep file; deploy resources by using an ARM template or a Bicep
file; export a deployment as an ARM template or convert an ARM template to a Bicep file.

**Create and configure virtual machines:** create a virtual machine; configure encryption at host for Azure virtual
machines; move a virtual machine to another resource group, subscription or region; manage virtual machine sizes;
manage virtual machine disks; deploy virtual machines to availability zones and availability sets; deploy and
configure Azure Virtual Machine Scale Sets.

**Provision and manage containers in the Azure portal:** create and manage an Azure Container Registry; provision a
container by using Azure Container Instances; provision a container by using Azure Container Apps; manage sizing and
scaling for containers, including Azure Container Instances and Azure Container Apps.

**Create and configure Azure App Service:** provision an App Service plan; configure scaling for an App Service plan;
create an App Service; configure certificates and Transport Layer Security (TLS) for an App Service; map an existing
custom DNS name to an App Service; configure backup for an App Service; configure networking settings for an App
Service; configure deployment slots for an App Service.

## D4 Implement and manage virtual networking (15-20%)

**Configure and manage virtual networks in Azure:** create and configure virtual networks and subnets; create and
configure virtual network peering; configure public IP addresses; configure user-defined routes; troubleshoot network
connectivity.

**Configure secure access to virtual networks:** create and configure network security groups (NSGs) and application
security groups; evaluate effective security rules in NSGs; implement Azure Bastion; configure service endpoints for
Azure PaaS; configure private endpoints for Azure PaaS.

**Configure name resolution and load balancing:** configure Azure DNS; configure an internal or public load
balancer; troubleshoot load balancing.

## D5 Monitor and maintain Azure resources (10-15%)

**Monitor resources in Azure:** interpret metrics in Azure Monitor; configure log settings in Azure Monitor; query and
analyze logs in Azure Monitor; set up alert rules, action groups and alert processing rules in Azure Monitor;
configure and interpret monitoring of virtual machines, storage accounts and networks by using Azure Monitor Insights;
use Azure Network Watcher and Connection Monitor.

**Implement backup and recovery:** create a Recovery Services vault; create an Azure Backup vault; create and
configure a backup policy; perform backup and restore operations by using Azure Backup; configure Azure Site Recovery
for Azure resources; perform a failover to a secondary region by using Site Recovery; configure and interpret reports
and alerts for backups.
