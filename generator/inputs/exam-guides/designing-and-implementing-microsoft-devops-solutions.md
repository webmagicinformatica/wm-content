# Agentic DevOps Engineer Expert (AZ-401), and AZ-400 which it replaces: exam guides

**Owner decision (23 Dec 2026): the course targets AZ-401** (same slug, retitled "Agentic DevOps Engineer Expert
(AZ-401) Exam Prep"). AZ-400 is kept below for the one lesson on the change and for comparison.

Sources, read on 23 Dec 2026:
- Microsoft Learn, "Study guide for Exam AZ-400: Designing and Implementing Microsoft DevOps Solutions"
  (learn.microsoft.com/credentials/certifications/resources/study-guides/az-400, page updated 30 Nov 2026),
  "Skills measured as of July 27, 2026".
- The certification page "Microsoft Certified: DevOps Engineer Expert"
  (learn.microsoft.com/credentials/certifications/devops-engineer, updated 16 Nov 2026).
- "Study guide for Exam AZ-401: Designing and Implementing Microsoft Agentic DevOps Solutions"
  (learn.microsoft.com/credentials/certifications/resources/study-guides/az-401, updated 30 Nov 2026), the AZ-401 exam
  page (learn.microsoft.com/credentials/certifications/exams/az-401, updated 20 Oct 2026) and the Microsoft Skills Hub
  blog post "New Microsoft Certified: Agentic DevOps Engineer Expert".

Exam facts change, so lessons must tell learners to check them on the exam page.

**What changed (the big one):** Microsoft retires **AZ-400 and the DevOps Engineer Expert certification, and their
renewal assessments, on 1 February 2027.** The successor is **AZ-401 "Designing and Implementing Microsoft Agentic
DevOps Solutions"**, which leads to **Microsoft Certified: Agentic DevOps Engineer Expert**. AZ-401 was in beta in
autumn 2026 (beta discount for the first 300 candidates up to 9 Nov 2026; general availability planned for December
2026; on 23 Dec 2026 the certification and exam pages still said "(beta)", English only, no Practice Assessment yet,
"Retirement date: none"). Prerequisites differ between sources: the Skills Hub blog post (Oct 2026) said AZ-401 plus
AZ-104 (Azure Administrator) **or** GH-300 (GitHub Copilot), but the certification page on 23 Dec lists only "Required
exams: AZ-401" and no prerequisite certification, so lessons tell learners to check the certification page. AZ-400's
prerequisite is AZ-104 or AZ-204. AZ-401 keeps AZ-400's five
areas and most of their skills, and adds AI-assisted DevOps: GitHub Copilot, MCP servers (Azure DevOps MCP server,
GitHub MCP server), skills and agent loops, GitHub Agentic Workflows, Azure SRE Agent, the Azure Copilot Observability
Agent, Copilot agent logs and natural-language log queries, Git hooks and Git worktrees, and Azure DevOps → GitHub
repository migration. AZ-401 drops some AZ-400 detail: Git LFS/git-fat and Scalar, Azure Deployment Environments,
Azure Automation State Configuration and Machine Configuration, App Configuration Feature Manager by name,
classic-to-YAML migration, and the named Azure Monitor insights (VM, Container, Storage, Networks).

**Exam facts (23 Dec 2026), both exams:** expert level; passing score 700 (scaled, 1 to 1,000). Most questions cover
generally available features; Preview features may appear if commonly used. Price depends on the country where it is
taken (check the exam page; Microsoft expert exams have been US$165 in the United States). Online proctored or at a Pearson VUE
test centre. Expert certifications expire after one year and are renewed with a free online assessment on Microsoft
Learn (AZ-400's renewal assessment also retires on 1 Feb 2027). AZ-400 languages: English, Japanese, Chinese
(Simplified), Korean, German, French, Spanish, Portuguese (Brazil), Chinese (Traditional), Italian; AZ-401: English
only during beta. 30 extra minutes can be requested when the exam isn't in your language. A Practice Assessment
exists for AZ-400 (AI Skills Navigator; the legacy one on Learn is no longer updated); none yet for AZ-401.

## AZ-400 skills measured as of 27 July 2026

**Audience profile:** a developer or infrastructure administrator who also has subject matter expertise in working
with people, processes and products to enable continuous delivery of value. Delivers Microsoft DevOps solutions that
provide continuous security, integration, testing, delivery, deployment, monitoring and feedback; designs and
implements flow of work, collaboration, communication, source control and automation. Works with developers, site
reliability engineers, Azure administrators and security engineers. Experience administering and developing in Azure
(strong in at least one) and implementing both GitHub and Azure DevOps solutions.

| Domain | Weight |
|---|---|
| D1 Design and implement processes and communications | 10–15% |
| D2 Design and implement a source control strategy | 10–15% |
| D3 Design and implement build and release pipelines | 50–55% |
| D4 Develop a security and compliance plan | 10–15% |
| D5 Implement an instrumentation strategy | 5–10% |

### D1 Design and implement processes and communications (10–15%)

Design and implement traceability and flow of work
- Design and implement a structure for the flow of work, including GitHub Flow
- Design and implement a strategy for feedback cycles, including notifications and GitHub Issues
- Design and implement integration for tracking work, including GitHub projects, Azure Boards, and repositories
- Design and implement source, bug, and quality traceability

Design and implement appropriate metrics and queries for DevOps
- Design and implement a dashboard, including flow of work, such as cycle times, time to recovery, and lead time
- Design and implement appropriate metrics and queries for project planning, development, testing, security,
  delivery and operations

Configure collaboration and communication
- Document a project by configuring wikis and process diagrams, including Markdown and Mermaid syntax
- Configure release documentation, including release notes and API documentation
- Automate creation of documentation from Git history
- Configure integration by using webhooks
- Configure integration between Azure Boards and GitHub repositories
- Configure integration between GitHub or Azure DevOps and Microsoft Teams

### D2 Design and implement a source control strategy (10–15%)

Design and implement branching strategies for the source code
- Design a branch strategy, including trunk-based, feature branch, and release branch
- Design and implement a pull request workflow by using branch policies and branch protection rules
- Implement branch merging restrictions by using branch policies and branch protection rules

Configure and manage repositories
- Design and implement a strategy for managing large files, including Git Large File Storage (LFS) and git-fat
- Design a strategy for scaling and optimizing a Git repository, including Scalar and cross-repository sharing
- Configure permissions in the source control repository
- Configure tags to organize the source control repository
- Recover specific data by using Git commands
- Remove specific data from source control

### D3 Design and implement build and release pipelines (50–55%)

Design and implement a package management strategy
- Recommend package management tools including GitHub Packages and Azure Artifacts
- Design and implement package feeds and views for local and upstream packages
- Design and implement a dependency versioning strategy for code assets and packages, including semantic versioning
  (SemVer) and date-based (CalVer)
- Design and implement a versioning strategy for pipeline artifacts

Design and implement a testing strategy for pipelines
- Design and implement quality and release gates, including security and governance
- Design a comprehensive testing strategy, including local tests, unit tests, integration tests, and load tests
- Implement tests in a pipeline, including configuring test tasks, configuring test agents, and integration of test
  results
- Implement code coverage analysis

Design and implement pipelines
- Select a deployment automation solution, including GitHub Actions and Azure Pipelines
- Design and implement a GitHub runner or Azure DevOps agent infrastructure, including cost, tool selection,
  licenses, connectivity, and maintainability
- Design and implement integration between GitHub repositories and Azure Pipelines
- Develop and implement pipeline trigger rules
- Develop pipelines by using YAML
- Design and implement a strategy for job execution order, including parallelism and multi-stage pipelines
- Develop and implement complex pipeline scenarios, such as hybrid pipelines, VM templates, and self-hosted runners
  or agents
- Create reusable pipeline elements, including YAML templates, task groups, variables, and variable groups
- Design and implement checks and approvals by using YAML-based environments

Design and implement deployments
- Design a deployment strategy, including blue-green, canary, ring, progressive exposure, feature flags, and A/B
  testing
- Design a pipeline to ensure that dependency deployments are reliably ordered
- Plan for minimizing downtime during deployments by using load balancing, rolling deployments, and deployment slot
  usage and swap
- Design a hotfix path plan for responding to high-priority code fixes
- Design and implement a resiliency strategy for deployment
- Implement feature flags by using Azure App Configuration Feature Manager
- Implement application deployment by using containers, binaries, and scripts
- Implement a deployment that includes database tasks

Design and implement infrastructure as code (IaC)
- Recommend a configuration management technology for application infrastructure
- Implement a configuration management strategy for application infrastructure
- Define an IaC strategy, including source control and automation of testing and deployment
- Design and implement desired state configuration for environments, including Azure Automation State
  Configuration, Azure Resource Manager, Bicep, and Azure Machine Configuration
- Design and implement Azure Deployment Environments for on-demand self-deployment

Maintain pipelines
- Monitor pipeline health, including failure rate, duration, and flaky tests
- Optimize a pipeline for cost, time, performance, and reliability
- Optimize pipeline concurrency for performance and cost
- Design and implement a retention strategy for pipeline artifacts and dependencies
- Migrate a pipeline from classic to YAML in Azure Pipelines

### D4 Develop a security and compliance plan (10–15%)

Design and implement authentication and authorization methods
- Choose between Microsoft Entra service principals and managed identities for Azure resources (system-assigned and
  user-assigned)
- Implement and manage GitHub authentication, including GitHub Apps, GITHUB_TOKEN, and personal access tokens
- Implement and manage Azure DevOps service connections and personal access tokens
- Design and implement permissions and roles in GitHub
- Design and implement permissions and security groups in Azure DevOps
- Recommend appropriate access levels, including stakeholder access in Azure DevOps and outside collaborator access
  in GitHub
- Configure projects and teams in Azure DevOps

Design and implement a strategy for managing sensitive information in automation
- Implement and manage secrets, keys, and certificates by using Azure Key Vault
- Implement and manage secrets and secretless authentication (for example, workload identity federation/OpenID
  Connect) in GitHub Actions and Azure Pipelines
- Design and implement a strategy for managing sensitive files during deployment, including Azure Pipelines secure
  files
- Design pipelines to prevent leakage of sensitive information

Automate security and compliance scanning
- Design a strategy for security and compliance scanning, including dependency, code, secret, and licensing scanning
- Configure Microsoft Defender for Cloud DevOps Security
- Configure GitHub Advanced Security for GitHub and GitHub Advanced Security for Azure DevOps
- Integrate GitHub Advanced Security with Microsoft Defender for Cloud
- Automate container scanning, including scanning container images and configuring an action to run CodeQL analysis
  in a container
- Automate analysis of vulnerabilities of open-source components by using Dependabot alerts

### D5 Implement an instrumentation strategy (5–10%)

Configure monitoring for a DevOps environment
- Configure Azure Monitor and Azure Monitor Logs to integrate with DevOps tools
- Configure collection of telemetry by using Azure Monitor Application Insights, Azure VM Insights, Azure Container
  Insights, Azure Monitor for Storage, and Azure Monitor for Networks
- Configure monitoring in GitHub, including enabling insights and creating and configuring charts
- Configure alerts for events in GitHub Actions and Azure Pipelines

Analyze metrics from instrumentation
- Inspect infrastructure performance indicators, including CPU, memory, disk, and network
- Analyze metrics by using collected telemetry, including usage and application performance
- Inspect distributed tracing by using Azure Monitor Application Insights
- Interrogate logs using basic Kusto Query Language (KQL) queries

Change log (27 Jul 2026 vs before): minor changes in "traceability and flow of work", "automate security and
compliance scanning", "configure monitoring" and "analyze metrics"; the domains and weights are unchanged.

## AZ-401 skills measured (study guide, 30 Nov 2026; exam in beta)

**Audience profile:** as AZ-400, plus "you enhance DevOps processes by integrating AI assistance tools"; adds
reliability to the responsibilities and platform engineers to the collaborators. Practical experience with YAML, KQL
and Bicep, and implementing Azure DevOps and GitHub solutions using Microsoft and GitHub AI tools.

| Domain | Weight |
|---|---|
| D1 Design and implement processes and communications | 15–20% |
| D2 Design and implement a source control strategy | 10–15% |
| D3 Design and implement build and release pipelines | 35–40% |
| D4 Design and implement a security and compliance plan | 15–20% |
| D5 Implement an instrumentation strategy | 15–20% |

### D1 Processes and communications (15–20%)
Design traceability and flow of work: a structure for the flow of work (plan, build, deploy and operate phases);
feedback cycles including notifications; tracking work using Azure Boards; traceability including repositories, bugs
and quality.
Design and implement success metrics for DevOps: translate business KPIs into success metrics and standards for
project planning, development, testing, delivery, operations and security; implement queries to evaluate success
metrics by using AI-assisted tools.
Configure collaboration and communication: document a project (wikis, readmes, change logs, releases, licenses, code
owners, process diagrams) by using AI-assisted tools; specify requirements and restrictions for agentic development,
including agents, skills and loops; configure MCP servers, including the Azure DevOps MCP server and GitHub MCP
server; configure integration by using webhooks, MCP servers and skills; configure integration between Azure Boards
and GitHub repositories by using MCP.

### D2 Source control strategy (10–15%)
Branching strategies for Azure DevOps and GitHub: trunk-based, feature branch, release branch, Git worktree, Git
flow and GitHub flow; pull request workflows and merging restrictions with branch policies and branch protection
rules; branch policies and branch protection rules for GitHub Copilot.
Configure and manage repositories: permissions; tags; traceability in repositories (code quality, code coverage,
deep links to the work item or issue); Git hooks that automatically check code; repository-to-repository migration
from Azure DevOps to GitHub; recover or remove specific data by using Git commands.

### D3 Build and release pipelines (35–40%)
Package management: as AZ-400 (Azure Artifacts and GitHub Packages, feeds and views, upstream sources, SemVer and
CalVer, pipeline artifact versioning).
Testing strategy for Azure DevOps pipelines and GitHub Actions: design quality and release gates; implement them by
using GitHub Copilot and MCP servers; comprehensive testing strategy (local, unit, integration, load); tests in a
pipeline (test tasks, test agents, documenting results) and code coverage, by using GitHub Copilot and MCP servers.
Azure DevOps pipelines and GitHub Actions: select a deployment automation solution; design and implement agent or
runner infrastructure (cost, tool selection, licenses, connectivity, maintainability); integration between Azure
Pipelines and GitHub repositories; develop YAML pipelines by using GitHub Copilot; trigger rules; job execution order
(parallelism, multi-stage); reusable elements (YAML templates, task groups, variables, variable groups); checks and
approvals with YAML-based environments; **design and implement GitHub Agentic Workflows**.
Deployments: as AZ-400 (blue-green, canary, ring, progressive exposure, feature flags, A/B; ordered dependency
deployments; load balancing, slots and swap, rolling; hotfix path; resiliency; containers, binaries, scripts and
database tasks).
IaC: recommend a strategy for IaC and configuration management; implement a configuration management strategy for
application infrastructure.
Maintain pipelines: health (failure rate, duration, flaky tests); optimise for cost, time, performance and
reliability; retention strategy for artifacts and dependencies.

### D4 Security and compliance plan (15–20%)
Authentication and authorization: service principals vs managed identities; GitHub Apps, GITHUB_TOKEN and personal
access tokens; secretless authentication in Azure Pipelines and GitHub Actions; Azure DevOps service connections and
PATs; permissions and access levels in Azure DevOps and GitHub; projects in Azure DevOps and GitHub, including ADO
teams.
Sensitive information: integrate Azure Key Vault into Azure Pipelines and GitHub Actions; secrets, keys and
certificates; secure files and GitHub secrets during deployment; prevent leakage.
Scanning: strategy for security, vulnerability and compliance scanning; dependency, code and secret scanning with
GitHub Advanced Security for Azure DevOps and GitHub Advanced Security; connect Microsoft Defender for Cloud DevOps
Security to Azure DevOps and GitHub.

### D5 Instrumentation strategy (15–20%)
Monitoring for Azure DevOps and GitHub: dashboards (flow of work, cycle time, time to recovery, lead time); Azure
Monitor and Log Analytics integrated with Azure DevOps and GitHub; GitHub insights and charts; alerts for Azure
Pipelines and GitHub Actions events.
Monitor Azure workloads by using AI agents: deploy and configure the Azure Copilot Observability Agent; deploy and
configure Azure SRE Agent; investigate and resolve issues raised by Azure SRE Agent.
Analyze metrics by using AI agents: infrastructure indicators (CPU, memory, disk, network); application performance
from telemetry; distributed tracing with Application Insights; collection and management of GitHub Copilot agent
logs; natural-language or basic KQL log queries.
