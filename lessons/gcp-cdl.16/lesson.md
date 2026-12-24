# Moving databases to the cloud: migrate, then modernise

A manufacturer runs three databases in its own data centre: a MySQL database behind its customer portal, a large
Oracle database behind its ordering system, and a SQL Server database for a reporting tool. Each needs a different
route to the cloud. Some can move as they are; some can move to a managed service with the same engine; some are worth
modernising. This lesson explains the main options, from the quickest to the most transformative, and the steps that
make a database migration safe.

## Option 1: Lift and shift to virtual machines

Run **the same database software on Compute Engine** virtual machines, configured as it was on premises.

- **Pros:** fastest; few changes; works for almost any database and version.
- **Cons:** you still install, patch, back up, replicate and scale the database yourself. You gain the cloud's
  flexibility, but not much less work.

## Option 2: Move to a managed service with the same engine

Move MySQL, PostgreSQL or SQL Server to **Cloud SQL**, the managed version of the same engine. Applications keep
working with few changes, and Google takes over backups, patching, replication and failover.

**Database Migration Service** helps move the data with **minimal downtime**: it copies the existing data, keeps the
new database in sync with ongoing changes, and lets you switch over when ready.

## Option 3: Modernise

Move to a database with more capability, or away from expensive commercial licences:

- **AlloyDB** for PostgreSQL workloads that need higher performance, analytics on live data or AI features.
- **Spanner** for applications that need global scale and very high availability.
- **From commercial engines** such as Oracle or SQL Server to **PostgreSQL-compatible** databases (Cloud SQL for
  PostgreSQL or AlloyDB). This means converting the database schema and code; Database Migration Service offers
  conversion support, including Gemini-assisted code conversion, but people still review and test the results.

Modernising takes more effort, but it can lower licence costs and unlock new features.

## Specialised options

Some databases need special treatment:

- **Bare Metal Solution**: dedicated hardware in Google Cloud regions for workloads, such as some Oracle databases,
  that need specific hardware or licensing.
- **Oracle Database@Google Cloud**: Oracle's database services running in Google Cloud data centres, for organisations
  that want to stay on Oracle while moving to Google Cloud.

## Steps for a safe migration

1. **Assess**: list databases, sizes, versions, dependencies and how much downtime each can tolerate.
2. **Choose the target**: lift and shift, managed, or modernise, for each database.
3. **Test**: try the migration and the application on the new database before the real move.
4. **Migrate the data**: copy it and keep it in sync while the old system is still running.
5. **Cut over**: switch the application to the new database at a planned time.
6. **Optimise**: tune performance and cost, and retire the old system.

## Why managed databases matter

Whatever the route, many organisations end up on managed databases, because they hand over undifferentiated work:
**backups, patching, replication, failover and scaling**. That frees database experts to work on design, performance
and data quality instead of routine maintenance.

## A worked example

| Manufacturer's database | Route | Target |
|---|---|---|
| MySQL behind the customer portal | Managed, same engine | Cloud SQL for MySQL, via Database Migration Service |
| Oracle behind ordering, expensive licences | Modernise | AlloyDB, after converting schema and code |
| SQL Server reporting tool, retiring next year | Lift and shift for now | Compute Engine VM |

## Try it

1. List the databases behind three applications you know (guess if needed).
2. For each, choose lift and shift, managed with the same engine, or modernise.
3. Write the main reason for each choice: speed, less work, or new capability and lower licences.

## Exam tips

- **Same engine, less management** = Cloud SQL, often moved with **Database Migration Service**.
- **Lift and shift to VMs** is fastest but keeps the management work.
- **Modernising** (for example to AlloyDB or Spanner, or away from commercial licences) takes more effort and brings
  more benefit.
- Managed databases take over **backups, patching, replication and scaling**.

## Key terms

- **Lift and shift**: moving software as it is, with minimal changes.
- **Database Migration Service**: a Google Cloud service for moving databases with minimal downtime.
- **Cut-over**: the moment an application switches to the new system.
- **Schema conversion**: rewriting a database's structure and code for a different engine.
- **Managed database**: a database whose operations are run by the provider.
