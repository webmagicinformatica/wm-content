# Building blocks: load balancers, caches, queues, databases and CDNs

An online shop runs on one server. A sale starts, traffic jumps, pages crawl, and checkout times out. The fix is a handful of building blocks, each solving one problem and each adding a cost. In an interview, say both for every block you draw.

## Load balancers

A **load balancer** spreads incoming traffic across several servers. It runs **health checks**, regular requests to each server, and stops sending traffic to a server that fails them. That is what lets you lose a server without users noticing.

- **Layer 4** load balancers route by IP address and port (TCP or UDP). They are fast and simple, but can't see inside the request.
- **Layer 7** load balancers understand HTTP. They can route by path or hostname (`/api` to one service, `/images` to another), end TLS, and work with a web application firewall.

**Solves:** spreading load, removing failed servers. **Costs:** one more component to configure and pay for.

## Stateless app servers and autoscaling

If a server keeps user sessions in its own memory, a user who lands on a different server is logged out. So keep app servers **stateless**: store sessions and files somewhere shared, such as a cache, a database or object storage.

Stateless servers can be added and removed freely. That allows **horizontal scaling** (more servers) instead of vertical scaling (a bigger server), and **autoscaling**: a group that adds servers when a metric such as CPU or requests per target is high and removes them when it's quiet.

**Solves:** traffic spikes and failed servers. **Costs:** state must live elsewhere, and new servers take time to start.

## Caches and CDNs

A **cache** keeps copies of frequently read data in fast memory, so you don't hit the database every time. An in-memory cache such as Redis or Valkey sits next to your app.

A **content delivery network (CDN)** caches static content (images, CSS, JavaScript, videos) at locations close to users around the world.

Every cached item can go stale. Two controls:

- **Time to live (TTL)**: how long an item may be served before it is fetched again.
- **Invalidation**: removing an item on purpose when the source changes, for example after a product price update.

**Solves:** latency and database load. **Costs:** stale data risk, and one more system to run.

## Queues and streams

A **queue** sits between services. The producer drops a message and moves on; a consumer processes it when it can. This **decouples** services (one can be down briefly without breaking the other) and **absorbs spikes** (the queue grows, workers catch up).

When a message fails, the consumer **retries**. After a set number of failures, the message moves to a **dead-letter queue** for a person to inspect, so one bad message doesn't block the rest.

A **stream** keeps an ordered log that several consumers can read and replay.

**Solves:** spikes, slow tasks, coupling. **Costs:** work happens later, not instantly, so you need to handle duplicates and ordering.

## Databases

- **Relational** databases (PostgreSQL, MySQL, SQL Server) use tables, joins and transactions. Choose them when data is related and consistency matters.
- **NoSQL** databases (key-value, document, wide-column) trade joins for simple access patterns and easy horizontal scale.
- **Read replicas** are copies that serve read queries, taking load off the primary. Writes still go to the primary.
- **Sharding** splits data across several databases by a key, so each holds only part of it. It scales writes, but makes queries and operations much harder, so use it last.
- **Backups**: automated backups with point-in-time restore, kept long enough for your needs, and tested.

## Object storage

User uploads, images, backups and logs belong in **object storage**: cheap, very durable, and reachable by URL. Put a CDN in front of it for public files.

## The managed services for each block

| Block | AWS | Azure | Google Cloud |
|---|---|---|---|
| Load balancer | Elastic Load Balancing (Application, Network Load Balancer) | Azure Load Balancer (layer 4), Application Gateway (layer 7), Front Door (global) | Cloud Load Balancing (Application, Network Load Balancer) |
| Autoscaling | EC2 Auto Scaling groups | Virtual Machine Scale Sets | Managed instance groups |
| In-memory cache | Amazon ElastiCache | Azure Managed Redis | Memorystore |
| CDN | Amazon CloudFront | Azure Front Door | Cloud CDN |
| Queue | Amazon SQS | Azure Service Bus, Queue Storage | Pub/Sub |
| Stream | Amazon Kinesis Data Streams, Amazon MSK | Azure Event Hubs | Pub/Sub, Managed Service for Apache Kafka |
| Relational database | Amazon RDS, Amazon Aurora | Azure SQL Database, Azure Database for PostgreSQL | Cloud SQL, AlloyDB |
| NoSQL database | Amazon DynamoDB | Azure Cosmos DB | Firestore, Bigtable |
| Object storage | Amazon S3 | Azure Blob Storage | Cloud Storage |

Name the generic block first, then the service for the cloud the job uses.

## Worked example

The shop again. Users reach a **CDN** for images. Page requests go to a **layer 7 load balancer**, then to **stateless app servers** in an autoscaling group. Product pages read from a **cache** first, then the **relational database**, with a **read replica** for heavy reads. Order emails go through a **queue** to a worker, so a slow mail service never blocks checkout. Product images live in **object storage**.

## Try it

1. Take a site you use daily, such as a food delivery app.
2. List which blocks it probably needs, and for each write one line: "solves" and "costs".
3. Match each block to the service names on the cloud your target job uses. Nothing to clean up.

## Common mistakes

- **Adding blocks without a reason.** A queue in a design with no slow or spiky work is just cost.
- **Forgetting cache staleness.** Always say how long data can be stale and how you invalidate it.
- **Sharding too early.** Try caching and read replicas first.
- **Stateful app servers.** Sessions on local disk break autoscaling.

## Key terms

- **Health check**: a regular probe that decides whether a server gets traffic.
- **Layer 4 / layer 7**: routing by IP address and port, or by HTTP content.
- **TTL**: how long a cached item may be served.
- **Dead-letter queue**: where messages go after repeated failures.
- **Read replica**: a database copy that serves reads.
- **Sharding**: splitting data across databases by a key.
