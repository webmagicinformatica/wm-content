# Managed Service for Apache Kafka and Memorystore: deploying managed streaming and caching

A retailer runs order services that already publish events with Kafka client libraries, and a product page that reads the same catalogue rows from Cloud SQL thousands of times a minute. Moving to Google Cloud, they want to keep their Kafka code and take load off the database. Two managed services fit: **Google Cloud Managed Service for Apache Kafka** and **Memorystore**.

## Pub/Sub or Managed Kafka

| | Pub/Sub | Managed Service for Apache Kafka |
|---|---|---|
| Model | Serverless topics and subscriptions, global | Kafka clusters in a region, with topics and partitions |
| Capacity | Nothing to size | You size the cluster (vCPU and memory) |
| Clients | Pub/Sub client libraries and push to endpoints | Any Kafka client, Kafka Connect and Kafka tools |
| Choose when | New event-driven apps, least to manage | Apps and tools that already speak Kafka, or you need Kafka features such as partition-ordered logs and consumer groups |

Both are fully managed; the question is which API your applications need.

## How Managed Kafka works

- A **cluster** is sized by **vCPU and memory**; Google runs the brokers, patches them and spreads them across zones.
- **Topics** are split into **partitions**. Order is kept within a partition, and more partitions allow more parallel consumers.
- **Consumer groups** share the partitions of a topic between the members of one application.
- The cluster is reached privately from **subnets you choose** in your VPC, so clients connect to bootstrap addresses inside your network.
- Clients authenticate with **IAM**, so you grant roles to service accounts instead of managing Kafka users.
- **Kafka Connect clusters** run managed connectors, for example to move data between Kafka and BigQuery, Cloud Storage or Pub/Sub.

```bash
gcloud managed-kafka clusters create orders-kafka \
  --location=us-central1 --cpu=3 --memory=3GiB \
  --subnets=projects/my-proj/regions/us-central1/subnetworks/default

gcloud managed-kafka topics create orders \
  --cluster=orders-kafka --location=us-central1 \
  --partitions=6 --replication-factor=3
```

Creating a cluster takes a while, so add `--async` to return at once. Check the documentation for the current minimum sizes and memory ratio.

## Memorystore

Memorystore is managed in-memory data storage for caching and fast lookups. The options:

- **Memorystore for Valkey**: Valkey is the open-source fork of Redis; this is the default choice for new caches, with cluster mode for scaling out.
- **Memorystore for Redis Cluster**: a sharded Redis cluster that scales by adding shards.
- **Memorystore for Redis**: a single primary, in the Basic tier (no replica) or the Standard tier (a replica in another zone with automatic failover).
- **Memorystore for Memcached**: simple key-value caching with no persistence.

Connectivity is private. Memorystore for Valkey and Memorystore for Redis Cluster use **Private Service Connect**; Memorystore for Redis and Memcached use **private services access** or direct VPC peering.

```bash
gcloud redis instances create catalog-cache \
  --region=us-central1 --tier=standard --size=1
```

## High availability and persistence

- **Replicas across zones** give automatic failover when a primary or zone fails.
- **Persistence**, where offered, writes data to disk: **RDB** snapshots at intervals, or **AOF** (append-only file) logging of every write. It shortens recovery after a restart; it is not a backup strategy on its own.

## Using a cache well

- **Cache-aside**: the app checks the cache first; on a miss it reads the database, then writes the result to the cache with an expiry time.
- **Session storage**: web sessions kept in the cache so any server can handle any request.
- A cache is **never the only copy** of important data. If it is emptied, the app must still work by going back to the database.

## Worked example

Order services write to the `orders` topic in Managed Kafka with their existing Kafka clients, now authenticating with a service account. A consumer group reads the topic to update stock. The product page uses cache-aside with Memorystore for Valkey in front of Cloud SQL, so most reads never reach the database.

## Try it

1. In the console, open **Memorystore** and look at the creation form for a Valkey instance; note the network and replica settings.
2. Read the help for `gcloud managed-kafka clusters create --help` and identify the sizing and subnet flags.
3. If you create anything, use the smallest size allowed and a test VPC.
4. Clean up: delete any instance or cluster you created; both bill while they exist.

## Exam tips

- "Existing Kafka applications, minimal code changes" points to Managed Service for Apache Kafka; "serverless global messaging for a new app" points to Pub/Sub.
- "Reduce read load on a database" or "store sessions" points to Memorystore.
- High availability in Memorystore means replicas in another zone with automatic failover.
- A cache is not durable storage; keep the source of truth in a database.

## Key terms

- **Partition**: an ordered part of a Kafka topic; more partitions allow more parallel consumers.
- **Consumer group**: Kafka consumers that share a topic's partitions.
- **Valkey**: an open-source, Redis-compatible in-memory store.
- **Cache-aside**: read from the cache, fall back to the database on a miss, then fill the cache.
- **RDB and AOF**: snapshot and append-only persistence for Redis-compatible stores.
