# Choosing a Google Cloud database: Cloud SQL, AlloyDB, Spanner, Bigtable and Firestore

Four teams in a growing company each need a database. The HR team's internal app needs something ordinary and
reliable. The payments team needs every transaction correct across three continents. The IoT team collects billions of
sensor readings a day. The mobile team wants a shopping list that syncs instantly between phones. One database can't
serve all four well. This lesson explains the key terms, then matches Google Cloud's main databases to business use
cases.

## Key terms

- **Relational database**: stores data in **tables** of rows and columns, with **relationships** between tables (an
  order belongs to a customer). It enforces structure and keeps transactions correct.
- **SQL (Structured Query Language)**: the standard language for querying and changing relational data.
- **Non-relational (NoSQL) database**: stores data in other models, such as key-value pairs, wide columns or
  documents. It is flexible about structure and built to scale out for very large or very fast workloads.
- **Object storage**: stores files (objects) of any type in buckets, such as Cloud Storage. It is not a database, but
  it often holds the unstructured data around one.

## Relational options

### Cloud SQL

A **fully managed** service for **MySQL, PostgreSQL and SQL Server**. Google handles backups, patching and replication,
and automatic failover when you turn on high availability. It fits ordinary business applications: websites, internal apps, content management, line-of-business
systems. It is the natural first step when moving an existing MySQL, PostgreSQL or SQL Server database to the cloud.

### AlloyDB

A **PostgreSQL-compatible** database built by Google for **demanding workloads**: high transaction volumes, fast
analytical queries on live data, and AI features such as vector search for generative AI apps. Teams keep PostgreSQL
skills and tools but get more performance and availability.

### Spanner

A relational database that **scales horizontally to virtually unlimited size** and stays **strongly consistent across regions**,
with very high availability. Every transaction is correct everywhere at once. It fits global systems where correctness
and uptime are critical: payments, trading, inventory, gaming leaderboards, global supply chains.

## Non-relational options

### Bigtable

A **wide-column NoSQL** database for **huge volumes** of data with **very fast reads and writes**, often billions of
rows. It fits time-series data, IoT sensor readings, financial market data, ad tech and personalisation.

### Firestore

A **serverless document database** for **web and mobile apps**. Data is stored as flexible documents, it scales
automatically, and it can **sync in real time** to devices and work offline. It fits apps that need fast development
and live updates, such as chat, shopping lists and user profiles.

## A note on BigQuery

**BigQuery** also uses SQL, but it is a **data warehouse for analytics**, not a database for an application's
day-to-day transactions. Use a database to run the app, and BigQuery to analyse the data.

## Choosing

| Need | Choose |
|---|---|
| A standard MySQL, PostgreSQL or SQL Server app, managed for you | Cloud SQL |
| PostgreSQL with high performance, analytics on live data or AI | AlloyDB |
| Global scale with strong consistency and very high availability | Spanner |
| Massive volumes of fast reads and writes, such as time series | Bigtable |
| A mobile or web app with real-time sync | Firestore |
| Analysing large datasets with SQL | BigQuery (not a transactional database) |

## A worked example

| Team | Database |
|---|---|
| HR internal app on PostgreSQL | Cloud SQL |
| Payments across three continents | Spanner |
| Billions of sensor readings a day | Bigtable |
| Shopping list syncing between phones | Firestore |
| Product catalogue with fast search and AI recommendations, on PostgreSQL | AlloyDB |

## Try it

1. Think of three apps you use: a bank, a messaging app and a shopping site.
2. For each, guess which kind of database it needs and why: relational or NoSQL, regional or global.
3. Match each to one of the five Google Cloud databases.

## Exam tips

- **Global + strongly consistent + relational** points to **Spanner**.
- **Time series, IoT, very high throughput** points to **Bigtable**.
- **Mobile or web app with real-time sync** points to **Firestore**.
- **Lift an existing MySQL/PostgreSQL/SQL Server app** points to **Cloud SQL**; **PostgreSQL with demanding
  performance or AI** points to **AlloyDB**.
- **BigQuery is for analytics**, not for running an app's transactions.

## Key terms

- **Relational database**: tables with relationships, queried with SQL.
- **NoSQL database**: a non-relational database such as key-value, wide-column or document.
- **Strong consistency**: every reader sees the latest committed data.
- **Horizontal scaling**: adding more machines rather than a bigger one.
- **Managed database**: the provider handles backups, patches, replication and failover.
