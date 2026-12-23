# High availability for relational data: zone redundancy, replicas and failover groups

Compute can be rebuilt from code in minutes, but a database holds state that can't simply be redeployed. High availability for relational data means keeping a current copy ready somewhere else, and making sure the application can find it when the primary fails.

## Built-in high availability in Azure SQL Database

Every Azure SQL database has high availability built in. You choose whether it also survives a **zone** failure:

| Tier | How HA works | Zone redundancy |
|---|---|---|
| **General Purpose** | Compute fails over to a spare node; data on remote storage | Optional: zone-redundant compute and storage |
| **Business Critical** | A replica set of several nodes with local storage, kept in sync, like an Always On availability group | Optional: replicas placed across zones |
| **Hyperscale** | Compute nodes over distributed page servers; add **HA replicas** for fast failover | Optional: zone-redundant HA replicas and storage |

Zone-redundant configurations raise the SLA to 99.995% for some tiers. Turning zone redundancy on is a setting, with no change to the application.

## Active geo-replication

**Active geo-replication** (Azure SQL Database only) creates up to **four readable secondaries** in the same or other regions. Replication is asynchronous, usually seconds behind. Failover is **per database** and started by you; after failover the application must connect to the new server name.

## Failover groups

A **failover group** manages geo-replication for a **group of databases** that fail over together. It provides two **listener endpoints** that keep their names after failover:

- **Read-write listener:** `<group-name>.database.windows.net` always points to the current primary.
- **Read-only listener:** `<group-name>.secondary.database.windows.net` points to the secondary, for reports.

Failover groups work for **Azure SQL Database** and **SQL Managed Instance** (where they are the geo-DR option). Set the failover policy to **customer-managed** (recommended), so you decide when to fail over, or Microsoft-managed with a grace period.

## SQL Server on Azure VMs

When you run SQL Server yourself:

- **Always On availability groups** with replicas in **different zones** (synchronous commit within a region) and an asynchronous replica in another region for DR.
- **Failover cluster instances** with shared storage such as Premium SSD v2 shared disks or Azure NetApp Files.
- Use a **distributed network name** or an internal load balancer for the listener.

## Open-source flexible servers

**Azure Database for PostgreSQL flexible server** and **MySQL flexible server**:

- **High availability** with a **standby server**, either **same-zone** or **zone-redundant** (standby in another zone), with synchronous replication and automatic failover.
- **Read replicas**, including in other regions, for read scale and for regional DR: you **promote** a replica when needed.

## Exam patterns

- "**Connection string must not change** after failover": **failover group** listeners.
- "**SQL Managed Instance** in two regions": a **failover group**.
- "Survive a **zone** failure with no app change": turn on **zone redundancy**.
- "Up to **four readable secondaries** for one database": **active geo-replication**.
- "SQL Server on VMs across zones": **Always On availability groups**.

## Worked example

An online bank runs Azure SQL Database (Business Critical) for accounts and PostgreSQL flexible server for a rewards app. Requirements: survive a datacentre failure without data loss; recover from a region outage within an hour; no connection string changes; reports must not slow the primary. The design: Business Critical with **zone redundancy**; a **failover group** to the paired region with a **customer-managed** policy; the app connects to the **read-write listener** and reports to the **read-only listener**; PostgreSQL with **zone-redundant HA** and a **cross-region read replica** that can be promoted.

## Try it

1. Create two logical servers in two regions, and a small serverless database on the first.
2. On the first server, open **Failover groups**, then **Add group**, choose the second server and add the database.
3. Note the two listener names, then select **Failover** and watch the roles swap while the names stay the same.
4. Clean up: delete the failover group, then the resource group.

## Exam tips

- Zone failure: **zone-redundant** database configuration.
- Region failure with fixed connection names: **failover group**.
- SQL Managed Instance geo-DR: **failover group** (no active geo-replication).
- PostgreSQL or MySQL: **zone-redundant HA** plus cross-region **read replicas**.

## Key terms

- **Zone-redundant database:** replicas or storage spread across availability zones.
- **Active geo-replication:** readable secondaries of a single SQL database.
- **Failover group:** databases that fail over together behind stable listeners.
- **Listener endpoint:** a DNS name that always points to the right replica.
- **Always On availability group:** SQL Server's replication and failover feature.
