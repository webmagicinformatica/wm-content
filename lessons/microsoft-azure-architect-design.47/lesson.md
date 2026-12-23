# Migrating with the Cloud Adoption Framework: plan, assess, migrate and optimise

A company has 400 servers in a datacentre whose lease ends in eighteen months. The first instinct is to start copying virtual machines. The Cloud Adoption Framework for Azure suggests a calmer order: decide why you are moving, decide what happens to each workload, prepare the destination, then move in waves and improve as you go.

## The migration process

The Cloud Adoption Framework (CAF) describes migration as a repeatable process:

1. **Plan and prepare:** the business case, the skills plan, and the **landing zone** that workloads will move into (identity, networking, policy, management).
2. **Assess:** discover what you have, its dependencies, its readiness for Azure and its likely cost.
3. **Migrate:** replicate, test, cut over, and confirm that the workload works in Azure.
4. **Optimise and decommission:** right-size, add backup and monitoring, hand over to operations, and switch off the source.

## Strategies for each workload

Each workload gets one strategy, sometimes called the "Rs":

| Strategy | What it means | Typical clue |
|---|---|---|
| **Retire** | Switch it off | Nobody uses it |
| **Retain** | Leave it where it is for now | Regulatory or technical blocker |
| **Rehost** | Move as is to Azure VMs ("lift and shift") | Speed, no code changes |
| **Replatform** | Small changes to use a managed service | Move a database to Azure SQL Managed Instance |
| **Refactor** | Change code to fit PaaS better | Move an app to App Service or containers |
| **Rearchitect** | Change the architecture | Split a monolith into microservices |
| **Rebuild** | Write it again cloud-native | The old code can't be saved |
| **Replace** | Buy SaaS instead | A standard CRM or email system |

Rehost is fastest and least risky but keeps old problems; refactor and rearchitect take longer and unlock more cloud benefits. Many programmes rehost first to meet a deadline, then modernise.

## Migration waves

Group workloads into **waves** by dependency, risk and business priority:

- start with **pilot** workloads that are low risk, so the team learns the tools;
- keep tightly connected servers in the same wave, using dependency analysis;
- leave the most critical or complex systems for later waves, when the process is proven.

## The business case

The **Azure Migrate business case** compares the cost of staying on-premises with running in Azure, including **Azure Hybrid Benefit** for existing Windows Server and SQL Server licences and the savings from right-sizing. Treat it as an estimate to refine with real assessment data.

## People and process

- A **cloud centre of excellence** (or platform team) owns the landing zone, standards and tooling.
- **Change management** prepares the business for cut-over windows.
- An **operations handover** makes sure monitoring, backup, patching and support are in place before the source is switched off.

## Worked example

The 400-server datacentre:

- 60 servers nobody can name an owner for are investigated, and 25 are **retired**.
- A licensing system tied to a hardware dongle is **retained** for now.
- 250 Windows and Linux servers are **rehosted** in waves to meet the lease date.
- 30 SQL Server instances are **replatformed** to Azure SQL Managed Instance.
- The customer portal is **refactored** to App Service after the first waves.
- The on-premises email system is **replaced** with SaaS.

The first wave is ten low-risk internal servers, moved into a landing zone built before any migration starts.

## Try it

1. Make a table of five applications you know.
2. Give each one a CAF strategy and the requirement that decided it.
3. Group them into two waves and write why each is in its wave.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Move quickly, no code changes" points to rehost.
- "Move to a managed database with minimal changes" points to replatform.
- "Swap for a SaaS product" points to replace.
- Build the landing zone before the first wave; migrations land in it.

## Key terms

- **Rehost:** move a workload unchanged to Azure infrastructure.
- **Replatform:** move with small changes to use managed services.
- **Refactor:** change code to fit a platform service.
- **Migration wave:** a group of workloads moved together.
- **Business case:** a cost comparison of staying on-premises versus moving to Azure.
