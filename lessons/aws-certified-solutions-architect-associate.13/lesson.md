# Purpose-built databases: choosing the right database for the job

One company runs orders, product reviews, a friends-of-friends feature, sensor readings and monthly reports on a single relational database, and all of them struggle. AWS offers databases built for each kind of data and access pattern. The architect's job is to match the requirement to the engine, and to plan the migration.

## The main families

| Family | AWS service | Best for |
|---|---|---|
| Relational | Amazon RDS, Amazon Aurora | Joins, SQL, transactions across tables: orders, accounts, ERP |
| Key-value and document | Amazon DynamoDB | Known access patterns at any scale: carts, profiles, game state |
| In-memory cache | Amazon ElastiCache | Microsecond reads in front of another database |
| In-memory durable database | Amazon MemoryDB | A primary database at memory speed, with Multi-AZ durability |
| Document (MongoDB-compatible) | Amazon DocumentDB | JSON documents, existing MongoDB applications |
| Graph | Amazon Neptune | Highly connected data: social networks, fraud rings, recommendations |
| Wide-column (Cassandra-compatible) | Amazon Keyspaces | Existing Apache Cassandra workloads, serverless |
| Time series | Amazon Timestream | IoT sensor data, metrics, events ordered by time |
| Data warehouse | Amazon Redshift | Analytics over large datasets (OLAP), not transactions |

Notes:

- **ElastiCache vs MemoryDB**: ElastiCache is a cache; the source of truth lives elsewhere. MemoryDB stores data durably in a Multi-AZ transaction log, so it can be the primary database. Both are compatible with Valkey and Redis OSS.
- **Neptune** supports graph query languages such as Gremlin, openCypher and SPARQL. Following relationships many levels deep is fast, where SQL needs a join at every level.
- **Amazon Timestream for InfluxDB** is the option for new workloads; Timestream for LiveAnalytics closed to new customers on 20 June 2025.
- **Amazon Redshift** is **columnar**: it reads only the columns a query uses and compresses them well, ideal for aggregations over billions of rows. **Redshift Serverless** removes cluster sizing. It is not built for many small, frequent updates.

## Read-intensive vs write-intensive

| Pattern | What helps |
|---|---|
| Read-intensive | RDS read replicas or Aurora Replicas; ElastiCache in front of the database; DAX for DynamoDB; CloudFront for content |
| Write-intensive | DynamoDB with well-spread partition keys (writes spread across partitions); SQS to buffer bursts; a larger writer instance for relational databases (one writer per cluster) |

A relational design that is limited by write volume is often a signal to consider DynamoDB.

## Migrations

| | Homogeneous | Heterogeneous |
|---|---|---|
| Example | MySQL on premises to RDS for MySQL or Aurora MySQL | Oracle to Aurora PostgreSQL; SQL Server to Aurora MySQL |
| Schema | Same engine, no conversion | Convert with **DMS Schema Conversion** (or the AWS Schema Conversion Tool) |
| Data | Native tools (dump and restore, native replication) or AWS DMS | AWS DMS |

**AWS Database Migration Service (DMS)** copies data with a **full load** followed by **change data capture (CDC)**, which keeps applying ongoing changes so the source stays live until cut-over, with minimal downtime. **DMS Schema Conversion** converts the schema and database code (views, stored procedures, functions) and reports what needs manual changes. DMS can also move data between different kinds of databases, such as a relational database to DynamoDB or S3.

## Worked example

- Orders stay in **Aurora PostgreSQL**, migrated from Oracle with DMS Schema Conversion and AWS DMS (full load plus CDC, cut-over in a short maintenance window).
- Shopping carts move to **DynamoDB** on-demand.
- Product reviews move to **DocumentDB**, keeping the team's MongoDB drivers.
- Recommendations use **Neptune** for friends-of-friends queries.
- Van sensor readings go to **Amazon Timestream for InfluxDB**.
- Monthly reports run on **Redshift**, loaded nightly.
- **ElastiCache** caches product pages in front of Aurora.

## Try it

1. Open the Amazon RDS, DynamoDB, DocumentDB, Neptune, Keyspaces, Timestream and Redshift consoles in turn.
2. For each, choose the create button and note the first choices it asks for (engine, capacity mode, cluster size), then cancel.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions mentioning a "social graph" or "relationships between entities" point to Neptune.
- "MongoDB-compatible" points to DocumentDB; "Cassandra" to Keyspaces.
- "IoT sensor data" or "time series" points to Timestream.
- "Data warehouse", "complex analytical queries" or "OLAP" points to Redshift, never to RDS.
- "Serverless with unpredictable traffic" points to DynamoDB on-demand or Aurora Serverless v2; "migrate Oracle to Aurora PostgreSQL" to DMS Schema Conversion plus AWS DMS.

## Key terms

- **Purpose-built database**: a database designed for one data model or access pattern.
- **OLAP**: online analytical processing; large queries over many rows.
- **Columnar storage**: storing data by column, so analytics read less.
- **Homogeneous migration**: moving between the same engines.
- **Change data capture (CDC)**: replicating ongoing changes after a full load.
