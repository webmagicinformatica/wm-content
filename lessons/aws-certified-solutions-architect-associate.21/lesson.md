# Migrating applications and databases: Application Migration Service, DMS and Application Discovery

Moving a data centre to AWS is a set of decisions, one per application: what to do with it, in what order, and with which service. A good plan starts with discovery, assigns a strategy to each application, and uses managed migration services to keep downtime short.

## The seven Rs

| Strategy | What happens | Example |
|---|---|---|
| **Retire** | Switch it off | An old reporting tool nobody uses |
| **Retain** | Keep it where it is for now | A system with a recent hardware refresh or a licence tie |
| **Rehost** (lift and shift) | Move servers as they are onto EC2 | A line-of-business app on Windows Server |
| **Relocate** | Move a hypervisor-level platform without changes | vSphere VMs to VMware Cloud on AWS |
| **Replatform** (lift, tinker and shift) | A few changes for a clear gain | Self-managed MySQL to Amazon RDS |
| **Repurchase** | Replace with a SaaS product | An in-house CRM replaced by a SaaS CRM |
| **Refactor** (re-architect) | Redesign as cloud native | A monolith split into containers and serverless functions |

Rehost is fastest; refactor is the most effort and gives the most benefit. Many companies rehost first and optimize later. Move in **waves**: simple, low-risk servers first, then whole applications with their databases, and the most complex, tightly linked systems last.

## Discovery and planning

- **AWS Application Discovery Service** collects server inventory, configuration and utilization. The **agentless collector** gathers VMware VM data; the **Discovery Agent** on each server also captures running processes and **network connections**, which reveal dependencies.
- Discovery data supports migration planning: grouping servers into **applications** and **waves**, and right-sizing EC2 targets. **AWS Migration Hub** closed to new customers on 7 November 2025, and it and **AWS Application Discovery Service** retire on 31 March 2027. New migration planning (discovery, strategy and EC2 recommendations, wave planning) is done in **AWS Transform**. Exam questions may still name Application Discovery Service for dependency mapping.
- **Migration Evaluator** builds a business case from current usage.

## AWS Application Migration Service (rehost)

The recommended lift-and-shift service (the successor to CloudEndure Migration and AWS Server Migration Service):

1. Install the replication agent on each source server (physical, virtual or another cloud).
2. **Continuous block-level replication** copies disks into a low-cost **staging area** in your AWS account.
3. Launch **test instances** as often as needed while the source keeps running.
4. At **cutover**, the final changes replicate, EC2 instances launch, and you redirect users. Downtime is typically minutes.
5. Finalize and retire the source.

## AWS DMS (databases)

- **AWS Database Migration Service** migrates databases with minimal downtime: a **full load** then **change data capture (CDC)**, so the source stays live until cutover.
- **Homogeneous** (same engine, for example MySQL to Aurora MySQL): DMS or native tools.
- **Heterogeneous** (for example Oracle to Aurora PostgreSQL): **DMS Schema Conversion** converts the schema and code (views, procedures) and reports what needs manual work; then DMS moves the data.
- DMS can also target S3, DynamoDB, Redshift and other stores.

## AWS Elastic Disaster Recovery

Uses the same continuous replication into a staging area, but for **recovery**, not migration: the source keeps running and stays protected, and recovery instances launch in AWS only during a disaster or a drill.

## VMware Cloud on AWS

Runs VMware vSphere, vSAN and NSX on dedicated AWS bare-metal hosts. Workloads **relocate** with the same tools and VMs, with no conversion, and can then use AWS services nearby. Check the current documentation for how it is sold and supported.

Amazon Elastic VMware Service (Amazon EVS) runs VMware Cloud Foundation in your own VPC and is another relocate target; check the current documentation.

## Worked example

| Workload | Strategy | Service |
|---|---|---|
| 150 Linux and Windows app servers | Rehost | AWS Application Migration Service |
| Oracle database | Replatform to Aurora PostgreSQL | DMS Schema Conversion, then AWS DMS with CDC |
| VMware cluster of 40 VMs | Relocate | VMware Cloud on AWS |
| Old intranet | Retire | None |
| Mainframe batch | Retain for now | None |

Discovery agents ran for several weeks first, so servers that talk to each other move in the same wave.

## Try it

1. Open **AWS Application Migration Service** in us-east-1 and read the **Source servers** page and settings (the service asks to initialize the first time; you can stop there).
2. Open **AWS DMS** and look at **Schema conversion** and **Database migration tasks** in the menu.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions about "lift and shift servers with minimal downtime" point to AWS Application Migration Service, not DMS.
- "Migrate a database with minimal downtime" points to AWS DMS with CDC; "different engine" adds DMS Schema Conversion.
- "Identify dependencies between on-premises servers" points to Application Discovery Service with agents (it retires on 31 March 2027; new migration planning uses AWS Transform).
- "Move VMware workloads without changes" points to VMware Cloud on AWS.
- "Replicate on-premises servers for recovery, not migration" points to AWS Elastic Disaster Recovery.

## Key terms

- **Rehost**: moving a server unchanged to EC2.
- **Replatform**: small changes during migration for a clear benefit.
- **Cutover**: the switch from the source to the migrated system.
- **Change data capture (CDC)**: replicating ongoing changes after a full load.
- **Migration wave**: a group of applications moved together.
