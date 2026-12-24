# Relational and NoSQL databases, and the managed database services of AWS, Azure and Google Cloud

An online shop stores customers, orders and payments, and every order must match exactly one customer and one payment. The same shop also keeps a shopping cart for every visitor, which changes every few seconds and must load instantly. These are two different kinds of data, and they often belong in two different kinds of database.

## Relational databases

A **relational database** stores data in **tables** of **rows** and **columns**, like a set of linked spreadsheets. You query it with **SQL** (Structured Query Language).

- **Joins** combine tables, such as orders with their customers.
- **Transactions** make a group of changes all-or-nothing: the order and the payment are saved together, or neither is.
- A **schema** defines the tables and columns in advance.

Popular engines: **MySQL**, **PostgreSQL**, **Microsoft SQL Server** and **Oracle Database**. Relational databases suit data with clear structure and relationships, such as orders, accounts and inventory.

## NoSQL databases

**NoSQL** databases store data in other shapes, usually with a flexible schema and the ability to spread across many machines for very large scale:

| Type | How data looks | Good for |
|---|---|---|
| Key-value | A key and its value | Sessions, shopping carts |
| Document | JSON-like documents | User profiles, product catalogues |
| Wide-column | Rows with many, varying columns | Huge volumes of time-series or sensor data |
| Graph | Nodes and the links between them | Social networks, recommendations |

**In-memory caches** keep frequently read data in memory so it can be returned very quickly, reducing load on the main database.

Neither type is better in general: they solve different problems, and many applications use both.

## Managed relational services

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Standard engines | Amazon RDS (MySQL, PostgreSQL, MariaDB, SQL Server, Oracle) | Azure SQL Database, Azure SQL Managed Instance, Azure Database for PostgreSQL and for MySQL | Cloud SQL (MySQL, PostgreSQL, SQL Server) |
| Cloud-built, high performance | Amazon Aurora (MySQL and PostgreSQL compatible) | Azure SQL Database Hyperscale tier | AlloyDB for PostgreSQL |

Azure SQL Managed Instance is close to a full SQL Server, which helps when moving existing applications. On Google Cloud, Spanner is a relational database that can span regions with strong consistency.

## Managed NoSQL and caches

- **Amazon DynamoDB**: key-value and document.
- **Azure Cosmos DB**: document and other models, with global distribution.
- **Firestore**: a document database on Google Cloud, popular for web and mobile apps.
- **Bigtable**: a wide-column database on Google Cloud for very large workloads.
- A cache sits in front of a database: the first request reads from the database, and later requests for the same data come from memory.
- Caches: **Amazon ElastiCache**, **Azure Managed Redis**, **Memorystore** on Google Cloud.

## What "managed" gives you

A managed database service runs the engine for you:

- **automated backups**, often with point-in-time restore;
- **patching** of the operating system and database engine;
- **high availability** across zones, with automatic failover to a standby;
- **read replicas** to spread read traffic;
- **scaling** of size and storage.

You still **design the schema and queries**, **manage access** (users, networks, encryption), and **pay for the size you choose**, or for use on serverless options.

## Self-managed or managed

| Self-managed on a VM | Managed service |
|---|---|
| Full control of the engine and settings | Fewer settings, provider handles operations |
| You patch, back up and handle failover | Backups, patching and failover built in |
| Use any version or licence you need | Supported versions only |
| More work, sometimes lower cost | Less work, often worth the price |

Choose self-managed when you need something a managed service doesn't support; otherwise, managed is usually the better start.

## A worked example

The online shop uses:

1. A **managed relational database** (Amazon RDS for PostgreSQL, Azure Database for PostgreSQL or Cloud SQL for PostgreSQL) for customers, orders and payments, with a standby in a second zone.
2. A **key-value or document database** (DynamoDB, Azure Cosmos DB or Firestore) for shopping carts.
3. A **cache** (ElastiCache, Azure Managed Redis or Memorystore) for the product pages everyone reads.

## Try it

1. Open the database section of a cloud console.
2. Start the create wizard for a managed PostgreSQL database, without finishing it.
3. Find the options for backups, high availability and read replicas.
4. Cancel before creating anything, so there is nothing to clean up.

## Common mistakes

- Forcing everything into one database type.
- Assuming "managed" means the provider controls who can connect. Access is still yours.
- Leaving a database reachable from the internet.
- Never testing a restore from the automated backups.

## Key terms

- **Relational database**: tables of rows and columns, queried with SQL.
- **Transaction**: a group of changes that succeed or fail together.
- **NoSQL**: databases with flexible data models such as key-value and document.
- **Cache**: fast in-memory storage for frequently read data.
- **Read replica**: a read-only copy that spreads read traffic.
- **Failover**: switching to a standby when the main database fails.
