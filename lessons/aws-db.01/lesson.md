# Amazon RDS: Multi-AZ, read replicas, backups and RDS Proxy

A shop's database runs on one server. When it fails at night, the shop is down until someone restores a backup, and every afternoon reporting queries slow down checkout. **Amazon Relational Database Service (RDS)** addresses both with managed features: **Multi-AZ** for availability, **read replicas** for read scale, automated **backups**, and **RDS Proxy** for connection-heavy clients.

## What RDS manages

- **Engines**: MySQL, PostgreSQL, MariaDB, Oracle, Microsoft SQL Server and IBM Db2. (Amazon Aurora is covered separately.) Choose an open-source engine for new applications unless one needs a commercial engine or licence.
- AWS handles provisioning, OS and engine patching in a **maintenance window**, backups, monitoring and hardware replacement. You do not get OS access (RDS Custom exists for Oracle and SQL Server when you do need it).
- You choose the **instance class** and **storage**: General Purpose SSD (gp3) or **Provisioned IOPS** SSD (io1/io2) for steady, high I/O. **Storage auto scaling** grows storage automatically when free space runs low, up to a maximum you set.

## Multi-AZ: availability

| | Multi-AZ DB instance | Multi-AZ DB cluster |
|---|---|---|
| Standbys | One, in another AZ | Two, in two other AZs |
| Replication | Synchronous | Semi-synchronous |
| Readable standby | No | Yes, through a reader endpoint |
| Engines | All RDS engines | MySQL and PostgreSQL |
| Failover | Automatic, typically one to two minutes | Automatic, typically faster |

- Every write is committed to the standby as well, so failover loses no committed data.
- On failure of the primary, its AZ, its storage, or during some maintenance, RDS **fails over** automatically. The **DNS endpoint stays the same** and points to the new primary; applications reconnect.
- **Multi-AZ is for availability, not read scale** (except the readable standbys of a Multi-AZ DB cluster).

## Read replicas: read scale and DR

- Changes are copied **asynchronously**, so replicas can lag slightly behind (replica lag).
- Up to **15 read replicas** for MySQL, MariaDB, PostgreSQL and SQL Server (fewer for Oracle and Db2; check the documentation). Each has its own endpoint.
- Replicas can be in the **same Region or another Region**. Cross-Region replicas serve distant readers and act as a **disaster recovery** copy.
- A replica can be **promoted** to a standalone, writable database. Promotion breaks replication.
- A replica can itself be Multi-AZ.

## Backups

| | Automated backups | Manual snapshots |
|---|---|---|
| When | Daily, during the backup window, plus transaction logs | Whenever you choose |
| Restore | **Point-in-time recovery** to any second in the retention period (typically up to about the last five minutes) | That snapshot's moment |
| Kept | Retention of 1 to **35 days** | Until you delete them |
| Copy | Can be replicated to another Region | Can be copied to another Region or shared with another account |

A restore always creates a **new DB instance** with a new endpoint. AWS Backup can manage RDS backups with other services.

## RDS Proxy

- Many short-lived clients, especially **AWS Lambda**, open and close connections fast, using database memory and CPU.
- **RDS Proxy** keeps a **pool** of database connections and shares them across clients.
- It reads credentials from **AWS Secrets Manager**, and clients can use **IAM authentication**.
- During a Multi-AZ failover, it keeps client connections open and sends them to the new primary, reducing failover time for applications.
- It runs inside your VPC and is not reachable from the internet.

## Worked example

The shop runs PostgreSQL on RDS with **Multi-AZ** in two AZs, gp3 storage with storage auto scaling, and backups retained for 14 days. Two **read replicas** serve reporting and the product catalogue, and a third replica in another Region is the DR plan: if the main Region fails, the team promotes it and points the application at it. Order processing runs on Lambda through **RDS Proxy**. A manual snapshot is taken before every engine upgrade.

## Try it

1. In the RDS console, choose **Create database**, then **Standard create** and **PostgreSQL**. Under **Templates**, compare the **Availability and durability** options offered for **Production** and **Dev/Test**.
2. Read the **Backup** section: retention period and backup window.
3. Choose **Cancel**: nothing is created, so there is nothing to clean up.

## Exam tips

- "Highly available database with automatic failover" points to Multi-AZ; "read-heavy" or "reporting slows production" to read replicas.
- "Recover from a Region failure with a low RPO" can point to a cross-Region read replica that you promote.
- "Restore to the state five minutes before a bad change" points to point-in-time recovery.
- "Lambda functions exhaust database connections" points to RDS Proxy.
- Encryption must be chosen at creation; to encrypt an existing database, restore from an encrypted copy of a snapshot.

## Key terms

- **Multi-AZ**: a synchronous standby in another AZ with automatic failover.
- **Read replica**: an asynchronous, readable copy of a database.
- **Promotion**: turning a replica into a standalone writable database.
- **Point-in-time recovery**: restoring to any second within the backup retention period.
- **Connection pooling**: sharing a few database connections among many clients.
