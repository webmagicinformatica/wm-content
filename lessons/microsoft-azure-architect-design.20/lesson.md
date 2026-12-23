# Scaling databases: read scale-out, Hyperscale replicas, elastic pools and sharding

A database that was fine at launch starts to struggle: reports slow the checkout page, a big customer outgrows its tenant database, or traffic doubles every quarter. There are three directions to scale, and the architect picks the one that matches the bottleneck.

## Scale up

**Scaling up** means changing the service objective: more vCores (or DTUs), a different tier or hardware. In Azure SQL Database it's an online operation, but it ends with a **short failover** that drops open connections. Applications need **retry logic** for transient errors, which they should have anyway. Serverless scales compute automatically within its limits.

Scale up when the whole workload needs more CPU, memory or I/O, and one database can still hold it.

## Read scale-out

Many workloads read far more than they write. In **Business Critical**, **Premium** and **Hyperscale**, a database has replicas that can serve reads:

- Add **ApplicationIntent=ReadOnly** to the connection string of reporting or read-heavy parts of the app, and those connections go to a **readable replica**.
- In Business Critical and Premium, one read-only replica is **included at no extra cost**.
- Replicas are kept up to date asynchronously, so reads may be very slightly behind.

Use it when **reporting queries slow down the transactional workload**.

## Hyperscale replicas

Hyperscale offers more:

- **HA replicas:** hot standbys in the same region, which can also serve reads.
- **Named replicas:** up to 30 independent read replicas, each with **its own compute size** and its own connection, for separate read workloads such as analytics or a partner API.
- **Geo-replicas** for reads and disaster recovery in another region.

## Scale out

When one database can't hold the data or the write volume, split it.

- **Sharding:** spread data across many databases by a key, usually the **tenant** or customer. The **elastic database client library** routes each request to the right shard with a **shard map**, and the **split-merge** tool moves data between shards.
- **Elastic pools** keep many databases (one per tenant, or many shards) cost-effective by sharing resources.
- **Partition by tenant:** a large customer gets its own database; small ones share.

## Take load off the database

- **Caching:** put hot reads, such as product catalogues and session data, in **Azure Managed Redis**, the current managed Redis service. Azure Cache for Redis is retiring, so new designs use Azure Managed Redis.
- **Elastic jobs** run maintenance across many databases.

## Open-source engines

- **Azure Database for PostgreSQL** and **MySQL flexible server** support **read replicas**, in the same or another region.
- **Elastic clusters in Azure Database for PostgreSQL flexible server** (based on Citus) shard PostgreSQL tables across nodes for very large, scale-out relational workloads. Azure Cosmos DB for PostgreSQL, the older option, is no longer offered for new projects.

## Exam patterns

- "**Reporting queries slow down the app**": **read scale-out** with ApplicationIntent=ReadOnly.
- "Several independent read workloads, each sized differently": **Hyperscale named replicas**.
- "**Tenants grow beyond one database**": **sharding** with the elastic database tools.
- "Many tenant databases, uneven use": **elastic pool**.

## Worked example

A ticketing SaaS has one Business Critical database. During big on-sales, reports run by event organisers slow down ticket purchases. First fix: point the reporting connection string at the **readable replica** with ApplicationIntent=ReadOnly, at no extra cost. Next, seat maps that every buyer reads go into **Azure Managed Redis**. A year later, the largest organisers outgrow the shared database, so the team **shards by organiser**: each large organiser gets a database, small ones share, all in an **elastic pool**, and the elastic database client library routes each request.

## Try it

1. Create a small Azure SQL database in the **Premium** or **Business Critical** tier (or read the docs if cost is a concern).
2. Add a server firewall rule for your IP address, connect with `sqlcmd -G` (Microsoft Entra authentication) adding `-K ReadOnly`, then run `SELECT DATABASEPROPERTYEX(DB_NAME(), 'Updateability');`. It returns **READ_ONLY** on the replica.
3. Connect again without `-K ReadOnly` and see **READ_WRITE**.
4. Clean up: delete the resource group straight away.

## Exam tips

- Read-heavy reporting: **read scale-out**, with **ApplicationIntent=ReadOnly**.
- Separate read workloads with their own compute: **Hyperscale named replicas**.
- Data or writes beyond one database: **sharding** with a shard map.
- Scaling up ends with a short failover: use **retry logic**.

## Key terms

- **Read scale-out:** sending read-only connections to a replica.
- **ApplicationIntent=ReadOnly:** the connection setting that routes to a readable replica.
- **Named replica:** an independent Hyperscale read replica with its own compute.
- **Sharding:** spreading data across databases by a key.
- **Shard map:** the record of which keys live in which database.
