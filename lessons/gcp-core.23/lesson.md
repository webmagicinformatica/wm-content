# Choosing a database and storage service: Cloud SQL, AlloyDB, Spanner, Firestore, Bigtable, Memorystore and Filestore

You are building an online shop. Orders need transactions, the mobile app wants live updates, product pages should load from a cache, and the finance team wants monthly reports. One database could try to do all of that, but Google Cloud offers a service designed for each job. Picking a database is like picking a vehicle: a car for most trips, a train for huge loads at speed, and a fleet that never stops for worldwide travel.

## Relational databases: SQL and transactions

Choose a relational database when your data has a fixed structure, tables relate to each other, and you need **transactions** (several changes that succeed or fail together).

- **Cloud SQL**: managed **MySQL**, **PostgreSQL** and **SQL Server**. Google handles patching, backups, replication and failover. An instance lives in one region. It comes in **Enterprise** and **Enterprise Plus** editions; Enterprise Plus adds higher performance and availability features. It is the default choice for most business apps.
- **AlloyDB for PostgreSQL**: a PostgreSQL-compatible database built for high performance. It has a **columnar engine** that speeds up analytical queries on live data, and built-in AI features such as vector search. Choose it when Cloud SQL for PostgreSQL is not fast enough, or when you mix transactions with analytics.
- **Spanner**: a **globally distributed**, **strongly consistent** relational database that scales **horizontally** by adding capacity rather than a bigger machine. Multi-region configurations offer up to **99.999%** availability. Choose it for global systems that can't tolerate downtime or inconsistency, such as a bank ledger or a global inventory.

## NoSQL databases

NoSQL databases drop the fixed table structure in exchange for flexibility or scale.

- **Firestore**: a **serverless document database**. Data is stored as documents in collections. It offers **real-time sync** to web and mobile clients and **offline** support, so apps keep working without a connection. Choose it for user profiles, chat and app state.
- **Bigtable**: a **wide-column** database for very high throughput and low latency at large scale, such as **time series**, **IoT** sensor data and ad tech. It supports the **HBase API**. It is not a relational database and has no SQL joins across tables in the usual sense.
- **Memorystore**: managed **Redis**, **Valkey** and **Memcached**, which are in-memory key-value stores. Use it as a **cache** in front of a database or for **session** data.

## Analytics and files

- **BigQuery** is a **serverless data warehouse** for analytics: large scans and aggregations over huge datasets. It is **not** meant for transactional workloads like taking orders.
- **Filestore** and **Google Cloud NetApp Volumes** provide shared **POSIX file systems** (NFS) for apps that need a mounted directory rather than a database or object storage.

## A decision path

Ask these questions in order:

1. **Is it analytics** over large amounts of data? Use BigQuery.
2. **Is it structured, with transactions?** Use Cloud SQL. If you need more performance or analytics on live data, AlloyDB. If you need **global scale** with strong consistency, Spanner.
3. **Is it documents for a web or mobile app**, with live updates? Use Firestore.
4. **Is it huge key-value throughput**, such as millions of sensor readings? Use Bigtable.
5. **Is it a cache or session store?** Use Memorystore.
6. **Does an app need a shared file system?** Use Filestore or NetApp Volumes.

| Service | Model | Scale | Typical example |
|---|---|---|---|
| Cloud SQL | Relational | One region | Online shop orders |
| AlloyDB | Relational (PostgreSQL) | One region, high performance | Orders plus live analytics |
| Spanner | Relational | Global | Global bank ledger |
| Firestore | Document | Serverless | Mobile app |
| Bigtable | Wide-column | Very high throughput | IoT sensors |
| Memorystore | In-memory | Cache | Session cache |
| BigQuery | Analytics | Serverless | Monthly reporting |

For prices, check the current pricing page of each product; the models differ (instances, nodes or capacity, storage, operations).

## Managing and moving databases

- **Database Center** gives one view of your database fleet across projects: health, security and configuration issues, and recommendations.
- **Database Migration Service** moves databases into Cloud SQL, AlloyDB and other targets, often with continuous replication so the cutover is short.

## Worked example

The online shop uses Cloud SQL for PostgreSQL for orders and customers, Memorystore in front of it to cache product pages, and Firestore for the mobile app's basket, which syncs across devices. Nightly, order data is exported to BigQuery for reports. Years later, when the shop expands to many countries and needs one consistent inventory worldwide, the team moves inventory to Spanner.

## Try it

1. Open the console and search for **Database Center**. Look at which databases, if any, your projects already have.
2. Open the **Cloud SQL**, **Spanner**, **Firestore** and **Bigtable** pages and read the "Create" options without creating anything. Note which settings each one asks for: region, machine size, nodes or capacity.
3. For each of these workloads, write down a service and one reason: a blog with comments, a multiplayer game's live scores, a factory's sensor readings, a global payments ledger.
4. Nothing to clean up, as nothing was created.

## Exam tips

- Global, strongly consistent, horizontally scaling relational database: Spanner.
- Managed MySQL, PostgreSQL or SQL Server in one region: Cloud SQL.
- Time series or IoT with very high throughput and low latency: Bigtable.
- Mobile or web app with real-time sync and offline support: Firestore.
- Analytics over large datasets: BigQuery, not a transactional database.

## Key terms

- **Transaction**: a group of changes that succeed or fail together.
- **Strong consistency**: every read sees the latest committed write.
- **Horizontal scaling**: adding capacity across machines instead of a bigger machine.
- **Document database**: stores data as documents in collections.
- **Wide-column database**: rows with many columns, built for very large scale.
- **Cache**: fast, in-memory copy of frequently read data.
