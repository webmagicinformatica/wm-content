# Planning a large migration: discovery, portfolio assessment, the 7 Rs and migration waves

A company has decided to leave its data centre within eighteen months. It runs about 400 applications on 2,000 servers. Nobody has a complete list, the spreadsheet of owners is three years old, and nobody knows which systems quietly depend on the old billing database. If you start moving servers now, you will break things. A large migration is mostly a planning problem.

## The migration phases

AWS describes large migrations in three phases:

| Phase | What happens |
|---|---|
| **Assess** | Build the **business case**: what you run, what it would cost on AWS, and the value beyond cost. Check organizational readiness. |
| **Mobilize** | Prepare: detailed discovery, a **landing zone** (accounts, networking, security baselines), skills, the migration plan, and a pilot. |
| **Migrate and modernize** | Move applications in **waves**, then improve them on AWS. |

The business case comes first. It decides the budget, the timeline and which applications are worth modernizing.

## Discovery

You can't plan what you can't see. Discovery collects:

- **Inventory**: servers, operating systems, databases and installed software.
- **Utilization**: CPU, memory, disk and network use over time, so you can size instances correctly rather than copy on-premises sizes.
- **Network dependencies**: which servers talk to which, on which ports.

There are two ways to collect it:

- **Agentless** collection runs as an appliance in the virtualization layer and reads data through it, with nothing installed on the servers.
- **Agent-based** collection installs software on each server for deeper detail, such as processes and per-process connections.

On AWS, **AWS Transform** now covers discovery and assessment. The **AWS Transform discovery tool** is an agentless appliance for VMware environments that collects inventory, performance and network connection data. **AWS Transform assessment** takes that data, or exports from a CMDB or partner tools, and produces a business case with instance recommendations and a cost comparison. **AWS Migration Hub** and **AWS Application Discovery Service** are no longer open to new customers, so new projects start in AWS Transform.

## The 7 Rs

Each application gets one strategy:

| Strategy | What it means | Signals that point to it |
|---|---|---|
| **Retire** | Switch it off | Little or no use, duplicate function |
| **Retain** | Keep it where it is, for now | Recent upgrade, hard dependency, compliance limits |
| **Rehost** | Lift and shift to Amazon EC2 | Many servers, a fixed deadline, no budget for change |
| **Relocate** | Move a whole platform without changes, for example VMware workloads to a VMware-based environment on AWS | A large VMware estate that must move quickly |
| **Repurchase** | Replace it with a SaaS product | A commodity function such as email or HR |
| **Replatform** | Small changes for managed services, such as moving a database to Amazon RDS | Reduce operations without a rewrite |
| **Refactor** | Re-architect as cloud-native | New features, large scale or agility needed |

Relocate is easy to confuse with rehost: rehost moves each server to Amazon EC2, while relocate moves the whole platform as it is. Retire and retain are often underestimated: a good assessment usually finds applications nobody needs.

## Dependency mapping and move groups

Applications that talk to each other constantly, with low-latency calls, should move together. A **move group** is a set of applications and servers that migrate in the same cutover window. Network dependency data from discovery shows you the groups; without it, you find a hidden link only when something breaks after the move. Splitting a chatty pair across the data centre and AWS adds latency and data transfer cost, and can break timeouts.

## Migration waves

- **Wave 1**: a few low-risk, well-understood applications with few dependencies. The goal is to learn and prove the process.
- **Later waves** grow in size as the team builds a **migration factory**: repeatable runbooks, tooling and a steady weekly rhythm.
- The **landing zone** must be ready before the first wave: accounts, networking to on premises, identity, logging and guardrails.
- Large, complex or business-critical systems come later, once the factory is proven.

## Worked example

The company with 400 applications:

1. Assess: AWS Transform assessment builds a business case from discovery data.
2. Portfolio: 60 applications are retired, 30 retained, 200 rehosted, 70 replatformed (databases to Amazon RDS), 25 repurchased as SaaS and 15 refactored.
3. Dependencies: the billing database and six applications that call it form one move group.
4. Waves: wave 1 has ten internal tools; waves 2 to 8 grow to 40 applications each; the billing move group goes in a later wave with a planned cutover weekend.

## Try it

This is a planning exercise; nothing is created.

1. List ten applications you know, with their owner, users, size and the systems they call.
2. Assign one of the 7 Rs to each, and write the signal that made you choose it.
3. Draw the dependencies and circle the move groups.
4. Put the groups into three waves, with the lowest risk first.
5. Optionally, open AWS Transform in the console and look at the migration and assessment job types it offers, without creating a job. Nothing to clean up.

## Exam tips

- Many servers, a tight deadline and least effort point to **rehost**.
- Cutting operational work with managed services, without a rewrite, points to **replatform**.
- New features, elastic scale or agility point to **refactor**.
- Discovery and dependency mapping for new projects point to **AWS Transform**, not Migration Hub.

## Key terms

- **Business case:** the cost and value analysis that justifies the migration.
- **Landing zone:** a prepared multi-account AWS environment with networking, identity and guardrails.
- **Move group:** applications and servers that migrate together.
- **Migration wave:** a batch of move groups migrated in one period.
- **Migration factory:** a repeatable process and team that moves waves at a steady pace.
