# Amazon Aurora: clusters, replicas, Serverless v2 and Global Database

A growing application on MySQL needs faster failover, more read capacity, capacity that follows a busy morning and a quiet night, and a copy in another Region. **Amazon Aurora** is a relational database built for AWS, compatible with **MySQL** and **PostgreSQL**, that separates compute from a shared, self-healing storage layer.

## The Aurora cluster

- **Cluster volume**: data is stored as **six copies across three Availability Zones**. It grows automatically up to **256 TiB** (check the documentation for your engine version), so you never size storage. Aurora tolerates losing a whole AZ, and repairs damaged data automatically.
- **Writer**: one primary instance handles all writes.
- **Aurora Replicas**: up to **15** readers that use the same volume, so they do not copy data and usually lag the writer by only milliseconds. **Aurora Auto Scaling** can add and remove replicas with load.
- **Endpoints**: the **cluster (writer) endpoint** always points to the current writer; the **reader endpoint** spreads connections across replicas; **custom endpoints** group chosen instances (for example, larger ones for analytics).
- **Failover**: if the writer fails, Aurora promotes a replica (you can set priority tiers), typically in about 30 seconds, and the writer endpoint follows it. Without replicas, Aurora creates a new writer, which takes longer.

## Aurora Serverless v2

- Capacity is measured in **Aurora capacity units (ACUs)**, each a combination of memory, CPU and networking.
- It scales up and down **in fine-grained steps within seconds** as load changes, and you pay for the capacity used per second.
- You set a **minimum and maximum** ACU. Check the documentation for the current range, including whether your engine version can pause at zero capacity.
- Serverless v2 and **provisioned** instances can be mixed in one cluster, for example a provisioned writer with serverless readers.
- Fits variable or unpredictable workloads, development and test databases, and many databases with different peaks.

## Aurora Global Database

- One **primary Region** takes writes; storage-level replication copies data to up to **ten secondary Regions** with typical lag **under one second**, with little impact on the primary.
- Each secondary Region has read-only instances that serve local users with low latency.
- For **disaster recovery**, promote a secondary Region to take writes, usually within minutes (an RPO of about a second and an RTO of minutes). A **switchover** moves the primary Region with no data loss for planned changes.
- **Write forwarding** lets applications in a secondary Region send writes that are forwarded to the primary.

## Useful features

- **Backtrack** (Aurora MySQL): rewinds the cluster in place to an earlier time, without restoring a backup.
- **Cloning**: creates a new cluster quickly using copy-on-write, sharing unchanged data with the source. Ideal for test copies of production.
- **Storage configurations**: **Aurora Standard** charges per I/O request; **Aurora I/O-Optimized** has no I/O charges but higher instance and storage prices. Choose I/O-Optimized when I/O is a large share of the bill; check the current pricing page.
- Backups are continuous with point-in-time recovery, as in RDS.

## Aurora vs RDS

| | Amazon Aurora | Amazon RDS |
|---|---|---|
| Engines | MySQL- and PostgreSQL-compatible | MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Db2 |
| Storage | Shared, six copies in three AZs, auto-growing | Per instance (EBS), sized with auto scaling |
| Read scale | Up to 15 low-lag replicas | Up to 15 asynchronous replicas (MySQL, MariaDB, PostgreSQL, SQL Server) |
| Failover | Typically about 30 seconds | Typically one to two minutes (Multi-AZ DB instance) |
| Multi-Region | Global Database, under a second of lag | Cross-Region read replicas |
| Cost | Higher per instance-hour | Lower for small, simple databases |

## Worked example

The application moves to an Aurora PostgreSQL-compatible cluster: a provisioned writer and two Serverless v2 readers (minimum and maximum ACUs set to cap cost) across three AZs, with the reader endpoint used for catalogue queries. A Global Database adds a secondary Region for DR and for users on another continent. Developers get a clone of production each week to test schema changes.

## Try it

1. In the RDS console, choose **Create database**, **Standard create**, **Aurora (PostgreSQL Compatible)**.
2. Look at **Instance configuration**: choose **Serverless v2** and see the minimum and maximum capacity fields. Look at **Cluster storage configuration** for Standard and I/O-Optimized.
3. Choose **Cancel**: nothing is created, so there is nothing to clean up.

## Exam tips

- "Cross-Region disaster recovery with an RPO of about a second and an RTO of minutes" points to Aurora Global Database.
- "Unpredictable or intermittent database load, least management" points to Aurora Serverless v2.
- "Up to 15 low-latency read replicas and fast failover" points to Aurora.
- "Undo a mistake quickly without restoring" points to Backtrack (Aurora MySQL).
- "Copy production for testing quickly and cheaply" points to Aurora cloning.

## Key terms

- **Cluster volume**: Aurora's shared storage, six copies across three AZs.
- **Aurora Replica**: a reader instance on the shared volume.
- **Reader endpoint**: one endpoint that spreads connections across replicas.
- **ACU**: Aurora capacity unit, the measure of Serverless v2 capacity.
- **Global Database**: one Aurora database spanning several Regions.
