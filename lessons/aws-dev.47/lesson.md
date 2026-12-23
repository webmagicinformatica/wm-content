# Caching for performance: Amazon CloudFront, API Gateway caching, ElastiCache and DAX

A product catalogue API answers 2,000 requests a second, and almost all of them ask for the same 50 products. Each request goes through API Gateway, a Lambda function and a database query, and costs grow with traffic. A **cache** stores an answer close to the person asking for it, so most requests never reach the database. The skill is choosing **which layer** to cache at, and **how fresh** the answer must be.

## Layers of caching

From closest to the user to closest to the data:

1. **Browser**: `Cache-Control` headers let the browser reuse a response.
2. **Amazon CloudFront**: edge locations around the world cache responses and static files.
3. **API Gateway caching**: a cache on a REST API stage.
4. **Application cache**: **Amazon ElastiCache** (Valkey, Redis OSS or Memcached) inside your VPC.
5. **DAX**: an in-memory cache built for DynamoDB.

The earlier a request is answered, the faster and cheaper it is.

## Amazon CloudFront

- **Cache behaviours** match paths (`/images/*`, `/api/*`) to origins and caching settings.
- A **cache policy** sets the **TTLs** (minimum, default, maximum) and the **cache key**: which headers, cookies and query strings make a response different. Keep the key small; every extra value lowers the hit ratio.
- An **origin request policy** forwards extra values to the origin without adding them to the cache key.
- To refresh content, create an **invalidation** (`/index.html`, `/*`), or better, use **versioned file names** (`app.3f9c2ab.js`) so new files never collide with cached ones.

## API Gateway caching

On a **REST API stage** you can turn on a cache with a chosen size:

- the **TTL** defaults to **300 seconds** and can be set from 0 up to 3,600 seconds;
- settings can be overridden **per method**;
- **cache keys** can include path, query string and header parameters;
- clients can send `Cache-Control: max-age=0` to bypass it; require **authorization** for that so anyone can't force cache misses;
- the cache is billed per hour by size, and can be flushed from the console or API.

HTTP APIs don't have a built-in cache; put CloudFront in front if you need one.

## ElastiCache patterns

- **Lazy loading (cache-aside)**: read the cache; on a miss, read the database and write the cache. Only requested data is cached, but the first read is slow and data can go stale.
- **Write-through**: write to the cache whenever you write to the database. Data stays fresh, but you cache data nobody may read.
- Combine them, and always set a **TTL** so stale data expires.
- **Evictions** happen when memory fills; watch them.
- ElastiCache is also a good **session store** for stateless web servers.

## DAX

**DynamoDB Accelerator (DAX)** sits in front of a DynamoDB table and answers **eventually consistent** reads from memory in microseconds, with the same API calls (a DAX client). Strongly consistent reads pass through to DynamoDB. Use it for read-heavy, repeated reads, not for write-heavy tables.

## What not to cache

Personalised responses (one user's cart) in a shared cache, unless the user is part of the cache key; data that changes every second, unless a very short TTL is acceptable; and anything where a stale answer causes harm, such as a payment status.

## Measuring

- **CloudFront**: cache hit ratio in the console reports.
- **API Gateway**: `CacheHitCount` and `CacheMissCount` metrics.
- **ElastiCache**: hits, misses, CPU and **evictions**.

## Worked example

The catalogue team adds a CloudFront distribution in front of the API with a 60-second default TTL and a cache key of just the product ID and language. The hit ratio settles at 95%. For the remaining requests, the Lambda function uses lazy loading with ElastiCache and a 5-minute TTL. Database reads fall by more than 99%, and the p99 latency drops from 400 ms to 40 ms.

## Try it

1. On an existing REST API stage, turn on API Gateway caching with the smallest size and a 60-second TTL.
2. Call the same GET method several times and watch `CacheHitCount` and `CacheMissCount` in CloudWatch.
3. Clean up: turn caching off on the stage, because the cache is billed per hour.

## Exam tips

- Static and cacheable content close to users worldwide: **CloudFront**.
- Cache responses of a REST API with no code change: **API Gateway stage caching** (default TTL 300 seconds).
- Microsecond reads for DynamoDB with the same API: **DAX** (eventually consistent reads only).
- Lazy loading can serve stale data; **write-through** keeps it fresh; both need a **TTL**.

## Key terms

- **TTL**: how long a cached item stays valid.
- **Cache key**: the values that identify a cached response.
- **Hit ratio**: the share of requests answered from cache.
- **Invalidation**: removing items from a CloudFront cache before they expire.
