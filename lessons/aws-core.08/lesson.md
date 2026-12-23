# Migrating to AWS: the 7 Rs and the AWS migration services

A company has three hundred applications in its data centre and a lease that ends in eighteen months. Some applications are critical, some are barely used, and a few nobody fully understands. Moving them all the same way would be slow and risky. Instead, each application gets a **migration strategy**, and AWS provides services for each step of the journey.

## The 7 Rs

AWS describes seven common migration strategies, from least change to most change:

| Strategy | What happens | Example |
|---|---|---|
| **Retire** | Switch the application off | An old reporting tool nobody uses |
| **Retain** | Keep it where it is for now | A system that must stay on premises for another year |
| **Rehost** ("lift and shift") | Move it as it is to Amazon EC2 | A web application moved server by server |
| **Relocate** | Move a whole virtualised environment without changing it | VMware workloads moved to VMware Cloud on AWS |
| **Replatform** ("lift, tinker and shift") | Move with a few cloud optimisations, without changing the core | A self-managed database moved to Amazon RDS |
| **Repurchase** ("drop and shop") | Replace with a different product, often SaaS | An on-premises CRM replaced by a SaaS CRM |
| **Refactor / re-architect** | Redesign to be cloud-native | A monolith rebuilt with AWS Lambda and Amazon DynamoDB |

What drives the choice: how quickly it must move, the cost and risk of change, the team's skills, licensing, and the benefit you want. **Rehost** is fast and low-risk but gains the least; **refactor** gains the most but takes the longest. Many companies rehost first, then modernise later.

## AWS services for each step

**Discover and plan**

- **AWS Application Discovery Service** collects information about on-premises servers: configuration, usage and the network dependencies between them, so you know what moves together.
- **Migration Evaluator** builds a business case: what your current estate would cost on AWS.
- **AWS Migration Hub** gives one place to track the progress of migrations across tools.

AWS Application Discovery Service and AWS Migration Hub closed to new customers on 7 November 2025; **AWS Transform** is AWS's recommended path for discovery and migration planning. Both still appear in the exam guide, so learn what they do.

**Move servers**

- **AWS Application Migration Service** is the main service for **rehosting**: it continuously replicates source servers (physical, virtual or in another cloud) to AWS at the block level, lets you test, and then cuts over with minimal downtime.

**Move databases**

- **AWS Database Migration Service (AWS DMS)** moves data from a source database to a target. The source keeps working during the move, and **ongoing replication** keeps the target in sync until you switch over. It works for **homogeneous** moves (same engine, such as MySQL to Amazon RDS for MySQL) and **heterogeneous** moves (different engines).
- **AWS Schema Conversion Tool (AWS SCT)** converts the schema and code (tables, views, stored procedures) from one database engine to another, for example Oracle to Amazon Aurora PostgreSQL. It is needed for heterogeneous moves; AWS DMS also offers schema conversion in the console.

**Guidance**: **AWS Prescriptive Guidance** publishes migration strategies and step-by-step patterns, and **AWS Partners** can do the work with you. Large data transfers and hybrid storage are covered with the storage services.

## Worked example: three applications, three strategies

| Application | Strategy | AWS services |
|---|---|---|
| Old intranet, rarely used | Retire | None |
| Customer website on Linux servers | Rehost | Application Discovery Service, then Application Migration Service |
| Orders database on Oracle | Refactor (re-architect) to Amazon Aurora PostgreSQL, because the engine changes | AWS SCT to convert, AWS DMS with ongoing replication, then cut over |

All three are tracked in **AWS Migration Hub**.

## Try it

1. Open the **AWS Transform** page on aws.amazon.com and read how it discovers servers and plans migrations.
2. Open **AWS Application Migration Service** and **AWS Database Migration Service** and read their getting started pages. Don't create anything; nothing to clean up.

## Exam tips

- "Move quickly with no changes" is **rehost**; "move to a managed database without changing the application" is **replatform**; "switch to a SaaS product" is **repurchase**.
- "Keep the source database running and in sync during migration" points to **AWS DMS** (ongoing replication).
- "Convert from Oracle or SQL Server to a different engine" needs **AWS SCT** (or DMS schema conversion).
- "Find servers and their dependencies" is **AWS Application Discovery Service**; "build the business case" is **Migration Evaluator**; "track progress" is **AWS Migration Hub**.

## Key terms

- **Lift and shift**: rehosting an application without changes.
- **Homogeneous migration**: same database engine at source and target.
- **Heterogeneous migration**: different engines; the schema needs converting.
- **Cutover**: the moment traffic switches from the old system to the new one.
