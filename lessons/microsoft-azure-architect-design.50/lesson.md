# Migrating databases: Azure Database Migration Service, managed instance link and native tools

An order database of two terabytes on SQL Server 2019 must move to Azure. The business accepts ten minutes of downtime, not ten hours. A reporting database of five gigabytes can be offline over a weekend. A PostgreSQL database behind a web app must move too. Each needs a different migration method, and the method depends mostly on one question: how much downtime is acceptable?

## Offline and online migrations

- **Offline:** stop writes to the source, copy the data, switch the application to the target. Downtime lasts as long as the copy. Simple and reliable for small databases or generous windows.
- **Online:** copy the data while the source keeps running, then keep the target in sync with ongoing changes until a short **cut-over**. Downtime is only the cut-over itself.

Pick the target first (from the Azure SQL assessment), then the method that meets the downtime limit.

## Azure Database Migration Service

**Azure Database Migration Service (DMS)** is the managed service for database migrations to Azure. For SQL Server sources it migrates to **Azure SQL Database**, **Azure SQL Managed Instance** and **SQL Server on Azure Virtual Machines**, and you drive it from the **Azure portal**, **PowerShell** or the **Azure CLI**. Online migration is available for some targets; check the current documentation for which source and target pairs support online mode. DMS uses a self-hosted integration runtime to reach on-premises sources and backup files.

## The managed instance link

The **managed instance link** uses distributed availability group technology to replicate databases from SQL Server to **Azure SQL Managed Instance** in near real time.

- The SQL Server stays primary and fully usable while the link replicates.
- Cut-over is fast: fail over to the managed instance when ready.
- The link can also be used for read scale-out or disaster recovery in Azure before or without a migration.
- Supported SQL Server versions are listed in the documentation.

## Native options

- **Backup and restore:** restore SQL Server backups to **SQL Server on an Azure VM**, or to **SQL Managed Instance** from Azure Blob Storage (native restore from URL).
- **Log Replay Service (LRS)** for Managed Instance: keeps restoring log backups so the final cut-over only needs the last log.
- **BACPAC** export and import for small databases moving to Azure SQL Database.
- Availability groups or log shipping to SQL Server on Azure VMs.

## Open-source databases

- **PostgreSQL:** the migration service in **Azure Database for PostgreSQL flexible server** migrates from on-premises, VMs and other clouds, offline or online.
- **MySQL:** DMS and native dump and restore to **Azure Database for MySQL flexible server**, with data-in replication to keep a target in sync until cut-over.

## Azure Cosmos DB

For NoSQL data, the **Azure Cosmos DB desktop data migration tool**, Spark connectors for large volumes, and the native tools of each API (for example MongoDB's own tools for the API for MongoDB). Check the current documentation for the recommended path for each source.

## Retired tools

**Data Migration Assistant** (retired July 2025) and **Azure Data Studio** with its Azure SQL migration extension (retired February 2026) appear in older guides. Use Azure Migrate or SQL Server enabled by Azure Arc to assess, and DMS or the managed instance link to migrate.

## Worked example

| Database | Target | Method | Why |
|---|---|---|---|
| Orders, 2 TB, SQL Server 2019, 10-minute limit | SQL Managed Instance | **Managed instance link**, fail over at cut-over | Near real-time sync, fast cut-over |
| Reporting, 5 GB, weekend window | Azure SQL Database | **Offline** with DMS or a BACPAC | Small, downtime acceptable |
| Web app on PostgreSQL | Azure Database for PostgreSQL flexible server | **Online** with the PostgreSQL migration service | Keeps the app running until cut-over |

## Try it

1. In Cloud Shell, see the Database Migration Service commands: `az datamigration --help`.
2. Read the managed instance link overview on Microsoft Learn and note the SQL Server versions it supports.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Minimal downtime from SQL Server to Managed Instance" points to the managed instance link or an online DMS migration.
- "Small database, downtime acceptable" points to an offline migration (DMS or BACPAC).
- "Restore native backups" points to SQL Server on a VM or Managed Instance (with LRS for minimal downtime).
- Data Migration Assistant and Azure Data Studio are retired; don't choose them for new migrations.

## Key terms

- **Offline migration:** a copy made while the source is stopped for writes.
- **Online migration:** a copy kept in sync until a short cut-over.
- **Managed instance link:** near real-time replication from SQL Server to SQL Managed Instance.
- **Log Replay Service:** continuous restore of log backups into Managed Instance.
- **BACPAC:** a file with a database's schema and data for import into Azure SQL.
