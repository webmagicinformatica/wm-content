# Caching for applications: Azure Managed Redis and Azure Front Door

A product catalogue page runs the same five database queries for every visitor, and the price list changes only twice a day. On a busy evening the database hits full load and pages slow to several seconds, while customers in other continents also wait for every image to cross the world. Both problems have the same cure: keep a copy of the answer closer to the person asking.

## Caching patterns

- **Cache-aside:** the app looks in the cache first; on a miss it reads the database, then writes the result to the cache with a **time to live (TTL)**. The most common pattern.
- **Session state:** store user sessions in a shared cache so any app instance can serve any user.
- **Output caching:** cache whole rendered pages or API responses.
- **Distributed locks, counters and leaderboards:** Redis data structures such as sorted sets make these simple and fast.
- **Message broker features:** Redis pub/sub and streams for light messaging.

## Azure Managed Redis

**Azure Managed Redis** is the current managed Redis service on Azure. It runs Redis Enterprise software and offers tiers by workload:

- **Memory Optimized:** high memory to compute ratio, for large data sets with modest throughput.
- **Balanced:** balanced memory and compute, the general choice.
- **Compute Optimized:** more compute for high-throughput workloads.
- **Flash Optimized:** keeps less-used data on fast flash to cut the cost of very large caches.

Design features: **availability zones**, **active geo-replication** across regions for multi-region apps, **Redis modules** such as search and JSON, private endpoints and Microsoft Entra authentication.

## Azure Cache for Redis is retiring

The older **Azure Cache for Redis** is on its way out:

- **Enterprise** and **Enterprise Flash** tiers retire on **31 March 2027**.
- **Basic, Standard** and **Premium** tiers retire on **30 September 2028**.
- Creating new caches in these tiers has been blocked during 2026.

New designs use **Azure Managed Redis**, and existing caches need a migration plan. Check the retirement FAQ for the current steps.

## Edge caching with Azure Front Door

For static content (images, scripts, style sheets) and cacheable API responses, **Azure Front Door Standard and Premium** cache content at edge locations around the world, close to users. You control caching with rules: what to cache, for how long, and whether query strings vary the cached copy. **Azure CDN from Microsoft (classic)** is retiring, so new designs use Front Door.

## Other caches

- The **Azure Cosmos DB integrated cache** for point reads and queries through a dedicated gateway.
- **App Service local cache** for site content, and in-process memory caches for tiny, per-instance data.
- **API Management** response caching at the gateway.

## Staleness and invalidation

A cache trades freshness for speed. Decide for each item:

- How stale may it be? Set the **TTL** to match: a price list that changes twice a day can safely be cached for minutes.
- How is it invalidated? Delete or update the cache entry when the source changes, or let the TTL expire.
- What happens on a cache failure? The app should fall back to the database, not fail.

## Worked example

1. The catalogue queries move to **cache-aside** with **Azure Managed Redis** (Balanced tier), with a 10-minute TTL for product details and explicit invalidation when a price changes. The numbers are a design choice.
2. User sessions move to the same cache so the web tier can scale out freely.
3. Product images and scripts are served through **Azure Front Door** with caching rules, so visitors in other continents get them from a nearby edge.
4. The cache is in two zones; the app reads from the database if the cache is unavailable.

## Try it

1. In the portal, search **Azure Managed Redis**, select **Create**, and look at the tier and size options without creating anything.
2. Open **Azure Front Door and CDN profiles > Create** and note the caching options on a route.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Reduce database load for frequently read data" points to cache-aside with Azure Managed Redis.
- "Serve static content quickly worldwide" points to Azure Front Door caching.
- "Session state shared across instances" points to a distributed cache.
- If an answer offers a new Azure Cache for Redis deployment, remember it is retiring; Azure Managed Redis is the current service.

## Key terms

- **Cache-aside:** the app loads data into the cache on a miss.
- **TTL (time to live):** how long a cached item stays valid.
- **Cache hit / miss:** whether the requested item was found in the cache.
- **Active geo-replication:** a cache replicated across regions, writable in each.
- **Edge location:** a point of presence close to users where Front Door caches content.
