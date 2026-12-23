# Azure Pipelines or GitHub Actions: choosing an automation solution and its runner infrastructure

A team keeps its code in GitHub, its work items in Azure Boards and its releases in Azure Pipelines. A new project starts, and someone asks the obvious question: which one should build and deploy it? And once that is settled, a second question follows: whose machines should run the jobs? Both decisions shape cost, security and how much work the platform team takes on.

## Choosing the automation solution

Both Azure Pipelines and GitHub Actions can build any language and deploy to any cloud, so the choice comes from your situation, not from a missing feature.

| Question | Leans to Azure Pipelines | Leans to GitHub Actions |
|---|---|---|
| Where does the code live? | Azure Repos, or several hosts | GitHub |
| What do you already run? | Many existing pipelines, templates and variable groups | Existing workflows and marketplace actions |
| Which features do you need? | Environments with checks and approvals, extends templates, test plans | Environments with protection rules, reusable workflows, a large marketplace |
| Compliance and audit | Azure DevOps project security and audit | GitHub rulesets, audit log and Advanced Security |
| Team skills | Azure DevOps experience | GitHub experience |

Mixed answers are normal. Azure Pipelines can build a GitHub repository through a GitHub connection, and GitHub Actions can deploy to Azure with `azure/login@v2` and workload identity federation. Pick one main tool per product, so people learn one way of working.

## Hosted runners and agents

**Microsoft-hosted agents** (Azure Pipelines) and **GitHub-hosted runners** (GitHub Actions) are virtual machines that the vendor runs for you:

- **No maintenance**: the images are patched and updated for you.
- **Clean every time**: each job gets a fresh machine, so nothing leaks from one job to the next.
- **Billing**: Azure Pipelines charges by **parallel jobs**; GitHub Actions charges by **minutes** beyond those included in your plan.
- **Larger runners** on GitHub give more CPU, memory or GPUs, and fixed IP addresses, at a higher per-minute price.

The limits: hosted machines run on the public internet, have a fixed set of preinstalled tools, and you can't keep a warm cache between jobs.

## Self-hosted agents and runners

A **self-hosted** agent or runner is software you install on your own machine, VM or container. Choose it when you need:

- access to a **private network**, such as a database with no public endpoint;
- **special tools** or licensed software that hosted images don't have;
- **GPUs** or unusual hardware;
- a warm cache or large local data that makes builds faster.

The price is responsibility: **you patch, secure and scale them**. A self-hosted runner that serves a public repository is a known risk, because anyone can open a pull request that runs code on it.

## Licences and cost

- **Azure Pipelines** has a free tier of Microsoft-hosted and self-hosted parallel jobs, and you buy more parallel jobs as you grow. New organizations may need to request the free grant.
- **GitHub Actions** includes a number of minutes each month depending on your plan, then bills per minute; larger runners always cost more per minute.
- **Self-hosted runners on GitHub** have not been billed against your included minutes. GitHub announced a per-minute platform charge for self-hosted runners in December 2025 and then postponed it, so check the current pricing page. Self-hosted agents in Azure Pipelines still need **self-hosted parallel jobs**.

Prices and included amounts change, so check the current pricing pages before you plan a budget.

## Connectivity

When jobs must reach private resources:

- **Private endpoints** keep services such as Azure Key Vault or a storage account off the internet; your runner must be inside the network to reach them.
- **GitHub Azure private networking** places GitHub-hosted runners in a subnet of your Azure virtual network, so you get hosted runners with private access.
- **Managed DevOps Pools** run Azure Pipelines agents that Microsoft manages, and can be injected into your virtual network.
- **Proxies and firewall allowlists**: self-hosted machines must reach the service's own endpoints; check the current documentation for the hosts to allow.

## Maintainability

Treat runners like cattle, not pets:

- **Ephemeral**: one job per machine, then it is thrown away (`./config.sh --ephemeral` for a GitHub runner).
- **Autoscaled**: add machines when jobs queue and remove them when idle, for example with Actions Runner Controller on Kubernetes or with Managed DevOps Pools.
- **Built from images** you create and patch on a schedule, so every runner starts identical.

## Worked example

octo-app's code is in GitHub. Its integration tests need a database that has only a private endpoint in Azure.

1. **Solution**: GitHub Actions, because the code, pull requests and reviews already live in GitHub.
2. **Runners**: GitHub-hosted runners for build and unit tests; no maintenance.
3. **Private access**: a larger runner with Azure private networking for the integration test job, instead of a self-managed VM.
4. **Deployment**: `azure/login@v2` with workload identity federation, so no secrets are stored.

## Try it

1. List the repositories, private resources and special tools one of your products needs.
2. Fill in the decision table above for that product.
3. Mark each job as hosted or self-hosted, and note who would patch the self-hosted ones.
4. Nothing to clean up.

## Exam tips

- Both tools deploy anywhere; choose by code location, existing investment, features, compliance and skills.
- Hosted runners: no maintenance, clean images; self-hosted: private networks and special tools, but you maintain them.
- Azure Pipelines bills by parallel jobs; GitHub Actions by minutes beyond the plan's included amount.
- For private access without managing VMs: GitHub Azure private networking or Managed DevOps Pools with VNet injection.

## Key terms

- **Parallel job**: the Azure Pipelines unit of capacity; one job running at a time.
- **Self-hosted runner or agent**: build software running on machines you manage.
- **Ephemeral runner**: a runner that takes one job and is then removed.
- **VNet injection**: placing build machines inside your Azure virtual network.
