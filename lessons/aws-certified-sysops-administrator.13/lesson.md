# Scaling databases: read replicas, Aurora Serverless v2 and DynamoDB capacity

Databases are usually the hardest part of an application to scale, because they hold state. AWS managed databases give you several levers: more copies for reads, bigger or automatically sized compute, storage that grows by itself, and for DynamoDB, capacity modes that follow demand. The skill is matching the lever to the symptom.

## Amazon RDS read replicas

- **Asynchronous** copies of a source DB instance that serve **read-only** traffic: up to 15 for MySQL, MariaDB and PostgreSQL (fewer for Oracle and SQL Server).
- In the same Region or **another Region** (for global reads and disaster recovery).
- The application must **send reads to the replica endpoints**; RDS doesn't split traffic for you.
- Watch `ReplicaLag`: heavy writes or an undersized replica make it fall behind, so reads can be stale.
- A replica can be **promoted** to a standalone, writable instance, which breaks replication. That is a manual step, unlike Multi-AZ failover.
- Automated backups must be on for the source.

## Scaling RDS compute and storage

- **Change the instance class** to scale up. On a Single-AZ instance this causes an outage; with **Multi-AZ** the standby is modified first, then a failover, so the interruption is short. Apply immediately or in the maintenance window.
- **Storage autoscaling** grows storage when free space runs low, up to a **maximum storage threshold** you set. Storage can't shrink.

## Amazon Aurora

Aurora separates compute from a **shared cluster volume** stored six ways across three Availability Zones, which grows automatically.

- **Aurora Replicas**: up to 15, reading the same storage, so replica lag is usually well under a second.
- **Endpoints**: the **cluster (writer) endpoint** for writes, the **reader endpoint** that spreads connections across replicas, and **custom endpoints** for groups of instances (for example, larger replicas for reports).
- **Aurora Auto Scaling** adds and removes replicas with a target tracking policy on average CPU or connections.
- **Aurora Serverless v2** sizes each instance's capacity in fine steps of **Aurora capacity units (ACUs)** between a minimum and maximum you set, in seconds, without dropping connections. A cluster can mix provisioned and Serverless v2 instances, and a minimum of 0 ACUs lets idle instances pause.
- **Aurora Global Database** replicates to other Regions with typically under a second of lag, for global reads and Regional disaster recovery.

## Amazon DynamoDB capacity

| Mode | How it works | Use when |
|---|---|---|
| **On-demand** | pay per request; scales instantly to traffic it has seen before and adapts to new peaks | unknown, spiky or new workloads; the usual default |
| **Provisioned** with **auto scaling** | set read and write capacity units; auto scaling adjusts them to a target utilisation | steady, predictable traffic, where it costs less |

You can switch a table between modes, with limits on how often.

### Throttling

A throttled request returns `ProvisionedThroughputExceededException` (or `ThrottlingException`), and CloudWatch shows `ReadThrottleEvents`, `WriteThrottleEvents` and `ThrottledRequests`. SDKs retry with backoff.

- **Table-wide throttling** with provisioned capacity: raise capacity, adjust auto scaling (it reacts in minutes, not seconds), or switch to on-demand.
- **Hot partition**: one partition key gets most of the traffic. Each partition has limits (about 3,000 read units and 1,000 write units per second). Adaptive capacity helps, but the real fix is a **higher-cardinality partition key** or **write sharding** (adding a suffix to spread a key).
- **Global secondary index** throttling: a GSI without enough write capacity throttles writes to the **base table**. Give GSIs enough capacity.
- **Read-heavy** hot items: **DAX** caches them.

### Global tables

**DynamoDB global tables** replicate a table to several Regions, with every replica accepting reads and writes. They give low-latency access worldwide and Regional resilience. Conflicts between Regions are resolved with last-writer-wins, unless you use the multi-Region strong consistency option.

## Matching the fix to the symptom

| Symptom | Fix |
|---|---|
| Reads slow, writes fine (RDS) | read replicas; or a cache |
| Reads slow (Aurora) | more Aurora Replicas behind the reader endpoint; Aurora Auto Scaling |
| Load swings widely (Aurora) | Aurora Serverless v2 |
| Writer CPU at its limit | larger instance class; tune queries |
| Storage nearly full | storage autoscaling (RDS); Aurora grows by itself |
| DynamoDB writes throttled, traffic spiky | on-demand mode |
| DynamoDB throttled on one key | better partition key or write sharding |
| Users worldwide | cross-Region replicas, Aurora Global Database, DynamoDB global tables |

## Try it

1. In **RDS > Databases**, choose an instance and look at **Actions > Create read replica** (don't create it unless you want to pay for it).
2. In **DynamoDB > Tables**, open a table's **Additional settings** to see its capacity mode and auto scaling.
3. In **CloudWatch**, find `ThrottledRequests` for a table.

## Exam tips

- Read replicas scale reads and need the application to use them; Multi-AZ doesn't scale reads (for DB instances).
- Aurora reader endpoint spreads read connections across replicas.
- Unpredictable DynamoDB traffic: on-demand. One hot key: fix the partition key.
- GSI throttling can throttle base table writes.

## Key terms

- **Replica lag**: how far a replica is behind its source.
- **ACU**: Aurora capacity unit, the measure of Serverless v2 capacity.
- **Hot partition**: a partition receiving more traffic than it can serve.
