# Azure Managed Redis: caching patterns, expiration and invalidation

A product page in an AI shopping assistant reads the same product details thousands of times an hour, and each read goes to the database. The database is busy, and pages are slow at peak time. A cache in front of it fixes the speed. The harder questions are how long each entry should live, and how to make sure a price change doesn't keep showing the old price.

## Azure Managed Redis

**Azure Managed Redis** is Azure's managed Redis service, and it replaces **Azure Cache for Redis**. The Basic, Standard and Premium tiers of Azure Cache for Redis retire on 30 September 2028, and the Enterprise and Enterprise Flash tiers on 31 March 2027. New caches on those tiers can no longer be created, so new work should start on Azure Managed Redis.

You choose a tier by the balance of memory and compute you need:

| Tier | Suited to |
|---|---|
| **Memory Optimized** | Memory-heavy data with lighter compute, such as large caches |
| **Balanced** | General workloads; the usual starting point |
| **Compute Optimized** | High throughput where compute is the limit |
| **Flash Optimized** | Large data sets kept partly on fast flash storage, at a lower cost per gigabyte |

Check the current documentation for sizes, prices and regions. You also choose a **clustering policy** when you create the cache. With the **OSS** policy, the client connects to the shards directly and must be cluster-aware (`redis.RedisCluster` in redis-py). With the **Enterprise** policy, a single endpoint routes requests for you, and a normal client works. A third, **Non-clustered** policy (for caches up to 25 GB) keeps data unsharded, for apps that can't handle either clustered mode. RediSearch doesn't work with the OSS policy, so decide before you create the cache.

## Connecting from Python

Azure Managed Redis listens on **port 10000** with TLS. With Microsoft Entra authentication, the **redis-entraid** package supplies a credential provider for redis-py that fetches and refreshes tokens for you:

```python
import redis
from redis_entraid.cred_provider import create_from_default_azure_credential

provider = create_from_default_azure_credential(("https://redis.azure.com/.default",))
r = redis.Redis(host="my-cache.westeurope.redis.azure.net", port=10000, ssl=True,
                credential_provider=provider, decode_responses=True)
r.ping()
```

Add the app's managed identity as a user of the cache in the portal, under the cache's authentication settings. Access keys are the alternative; if you use them, keep them in Azure Key Vault and prefer Entra wherever you can.

## Cache-aside

The most common pattern is **cache-aside**: the application manages the cache itself.

```python
import json, random

def get_product(product_id: str) -> dict:
    key = f"product:{product_id}"
    cached = r.get(key)
    if cached is not None:
        return json.loads(cached)                    # hit
    product = load_product_from_db(product_id)       # miss
    r.set(key, json.dumps(product), ex=300 + random.randint(0, 60))
    return product

def update_price(product_id: str, price: float) -> None:
    save_price_to_db(product_id, price)
    r.delete(f"product:{product_id}")                # invalidate
```

1. Read the cache. On a **hit**, return the value.
2. On a **miss**, read the database, store the value with an expiry, and return it.
3. On an **update**, write the database, then delete the key. The next read refills it.

Two other patterns, in brief: **write-through** writes the cache and the database together on every update, so reads are always warm; **write-behind** writes the cache first and the database later, which is faster but can lose writes if something fails in between.

## Expiration and eviction

- `SET key value EX 300` stores a value that expires after 300 seconds.
- `EXPIRE key 300` adds or changes an expiry on an existing key.
- `TTL key` returns the seconds left: `-1` means no expiry, and `-2` means the key does not exist.

Expiry is your main tool: it bounds how stale a value can get. When memory fills up, the **eviction policy** decides what Redis removes:

| Policy | Behaviour |
|---|---|
| `volatile-lru` | Removes least recently used keys **that have an expiry** |
| `allkeys-lru` | Removes least recently used keys of any kind |
| `noeviction` | Removes nothing; writes fail when memory is full |

For a pure cache, `allkeys-lru` is a common choice. If the same cache also holds data that must not disappear, give only cache entries an expiry and use `volatile-lru`.

## Invalidation

- **Delete or overwrite** the key when the source changes, as in `update_price`.
- **Versioned keys**, such as `catalog:v42:product:17`: bump the version and old entries simply expire.
- **Short TTLs** for data that changes often and where slight staleness is acceptable.
- **Across instances**: if apps also keep a small in-process cache, publish an invalidation message with Redis **pub/sub**, or react to a database change feed, so every instance drops its copy.
- **Avoid a stampede.** When a hot key expires, hundreds of requests can miss at once and all hit the database. Add random **jitter** to expiries so keys don't expire together, and let one request rebuild a hot key while holding a short lock (`SET lock:product:17 1 NX EX 10`).

## Data structures

Besides **strings**, Redis offers **hashes** (objects with fields), **lists**, **sets** and **sorted sets**, and JSON documents with the **RedisJSON** module. Common uses in AI applications include **session state** and chat history, **rate limiting** with counters and expiries, and **caching LLM responses** for identical prompts, keyed by a hash of the model, prompt and parameters.

## Try it

Azure Managed Redis has no free tier, so check the current pricing page before you start.

1. Create a small Azure Managed Redis cache with the Balanced tier.
2. Add your own user under the cache's Microsoft Entra authentication settings, sign in with `az login`, and run the connection code.
3. Run `get_product` twice and confirm the second call is a hit; check `r.ttl("product:17")`.
4. Call `update_price` and confirm the next read is a miss.
5. Clean up: delete the cache.

## Exam tips

- Azure Managed Redis replaces Azure Cache for Redis; expect it in new scenarios.
- Port **10000** with TLS; Entra authentication through the credential provider for redis-py.
- Cache-aside: read the cache, on a miss load and `SET ... EX`, on update delete the key.
- Know `EXPIRE`, `TTL`, and the eviction policies `volatile-lru`, `allkeys-lru` and `noeviction`.

## Key terms

- **Cache-aside**: the app reads the cache first and fills it on a miss.
- **TTL**: time to live, the seconds before a key expires.
- **Eviction policy**: what Redis removes when memory is full.
- **Cache stampede**: many simultaneous misses on one expired key.
