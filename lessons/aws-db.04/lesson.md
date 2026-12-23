# Amazon ElastiCache: caching with Valkey, Redis OSS and Memcached

An online store's product pages run the same queries thousands of times a minute. The database keeps answering questions it answered a second ago, and during a sale it falls behind. A **cache** keeps frequent answers in memory. **Amazon ElastiCache** is a managed in-memory cache with three engines: **Valkey**, **Redis OSS** and **Memcached**.

## Why cache

- **Fewer database reads**: every cache hit is a query the database does not run.
- **Lower latency**: memory responds in well under a millisecond.
- **Absorb read spikes**: the database sees only writes and misses.
- **Lower cost**: a less busy database can be smaller or need fewer replicas.

## Caching strategies

**Lazy loading (cache-aside)**

1. The application checks the cache.
2. **Hit**: return the cached value.
3. **Miss**: query the database, write the result to the cache with a TTL, and return it.

```python
import json
import redis

cache = redis.Redis(host="my-cache.example.com", port=6379, ssl=True)

def get_product(product_id, db):
    key = f"product:{product_id}"
    cached = cache.get(key)
    if cached:
        return json.loads(cached)
    product = db.fetch_product(product_id)
    cache.set(key, json.dumps(product), ex=300)
    return product
```

`db.fetch_product` stands for your own database query. The `redis` client library works with Valkey and Redis OSS.

**Write-through**: whenever the application writes to the database, it also writes the new value to the cache.

| | Lazy loading | Write-through |
|---|---|---|
| Cache contents | Only data that was requested | All written data, read or not |
| Freshness | Can be stale until the TTL expires | Always current |
| Cost | A miss takes three trips (cache, database, cache) | Every write does extra work |
| Node failure | Cache refills on demand | Missing data until written again (combine with lazy loading) |

Most systems combine them and set a **TTL** on every key, to limit staleness and stop the cache filling with data nobody reads.

## Engines

| | Valkey and Redis OSS | Memcached |
|---|---|---|
| Replication | Read replicas, automatic **Multi-AZ failover** | None |
| Persistence | Snapshots and backups | Memory only |
| Data types | Strings, hashes, lists, sets, **sorted sets**, streams, pub/sub | Simple strings |
| Scaling | Cluster mode shards data across nodes | Add nodes; client spreads keys |
| Threads | Mostly single-threaded command processing per shard | **Multi-threaded** |

**Valkey** is an open-source, Linux Foundation project that continues from Redis OSS and is compatible with it; it is the usual default for new caches. Choose **Memcached** only for a simple, disposable cache where replication and persistence are not needed.

## Deployment options

- **ElastiCache Serverless**: no nodes to choose; capacity scales automatically and data is stored across several AZs. Good for new or variable workloads.
- **Node-based clusters**: you choose node types, number of shards and replicas. Good for steady workloads, fine control and reserved nodes for lower cost.
- ElastiCache runs **inside your VPC**. Control access with security groups, and use encryption in transit and at rest plus authentication (for example, user groups with access strings).

## Common uses

- **Query result caching** in front of RDS or Aurora.
- **Session stores**: every web server reads the same sessions, so instances stay stateless.
- **Leaderboards**: sorted sets rank scores in real time.
- **Rate limiting** and counters, using atomic increments.

## ElastiCache, DAX or CloudFront

| Cache | What it caches | Choose it when |
|---|---|---|
| Amazon ElastiCache | Anything: query results from any database, computed values, sessions | The source is RDS, Aurora or your own logic |
| DynamoDB Accelerator (DAX) | DynamoDB reads only | You need microsecond DynamoDB reads with minimal code changes |
| Amazon CloudFront | Whole HTTP responses and files at edge locations | Users worldwide request the same content |

## Worked example

The store adds a Valkey cache (ElastiCache Serverless) in its VPC. Product pages use lazy loading with a 5-minute TTL; when an admin changes a price, the admin service also writes the new price to the cache (write-through), so customers see it at once. Web servers store sessions in the same cache, and a sorted set ranks best-selling products. The database's read load falls sharply, and the team removes one read replica.

## Try it

1. In the ElastiCache console, choose **Create cache**, then **Valkey cache** and **Serverless**. Read the default settings (VPC, subnets, security group).
2. Choose **Cancel** if you do not want to create it. If you do create it, delete it straight after (it is charged while it exists).

## Exam tips

- "Reduce read load on RDS for repeated queries" points to ElastiCache in front of the database.
- "Store sessions so any instance can serve any user" points to ElastiCache (or DynamoDB).
- "Replication, failover, persistence or sorted sets" rules out Memcached; choose Valkey or Redis OSS.
- "Microsecond reads for DynamoDB" points to DAX, not ElastiCache.
- "Stale data in the cache" points to write-through or a shorter TTL.

## Key terms

- **Cache hit / miss**: whether the requested data was found in the cache.
- **Lazy loading (cache-aside)**: filling the cache only after a miss.
- **Write-through**: updating the cache on every database write.
- **TTL**: time to live; when a cached key expires.
- **Sorted set**: a Valkey and Redis data type that keeps members ranked by score.
