# Azure DevOps services: Boards, Repos, Pipelines, Test Plans and Artifacts

A team lead asks you to "set the project up in Azure DevOps". Before you create anything, it helps to know what Azure DevOps actually is: not one tool, but five services that share one sign-in, one permission model and one place to link work to code.

## Azure DevOps Services and Azure DevOps Server

- **Azure DevOps Services** is the cloud offering at `dev.azure.com`. Microsoft runs it, updates it every few weeks and backs it up.
- **Azure DevOps Server** is the self-hosted product you install in your own data centre. It gets the same features later, in larger releases, and you run upgrades and backups yourself.

Most new work uses Azure DevOps Services. Teams choose Azure DevOps Server when data must stay on their own network.

In the cloud service, an **organization** (for example `dev.azure.com/my-org`) holds one or more **projects**. A project is the boundary for work items, repositories, pipelines and permissions. In each project's settings you can turn individual services off, so a project that only tracks work can hide Repos and Pipelines.

## The five services

| Service | What it does | Typical use |
|---|---|---|
| **Azure Boards** | Work items, backlogs, sprints and Kanban boards | Plan and track features, user stories, bugs and tasks |
| **Azure Repos** | Git repositories with pull requests and branch policies | Store code and review changes |
| **Azure Pipelines** | Build, test and release automation, defined in YAML | CI/CD for any language, any cloud, any Git host |
| **Azure Test Plans** | Manual and exploratory testing, test suites and test cases | Planned manual testing with traceable results |
| **Azure Artifacts** | Package feeds for NuGet, npm, Maven, Python and Universal Packages | Share internal packages and cache public ones |

A few details matter for design questions:

- **Azure Repos** offers Git and the older Team Foundation Version Control (TFVC). New repositories should use Git; TFVC is the legacy option.
- **Azure Pipelines** isn't limited to Azure Repos. It builds code from GitHub, Bitbucket and other Git hosts, and deploys to Azure, other clouds and on-premises servers.
- **Azure Test Plans** is a paid extra: a user needs the Basic + Test Plans access level (or a qualifying Visual Studio subscription) to author test plans.

## What is free, and what to request

- The first **five users with Basic access** in an organization are free. **Stakeholder** access, which covers work items and boards, is free for any number of users.
- **Azure Artifacts** includes 2 GiB of storage per organization at no charge.
- **Azure Pipelines**: a new organization gets one free Microsoft-hosted parallel job only after you **request the free grant** with a form (it can take a few business days). One self-hosted parallel job is free, so you can run pipelines on your own machine while you wait.

Check the current Azure DevOps pricing page for amounts and limits beyond these.

## Azure DevOps and GitHub together

You don't have to choose one platform for everything. Common combinations:

- Code in **GitHub**, planning in **Azure Boards**: the Azure Boards app links commits and pull requests to work items.
- Code in **GitHub**, CI/CD in **Azure Pipelines**: the Azure Pipelines app reports build results back to the pull request.
- Everything in Azure DevOps, with GitHub Advanced Security for Azure DevOps for scanning.

Microsoft's direction is GitHub for new code and GitHub Copilot features, but Azure DevOps remains fully supported, and many organizations run both for years.

## Worked example

Asha's team builds a web shop. Product owners plan in **Azure Boards**, developers keep the code in a **GitHub** repository, and releases run through **Azure Pipelines** with approvals before production. Their internal npm packages live in an **Azure Artifacts** feed that also proxies npmjs.com. Testers use **Azure Test Plans** for a short manual checklist before each release. One organization, one project, five services used where each fits.

## Try it

1. Go to `dev.azure.com` and create a free organization.
2. Create a private project with Git as version control and the Agile process.
3. Open **Project settings > Overview** and look at the list of Azure DevOps services; turn **Test Plans** off and back on.
4. Open **Organization settings > Billing** to see the free users, then **Organization settings > Parallel jobs** to see your free parallel jobs.
5. Clean up: keep the organization if you plan to practise; otherwise delete the project under **Project settings > Overview > Delete**.

## Exam tips

- Match the need to the service: planning and tracking is Boards, code review is Repos, CI/CD is Pipelines, manual testing is Test Plans, package feeds are Artifacts.
- Azure Pipelines can build a GitHub repository; you don't need to move code to Azure Repos to use it.
- Stakeholder access is free and covers boards and work items; choose it for people who only track work.
- A new organization has no free Microsoft-hosted parallel job until the free grant is approved; a self-hosted agent is the workaround.
- Azure DevOps Server is the self-hosted choice when data must stay on your own network.

## Key terms

- **Organization**: the top-level container in Azure DevOps Services, at `dev.azure.com/<name>`.
- **Project**: holds work items, repositories, pipelines and permissions for one product or team group.
- **Parallel job**: one pipeline job running at a time; more parallel jobs mean more concurrent runs.
- **Stakeholder**: a free access level for people who plan and track work.
- **Feed**: an Azure Artifacts store for packages.
