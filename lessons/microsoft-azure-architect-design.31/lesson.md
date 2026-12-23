# Backup and recovery for databases: automated backups, point-in-time restore, long-term retention and geo-restore

Someone runs an UPDATE without a WHERE clause at 10:42 on a Tuesday. A regulator asks for the customer table as it stood five years ago. A region goes down. Each of these needs a different kind of database recovery, and Azure's managed databases provide most of them automatically. The architect's job is to choose the retention, redundancy and extra options that match the requirements.

## Azure SQL Database and SQL Managed Instance

**Automated backups** are always on:

- **Full** backups weekly, **differential** backups every 12 or 24 hours, and **transaction log** backups about every 10 minutes.
- **Point-in-time restore (PITR):** restore to any second within the **short-term retention** period, **1 to 35 days** (**7 by default**). A restore always creates a **new database**; you can then swap names.
- **Deleted databases** can be restored to their deletion time within the retention period.

## Long-term retention

**Long-term retention (LTR)** keeps chosen **weekly, monthly and yearly** full backups in separate storage for up to **10 years**. Typical policy: keep weekly backups for 12 weeks, monthly for 12 months and the first backup of each year for 7 years. LTR backups can be made immutable for regulatory needs.

## Backup storage redundancy and geo-restore

Choose where backups are stored:

- **LRS** or **ZRS**: backups stay in the region (needed for some data residency rules).
- **GRS** (the default for many tiers): backups are copied to the paired region.

**Geo-restore** restores a database from geo-replicated backups to **any region**. It's the cheapest regional recovery option, but it has the **highest RPO** (up to about an hour) and **RTO** (hours, depending on size).

## Backups versus geo-replication

**Active geo-replication** and **failover groups** keep a readable copy in another region with an RPO of seconds and fast failover. They are **disaster recovery**, not backup: a mistaken DELETE replicates to the secondary within seconds. Use PITR for that.

## Open-source databases

**Azure Database for PostgreSQL flexible server** and **Azure Database for MySQL flexible server**:

- Automated backups with **point-in-time restore**, retention **7 to 35 days** for PostgreSQL and **1 to 35 days** for MySQL (**7 by default**).
- **Geo-redundant backup** (chosen at server creation) for geo-restore to the paired region.
- **Azure Backup** for PostgreSQL flexible server adds **long-term retention** up to 10 years in a Backup vault.

## Azure Cosmos DB

- **Continuous backup** with point-in-time restore: **7-day** or **30-day** tiers, restore to any second into a new account.
- **Periodic backup** (the older mode): full backups at a set interval (every 4 hours by default) with a set number of copies kept; restores go through a support request.

## SQL Server on Azure VMs

Use **Azure Backup for SQL Server in Azure VMs**, in a Recovery Services vault: full, differential and **log backups every 15 minutes**, point-in-time restore, and long retention, without managing backup scripts.

## Choosing

| Requirement | Option |
|---|---|
| Undo a mistake from this morning | **PITR** |
| Keep yearly backups for 7 years | **LTR** (Azure SQL) or Azure Backup (PostgreSQL) |
| Recover in another region cheaply | **Geo-restore** from GRS backups |
| Recover in another region in seconds | **Failover group** or geo-replication |
| Cosmos DB restore to any second | **Continuous backup** |

## Worked example

An insurer runs Azure SQL Database for policies, PostgreSQL flexible server for claims and Cosmos DB for quotes. Requirements: undo mistakes from the last two weeks, keep yearly backups for 7 years, data must stay in Germany, and recover from a regional outage within an hour. The design: PITR retention set to **14 days**; **LTR** keeping yearly backups for 7 years; **ZRS** backup storage to keep backups in Germany West Central; a **failover group** to Germany North for the one-hour RTO; PostgreSQL with 14-day PITR and **Azure Backup** for yearly copies; Cosmos DB with **continuous backup (30 days)**.

## Try it

1. Create an Azure SQL Database with the **AdventureWorksLT** sample (serverless, General Purpose).
2. Open **Backups** on the logical server and look at **Retention policies**: PITR days and LTR settings.
3. On the database, select **Restore**, choose a point in time a few minutes ago, and look at the new database name. Cancel or let it create.
4. Clean up: `az group delete -n <your resource group> --yes`.

## Exam tips

- Undo a mistake: **point-in-time restore**, 1-35 days, into a new database.
- Years of retention: **long-term retention**, up to 10 years.
- Cheapest regional recovery, slow: **geo-restore**. Fast: **failover groups**.
- Replication is not backup: deletions replicate.

## Key terms

- **Point-in-time restore:** restoring a database to a moment within its retention period.
- **Long-term retention:** keeping weekly, monthly and yearly full backups for up to 10 years.
- **Geo-restore:** restoring from geo-replicated backups to another region.
- **Failover group:** managed geo-replication with a shared listener.
- **Continuous backup:** Cosmos DB's point-in-time restore mode.
