# Choosing a data store and a caching strategy: DynamoDB, RDS and Aurora, S3 and ElastiCache

A product page makes the same database query thousands of times a minute, and the database is running hot. Someone suggests "just add a cache". Someone else asks whether the data should be in that database at all. Both are good questions, and on AWS both start from the same place: **how the application reads and writes the data**.

## Start from the access pattern

| You need | Start with |
|---|---|
| Key-value or simple key lookups at any scale, single-digit millisecond latency | **Amazon DynamoDB** |
| Relational data, joins, ad hoc SQL queries, transactions across tables | **Amazon RDS** or **Amazon Aurora** |
| Files, images, backups, data lake objects of any size | **Amazon S3** |
| A shared file system mounted by many servers or containers | **Amazon EFS** |
| Full-text search and log analytics | **Amazon OpenSearch Service** |
| Sub-millisecond reads of hot data, sessions, leaderboards | **Amazon ElastiCache** |

Real applications use several: orders in DynamoDB, invoices as PDFs in S3, a search index in OpenSearch.

## Amazon RDS and Aurora for developers

- **Endpoints**: Aurora gives you a **cluster (writer) endpoint** for writes and a **reader endpoint** that spreads reads across replicas. Send reads that can tolerate slight delay to the reader endpoint.
- **Read replicas** scale reads; replication is asynchronous, so a replica can lag behind the writer.
- **Aurora Serverless v2** scales capacity up and down with load, which suits variable or unpredictable traffic.
- **RDS Proxy** pools and shares database connections. It matters for AWS Lambda, where many short-lived functions would otherwise open too many connections.
- **IAM database authentication** lets code connect with a short-lived token generated from its IAM role instead of a stored password.

## Amazon ElastiCache

ElastiCache is a managed in-memory store, **serverless** or **node-based**, with three engines:

- **Valkey** and **Redis OSS**: rich data structures (hashes, sorted sets, streams), replication, Multi-AZ failover and persistence options. Sorted sets make leaderboards easy.
- **Memcached**: a simple, multithreaded key-value cache with no replication or persistence. Good when losing the cache only costs a refill.

## Caching strategies

**Lazy loading (cache-aside)**: the application reads the cache first. On a **miss**, it reads the database and writes the result into the cache.

- Only data that is actually requested gets cached, and a failed cache node is not fatal.
- Every miss costs three trips, and cached data can be **stale** until it expires.

**Write-through**: every database write also updates the cache.

- Cached data is always fresh.
- You cache data that may never be read, and each write does two writes. A new node is empty until writes arrive, so write-through is usually combined with lazy loading.

**TTL (time to live)**: give every cache entry an expiry. It bounds staleness for lazy loading and clears out unread data for write-through. Add a little random **jitter** to TTLs so entries don't all expire at once.

**Eviction**: when memory is full, the cache evicts entries (commonly least recently used). Frequent evictions mean the cache is too small.

**Thundering herd**: when a popular key expires, or a cache starts empty, many requests miss at once and hit the database together. Jittered TTLs, warming the cache before traffic and letting one request refill a key while others wait all help.

## Which cache in front of which store

| Store or layer | Typical cache |
|---|---|
| Amazon DynamoDB | **DAX** (API-compatible, microsecond reads) |
| Amazon RDS or Aurora | **Amazon ElastiCache** with lazy loading |
| Amazon S3 objects and static content | **Amazon CloudFront** |
| REST APIs in Amazon API Gateway | **API Gateway caching** per stage |

## Session state

Keep session data **out of the web server**, so any server or function can handle the next request and scaling in loses nothing. Common choices are ElastiCache (fastest) or a DynamoDB table with **TTL** to remove old sessions.

## Worked example

```python
import json

def get_product(product_id):
    key = f"product:{product_id}"
    cached = cache.get(key)                       # 1. try the cache
    if cached:
        return json.loads(cached)
    row = db.fetch_product(product_id)            # 2. miss: read the database
    cache.set(key, json.dumps(row), ex=300)       # 3. store with a 5-minute TTL
    return row
```

`cache` is a Valkey or Redis OSS client connected to ElastiCache, and `db` reads Amazon RDS. The first request misses and fills the cache; requests in the next five minutes are served from memory. After a price change, the update code deletes the key (or writes the new value, write-through style) so customers don't see the old price for five minutes.

## Try it

RDS and ElastiCache cost money while they run, so practise the session-store pattern with DynamoDB, which is pay-per-request:

1. In CloudShell, create a table: `aws dynamodb create-table --table-name dev-sessions --attribute-definitions AttributeName=sessionId,AttributeType=S --key-schema AttributeName=sessionId,KeyType=HASH --billing-mode PAY_PER_REQUEST`.
2. Turn on TTL: `aws dynamodb update-time-to-live --table-name dev-sessions --time-to-live-specification Enabled=true,AttributeName=expiresAt`.
3. Write a session that expires in an hour: `aws dynamodb put-item --table-name dev-sessions --item "{\"sessionId\":{\"S\":\"s-1\"},\"user\":{\"S\":\"asha\"},\"expiresAt\":{\"N\":\"$(( $(date +%s) + 3600 ))\"}}"`, then read it with `get-item`.
4. Clean up: `aws dynamodb delete-table --table-name dev-sessions`.

## Exam tips

- Key-value at scale: DynamoDB; joins and SQL: RDS or Aurora; objects: S3; shared files: EFS.
- Too many database connections from Lambda: **RDS Proxy**. Read-heavy relational load: read replicas and the **reader endpoint**.
- **Lazy loading** may serve stale data and misses; **write-through** is fresh but caches everything; **TTL** bounds staleness.
- DynamoDB reads: **DAX**; relational query results: **ElastiCache**; static content: **CloudFront**.
- Shared session state: ElastiCache or DynamoDB with TTL, not the server's memory.

## Key terms

- **Access pattern**: the specific reads and writes an application performs.
- **Cache-aside (lazy loading)**: fill the cache only on a miss.
- **Write-through**: update the cache whenever the database is written.
- **RDS Proxy**: a managed connection pool for RDS and Aurora.
- **Thundering herd**: many simultaneous misses hitting the database.
