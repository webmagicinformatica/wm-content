# Choosing a relational database: Azure SQL Database, SQL Managed Instance, SQL Server on VMs and open-source flexible servers

A company moving to Azure has relational databases of every age and shape. Some need nothing more than a managed engine. Some use SQL Server features that only an instance offers. Some sit under vendor software that needs the operating system. The first design decision is which platform each one lands on.

## A spectrum from control to convenience

Picture a line. At one end you control everything and manage everything; at the other, Microsoft manages almost everything and you control less.

| Platform | You manage | Compatibility | Choose it when |
|---|---|---|---|
| **SQL Server on Azure Virtual Machines** (IaaS) | OS, SQL Server, patching (with help from the SQL IaaS Agent extension), backups, HA | 100%: any version and feature | You need OS access, an unsupported feature or version, or third-party software installed on the server |
| **Azure SQL Managed Instance** (PaaS) | Databases and settings | Near 100% with SQL Server | Lift and shift with little or no change: SQL Agent, cross-database queries, CLR, Service Broker, Database Mail |
| **Azure SQL Database** (PaaS) | Databases only | The database engine, with some instance features missing | New cloud apps and modernised apps; the least administration |

## Azure SQL Database

A fully managed **single database** or a database in an **elastic pool**. It has the most PaaS features: automatic patching, backups with point-in-time restore, built-in high availability, automatic tuning, serverless compute and Hyperscale. What it lacks is the instance: there is no SQL Server Agent (use **elastic jobs** instead), and cross-database queries work only through **elastic query**, not the way they do on premises.

## Azure SQL Managed Instance

An instance of the SQL Server engine deployed **inside your virtual network**, in a dedicated subnet. It supports the instance-scoped features many older applications rely on: **SQL Server Agent jobs**, **cross-database queries**, **CLR**, **Service Broker**, **Database Mail** and linked servers. You can migrate with native backup and restore or the **Managed Instance link**. Microsoft still patches, backs up and runs high availability.

## SQL Server on Azure VMs

The full product on a VM you control. Pick it when the application needs **OS access**, file system access, a version or feature PaaS doesn't support (such as SQL Server Reporting Services on the same server, or an old compatibility level), or vendor software that must be installed next to SQL Server. Register it with the **SQL IaaS Agent extension** for automated patching, backups and licence management.

## Open-source engines

- **Azure Database for PostgreSQL flexible server**
- **Azure Database for MySQL flexible server**

Both are managed services with zone-redundant high availability, read replicas, stop/start and burstable compute. The older **single server** options are retired, so new designs use flexible server.

## Licensing and cost

- **Azure Hybrid Benefit:** bring existing SQL Server licences with **Software Assurance** (or subscriptions) to pay only the base compute rate on vCore-based SQL Database, Managed Instance and SQL VMs.
- **Reserved capacity:** commit for one or three years for a lower price.
- Dev/test pricing and free offers for non-production.

## Exam patterns

- "**Least administrative effort**", new app: **Azure SQL Database**.
- "Uses **SQL Agent** and **cross-database queries**, **no code changes**": **SQL Managed Instance**.
- "Needs **OS access**" or "vendor software installed on the database server": **SQL Server on a VM**.
- "Existing **PostgreSQL** or **MySQL**": the **flexible server** for that engine.

## Worked example

A logistics firm has three databases. A new customer portal needs a database with as little administration as possible: **Azure SQL Database**. A 15-year-old dispatch system uses SQL Agent jobs and queries across three databases on one instance, and the vendor won't change the code: **SQL Managed Instance**, migrated with the Managed Instance link for a short cutover. A warehouse package installs a Windows service on the database server itself: **SQL Server on an Azure VM**. The firm already owns SQL Server licences with Software Assurance, so **Azure Hybrid Benefit** applies to all three.

## Try it

1. In the portal, search for **Azure SQL** and select **Create**. Look at the three options: SQL databases, SQL managed instances and SQL virtual machines.
2. Under SQL databases, open **Single database** and look at **Compute + storage** without creating anything.
3. Compare with **Azure Database for PostgreSQL flexible server** create options.
4. Close the pages without creating resources. Nothing to clean up.

## Exam tips

- Instance features (Agent, cross-database queries, CLR, Service Broker) with no change: **Managed Instance**.
- Least admin effort: **Azure SQL Database**.
- OS access or unsupported features: **SQL Server on Azure VMs**.
- Existing licences with Software Assurance: **Azure Hybrid Benefit**.

## Key terms

- **Azure SQL Database:** fully managed database-as-a-service.
- **SQL Managed Instance:** a managed SQL Server instance in your virtual network.
- **SQL IaaS Agent extension:** management features for SQL Server on Azure VMs.
- **Flexible server:** the managed deployment option for PostgreSQL and MySQL.
- **Azure Hybrid Benefit:** using existing licences to lower Azure prices.
