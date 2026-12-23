# Database service tiers and compute: vCore, DTU, General Purpose, Business Critical, Hyperscale and serverless

Choosing Azure SQL Database is only half the decision. The same database can cost very different amounts and behave very differently depending on its purchasing model, service tier and compute tier. These choices are where the exam tests requirements such as latency, size and cost.

## Two purchasing models

| Model | What you choose | Notes |
|---|---|---|
| **vCore** | Number of vCores, hardware, and storage separately | Recommended for most designs; **Azure Hybrid Benefit** and **reserved capacity** apply; offers Hyperscale and serverless |
| **DTU** | A bundle of compute, memory and I/O: **Basic**, **Standard** or **Premium** | Simpler, fixed sizes, fewer options; fine for small predictable databases |

You can move a database from DTU to vCore later.

## Service tiers (vCore)

| Tier | Storage and architecture | Best for |
|---|---|---|
| **General Purpose** | Compute with **remote** premium storage; HA by failing over compute | Most business workloads, budget-oriented |
| **Business Critical** | **Local SSD** with several replicas in an Always On availability group; one **built-in readable replica** | Lowest latency, high transaction rates, fastest failover, read scale-out at no extra cost |
| **Hyperscale** | Separate compute, page servers and log service; storage up to **128 TB** | Large and growing databases, fast scaling, near-instant backups and restores, **named** and **HA replicas** |

Hyperscale is a strong default for new databases of any size: it now costs about the same as General Purpose per vCore, and it grows without migration.

## Compute tiers

- **Provisioned:** a fixed number of vCores, billed per hour. Best for steady, predictable load.
- **Serverless:** compute scales automatically between a **minimum and maximum vCores**, and you pay **per second** for what is used. In **General Purpose**, the database can **auto-pause** after a period of inactivity, so you pay only for storage; the first connection after a pause waits while it resumes. Serverless is also available in Hyperscale, where auto-pause is in preview.

## Elastic pools

An **elastic pool** gives many databases a shared set of resources (vCores or eDTUs). Each database uses what it needs when it needs it, within per-database minimum and maximum settings. Pools suit **SaaS apps with a database per tenant** and databases whose busy times don't overlap: the pool is sized for the combined peak, not for every database's peak.

## SQL Managed Instance tiers

- **General Purpose**, and **Next-gen General Purpose** with faster, more flexible storage and IOPS.
- **Business Critical**, with local storage and a readable replica.
- **Instance pools** host several small instances on shared, pre-provisioned capacity.

## Exam patterns

- "**Intermittent** use, minimise cost": **serverless** with auto-pause.
- "**Hundreds of small tenant databases** with unpredictable use": **elastic pool**.
- "Database will grow to **50 TB**": **Hyperscale**.
- "**Lowest latency**, readable replica included": **Business Critical**.
- "Use existing licences": **vCore** with Azure Hybrid Benefit.

## Worked example

A software company has four needs. Its trading engine database handles thousands of small transactions a second and needs the fastest failover: **Business Critical**, provisioned, with the built-in replica serving reports. An internal survey tool is used for a few hours a month: **General Purpose serverless** with auto-pause after an hour. A SaaS product gives each of 300 customers their own database, most of them quiet most of the time: an **elastic pool**. Its analytics store expects 40 TB within two years: **Hyperscale**, which scales storage automatically.

## Try it

1. In the portal, start creating a single database and select **Configure database**.
2. Switch between **General Purpose**, **Business Critical** and **Hyperscale**, and between **Provisioned** and **Serverless**, and watch the estimated cost.
3. Set serverless with a minimum of 0.5 vCores and **Auto-pause** after one hour.
4. Close without creating, or delete the resource group if you created anything.

## Exam tips

- Lowest latency and a free readable replica: **Business Critical**.
- Up to 128 TB and fast scaling: **Hyperscale**.
- Intermittent use: **serverless**, with auto-pause in General Purpose.
- Many databases with uneven use: **elastic pool**.

## Key terms

- **vCore model:** choose compute and storage separately.
- **DTU model:** bundled compute, memory and I/O in fixed sizes.
- **Hyperscale:** a tier with distributed storage up to 128 TB.
- **Serverless:** compute that scales automatically and bills per second.
- **Elastic pool:** shared resources for many databases.
