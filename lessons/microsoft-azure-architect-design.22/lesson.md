# Azure Cosmos DB design: APIs, partition keys and throughput

Some data doesn't fit tables and joins: shopping carts, device telemetry, user profiles, product catalogues with different fields per product. When that data must be fast everywhere and grow without limit, the usual Azure answer is **Azure Cosmos DB**. Three design decisions shape every Cosmos DB solution: the API, the partition key and the throughput model.

## What Cosmos DB offers

Azure Cosmos DB is a fully managed, globally distributed NoSQL database. It promises **single-digit millisecond** reads and writes at the 99th percentile, and it has **SLAs** for **latency, throughput, consistency and availability**, not just uptime. You add regions with a click, and it scales storage and throughput elastically.

## Choosing the API

| API | Choose it when |
|---|---|
| **NoSQL** | New apps; JSON documents queried with SQL-like syntax; the native API that gets new features first |
| **MongoDB** | An app already uses MongoDB drivers. Choose **Azure Cosmos DB for MongoDB (RU)** for serverless-style scaling, or **Azure DocumentDB** (formerly Azure Cosmos DB for MongoDB vCore) for full MongoDB compatibility and familiar cluster sizing |
| **Apache Cassandra** | An app uses Cassandra Query Language and wide-column data |
| **Apache Gremlin** | Graph data: relationships such as social networks or recommendations |
| **Table** | An app uses Azure Table Storage and needs global distribution, guaranteed latency and secondary indexes |

The rule: **pick the API that matches the app's existing driver and query model**. For new apps, choose **NoSQL**. Azure Cosmos DB for PostgreSQL was a different, relational service for distributed PostgreSQL, and it's no longer offered for new projects.

## Partition keys

Cosmos DB spreads data across **physical partitions** by a **partition key** you choose when you create a container. Items with the same key value form a **logical partition**, which can hold up to **20 GB**. A good partition key:

- has **high cardinality** (many distinct values), such as `userId` or `deviceId`;
- spreads **reads and writes evenly**, avoiding **hot partitions**;
- is used in most queries, so queries hit one partition instead of fanning out.

A poor key, such as `country` or `status`, puts too much in a few partitions. For multi-tenant data, **hierarchical partition keys** (for example `tenantId`, then `userId`) let a big tenant span partitions while queries by tenant stay efficient. The partition key can't be changed in place; you'd copy the data to a new container.

## Throughput

Work in Cosmos DB is measured in **request units (RUs)**: reading a 1 KB item by its ID and key costs about 1 RU.

- **Provisioned throughput:** set RU/s on a **container** (dedicated) or on a **database** (shared by its containers).
  - **Manual:** a fixed RU/s.
  - **Autoscale:** scales between 10% and 100% of a maximum you set, billed by the highest RU/s used each hour. Good for variable traffic.
- **Serverless:** pay per RU consumed, no provisioning. Good for **spiky, low-traffic** or dev/test workloads; limited to a single region.

## Cost levers

- **Autoscale** for variable load, **reserved capacity** for steady load.
- **Time to live (TTL)** to delete old items automatically.
- An **indexing policy** that excludes paths you never query, which cuts write RU cost.
- The **integrated cache** (through a dedicated gateway) for repeated reads.

## Azure Table Storage or Cosmos DB for Table?

**Azure Table Storage** is cheap key-value storage inside a storage account. **Cosmos DB for Table** uses the same API but adds global distribution, guaranteed low latency, automatic secondary indexes and higher throughput, at a higher price. Choose by whether you need those guarantees.

## Worked example

A fitness app stores workout sessions from millions of users worldwide, with traffic peaking in the morning and evening. The design: **API for NoSQL**, since it's a new app storing JSON; partition key **`/userId`**, because every query is "this user's sessions" and there are millions of users; **autoscale** throughput with a maximum sized for peak; **TTL** of two years on raw sample data; an indexing policy that excludes the large raw sensor array. A separate dev environment uses **serverless**.

## Try it

1. In the portal, create an **Azure Cosmos DB for NoSQL** account with the **Serverless** capacity mode (or use the free tier).
2. In **Data Explorer**, create a database and a container with partition key `/userId`.
3. Add a few items with different `userId` values and run `SELECT * FROM c WHERE c.userId = "u1"`. Note the RU charge shown.
4. Clean up: delete the resource group.

## Exam tips

- Match the **API** to the app's existing driver; new apps use **NoSQL**.
- Partition key: **high cardinality**, even spread, used in queries.
- Variable traffic: **autoscale**. Spiky and low traffic: **serverless**.
- Cheap key-value only: **Table Storage**; global and guaranteed latency: **Cosmos DB for Table**.

## Key terms

- **Request unit (RU):** the measure of work in Cosmos DB.
- **Partition key:** the property that decides where an item is stored.
- **Logical partition:** all items with one partition key value, up to 20 GB.
- **Autoscale:** throughput that scales between 10% and 100% of a maximum.
- **Serverless:** pay-per-request capacity with no provisioning.
