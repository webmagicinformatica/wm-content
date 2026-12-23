# Choosing a database on AWS: self-managed or managed, relational, NoSQL, graph and in-memory

An online shop stores orders, a product catalogue, shopping carts, "customers who bought this also bought" links, and a leaderboard for a holiday game. Forcing all of that into one database works badly. AWS offers **purpose-built databases**, and the first two questions are always the same: **who manages it**, and **what shape is the data**?

## Self-managed on Amazon EC2, or a managed service

| | Database on Amazon EC2 | Managed AWS database |
|---|---|---|
| You manage | Operating system, database engine install, patches, backups, replication, scaling, high availability | Your data, schema, users, access and settings |
| AWS manages | The hardware and the virtual machine | Provisioning, patching, backups, failover, much of the scaling |
| Choose it when | You need an engine or version AWS doesn't offer as a service, or full control of the OS and settings | Almost always; you want to spend time on the application |

Running a database on Amazon EC2 is **infrastructure as a service**: full control, full responsibility. A managed database moves the routine work to AWS.

## Relational databases

Relational databases store data in **tables** with rows and columns, use **SQL**, support **joins** and **transactions**, and enforce a schema. They suit orders, payments, inventory and most business systems.

- **Amazon RDS** runs familiar engines as a managed service: **MySQL**, **PostgreSQL**, **MariaDB**, **Oracle**, **Microsoft SQL Server** and **IBM Db2**.
- **Amazon Aurora** is AWS's cloud-built relational database, compatible with **MySQL** and **PostgreSQL**, with storage that is replicated across three Availability Zones automatically and grows as needed.

## NoSQL databases

NoSQL databases drop the fixed table schema to scale out and serve specific access patterns fast.

- **Amazon DynamoDB**: a serverless **key-value and document** database with single-digit millisecond performance at any scale. Good for shopping carts, user profiles, sessions, gaming and IoT data.
- **Amazon DocumentDB (with MongoDB compatibility)**: stores **JSON-like documents**; good for catalogues and content management, and for teams already using MongoDB.
- **Amazon Neptune**: a **graph** database for highly connected data, such as social networks, fraud rings, knowledge graphs and recommendations.

## In-memory

- **Amazon ElastiCache** keeps data in memory for **microsecond** reads. It supports **Valkey**, **Redis OSS** and **Memcached**, and is used as a cache in front of another database, for sessions and for leaderboards.

## Analytics

- **Amazon Redshift** is a **data warehouse** for analytics across large amounts of data, not for day-to-day transactions.

## Moving databases

**AWS Database Migration Service (AWS DMS)** moves data between databases with ongoing replication, and the **AWS Schema Conversion Tool (AWS SCT)** converts schemas between different engines. The source database stays online during the move, with a short cut-over at the end. For a change of engine, such as Oracle to Aurora PostgreSQL, use AWS SCT first, then AWS DMS.

## Worked example: the online shop

| Data | Shape | Database |
|---|---|---|
| Orders and payments | Tables, joins, transactions | Amazon Aurora or Amazon RDS |
| Shopping carts | Key lookups at huge scale | Amazon DynamoDB |
| Product catalogue | Flexible JSON documents | Amazon DocumentDB |
| "Also bought" links | Connected data | Amazon Neptune |
| Holiday leaderboard | Fast in-memory sorted data | Amazon ElastiCache |

## Try it

1. Open **Amazon RDS** in the console and choose Create database: read the list of engines, including Aurora.
2. Open **Amazon DynamoDB** and choose Create table: note that you only choose a key, not a server.
3. Cancel both. Nothing to clean up.

## Exam tips

- "Full control of the database engine or OS" or "an engine AWS doesn't manage" points to a **database on Amazon EC2**; otherwise prefer **managed** services.
- Relational: **Amazon RDS**, **Amazon Aurora**. Key-value at any scale: **Amazon DynamoDB**. MongoDB-compatible: **Amazon DocumentDB**. Graph: **Amazon Neptune**. In-memory: **Amazon ElastiCache**.
- A data warehouse for analytics is **Amazon Redshift**, not RDS.
- Database migration tools: **AWS DMS** and **AWS SCT**.

## Key terms

- **Relational database**: tables with a fixed schema, queried with SQL.
- **NoSQL**: databases that don't use the relational table model, such as key-value, document and graph.
- **Purpose-built database**: a database designed for one data shape or access pattern.
