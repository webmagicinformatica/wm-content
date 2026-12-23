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

## `az-devops.*`: planned by CB28 (AZ-400), written by the CB28 session

DevOps depth on Azure DevOps, GitHub-to-Azure delivery, deployment, identity for automation and monitoring. Current
names as of Dec 2026, 5-8 minutes, course-neutral (no course name, no "in this course", no exam domain names in the
script). They build on `az-core.*` (RBAC `az-core.19`, Defender for Cloud `.21`, IaC `.30`, Azure Monitor `.33`).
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
| `az-devops.21` | From classic to YAML: release pipelines, task groups and migration | 6 | |
| `az-devops.22` | Building GitHub repositories with Azure Pipelines | 6 | |
| `az-devops.23` | GitHub Advanced Security for Azure DevOps | 7 | |
| `az-devops.24` | Microsoft Defender for Cloud DevOps security: connecting Azure DevOps and GitHub | 6 | |
| `az-devops.25` | Notifications, service hooks and Microsoft Teams integration | 6 | |
| `az-devops.26` | Service principals and managed identities: system-assigned and user-assigned | 7 | general |
| `az-devops.27` | Azure Key Vault for applications and pipelines: secrets, keys, certificates and access | 7 | general |
| `az-devops.28` | Azure App Service deployment slots: staging, swap, auto swap and slot settings | 7 | general |
| `az-devops.29` | Feature flags with Azure App Configuration | 6 | general |
| `az-devops.30` | Application Insights: requests, dependencies, distributed tracing and availability | 7 | general |
| `az-devops.31` | KQL basics: where, project, summarize, render and joins | 7 | general |
| `az-devops.32` | Insights for infrastructure: VM insights, Container insights, storage and network monitoring | 6 | general |
| `az-devops.33` | Desired state on Azure: Azure Machine Configuration, Automation State Configuration and Bicep | 6 | |
| `az-devops.34` | Azure Deployment Environments: on-demand environments from templates | 6 | |
| `az-devops.35` | Container deployments to Azure: Azure Container Registry, Azure Container Apps and Azure Kubernetes Service | 7 | general |
| `az-devops.36` | Database changes in a pipeline: DACPAC, migrations and safe rollouts | 6 | |
