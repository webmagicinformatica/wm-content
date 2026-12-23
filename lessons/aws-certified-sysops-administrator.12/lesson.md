# Caching for scale: CloudFront, ElastiCache and DynamoDB Accelerator (DAX)

The cheapest request is one your origin never sees. Caching keeps the answers to repeated questions close to whoever asks: at the edge near the user, in memory in front of a database, or in front of a DynamoDB table. Done well, it cuts latency and lets a small backend handle a big audience. Done badly, it serves stale data.

## Where caches sit

| Layer | Service | Caches |
|---|---|---|
| Edge, near users | **Amazon CloudFront** | static files, API responses, video |
| In front of databases | **Amazon ElastiCache** | query results, sessions, leaderboards, computed values |
| In front of DynamoDB | **DynamoDB Accelerator (DAX)** | DynamoDB item and query reads |

## Amazon CloudFront

CloudFront caches content at hundreds of edge locations.

- **Cache policies** decide the **cache key** (which headers, cookies and query strings matter) and the **TTLs**. A smaller cache key means more hits.
- **Origin request policies** decide what is forwarded to the origin without affecting the key.
- **Origin Shield** adds a central caching layer to cut load on the origin further.
- **Invalidations** remove objects before their TTL ends; versioned file names (`app.v42.js`) avoid the need.
- Watch the **cache hit rate** (turn on additional metrics), `4xxErrorRate`, `5xxErrorRate` and origin latency.

## Amazon ElastiCache

ElastiCache runs in-memory data stores inside your VPC.

- **Engines**: **Valkey** (open source, Redis-compatible, lower price), **Redis OSS**, and **Memcached**.
- **Serverless caches** scale automatically with no nodes to size. **Node-based clusters** give you control of node types and shards.
- Valkey and Redis OSS offer **replication groups** with read replicas, **Multi-AZ with automatic failover**, **cluster mode** for sharding across node groups, backups, and rich data types (sorted sets, streams).
- Memcached is simple and multithreaded, with no replication or persistence: lose a node, lose its data.

### Caching strategies

- **Lazy loading (cache-aside)**: read the cache; on a **miss**, read the database and write the result into the cache. Only requested data is cached, but the first read is slow and data can be stale.
- **Write-through**: write to the cache every time you write to the database. Data is fresh, but you cache things that may never be read.
- **TTL**: an expiry on every key, so stale data ages out; most designs combine lazy loading with a TTL.
- **Session store**: keeping web sessions in ElastiCache (or DynamoDB) makes web servers **stateless**, so Auto Scaling can add and remove them freely.

### ElastiCache metrics

| Metric | Watch for |
|---|---|
| `CPUUtilization` / `EngineCPUUtilization` | engine thread busy (Valkey and Redis OSS are mostly single-threaded per shard) |
| `Evictions` | memory full, keys pushed out: scale up or out |
| `CacheHits`, `CacheMisses` | hit rate |
| `CurrConnections` | connection leaks or storms |
| `DatabaseMemoryUsagePercentage` | memory pressure |
| `ReplicationLag` | replicas falling behind |

Rising **evictions** with a falling hit rate means the cache is too small. For serverless caches, watch the ElastiCache Processing Units and storage instead.

## DynamoDB Accelerator (DAX)

DAX is an in-memory cache built for DynamoDB that serves reads in **microseconds**.

- It is **API-compatible** with DynamoDB: applications switch to the DAX client and point it at the cluster endpoint, with little code change.
- It caches items (`GetItem`, `BatchGetItem`) and queries and scans, for **eventually consistent reads**. Strongly consistent reads pass through to the table.
- Writes go through DAX to the table.
- It runs as a cluster of nodes in your VPC, with a primary and read replicas across zones.

## Choosing a cache

- Global users downloading the same files or API responses: **CloudFront**.
- Repeated relational database queries, sessions, leaderboards, rate limits: **ElastiCache**.
- DynamoDB read-heavy with microsecond needs and minimal code change: **DAX**.
- Repeated identical reads of RDS or Aurora: ElastiCache, or read replicas if the reads vary too much to cache.

## Try it

1. In **ElastiCache**, choose **Create cache**, pick **Valkey** and **Serverless**, and read the settings without creating it, or create one and delete it straight after.
2. In **CloudFront**, open a distribution's **Behaviors** and see its cache policy.
3. In **DynamoDB > DAX > Clusters**, read the create form.

## Exam tips

- Make web servers stateless: sessions in ElastiCache or DynamoDB.
- Stale data with lazy loading: add a TTL or write-through.
- Rising evictions: cache too small.
- DynamoDB microsecond reads with little code change: DAX.
- Global static content: CloudFront; improve hit rate with a smaller cache key.

## Key terms

- **Cache hit**: a request answered from the cache.
- **Cache key**: the values that make two requests count as the same.
- **Eviction**: a key removed because memory is full.
- **TTL**: how long a cached value is kept.
