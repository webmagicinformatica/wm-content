# Shared Azure lessons for the Azure courses (CB26 AZ-104, CB27 AZ-305, CB28 AZ-400, CB30 AZ-900)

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
