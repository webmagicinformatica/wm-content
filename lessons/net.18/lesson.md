# CDNs and caching at the edge: cache keys, cache headers, origins and invalidation

You ship a fix to your site's JavaScript, but half your users still get the old file an hour later. Or the opposite: your CDN bill grows, yet almost every request still reaches your servers. Both problems come from the same place: how the CDN decides what to cache, for how long, and under which key.

A CDN is like a chain of local corner shops stocked from one central warehouse. Most customers never travel to the warehouse, and the label on each box says how long it stays fresh.

## How a CDN works

A **content delivery network (CDN)** runs **edge locations** in many cities, close to users. DNS sends each user to a nearby edge.

- A **cache hit**: the edge has a fresh copy and answers at once.
- A **cache miss**: the edge fetches the object from the **origin** (a storage bucket, a load balancer or an app), stores it, and answers. The next user near that edge gets a hit.
- The **hit ratio** is the share of requests answered from the edge. A high ratio means faster pages and less load on the origin.

## Cache headers: the origin decides

The origin's response headers tell every cache what to do:

| Header | Meaning |
|---|---|
| `Cache-Control: max-age=3600` | Any cache may keep this for 3,600 seconds |
| `Cache-Control: s-maxage=300` | Shared caches such as a CDN keep it for 300 seconds; overrides `max-age` there |
| `Cache-Control: private` | Only the user's browser may cache it, never the CDN |
| `Cache-Control: no-store` | Nobody may store it |
| `Cache-Control: no-cache` | Caches may store it but must check with the origin before each use |
| `ETag`, `Last-Modified` | Let a cache **revalidate**: ask "has this changed?" and get `304 Not Modified` if not |

The origin decides by default, and the CDN can override it with its own minimum, default and maximum times. The `Age` header in a response shows how many seconds a copy has been in a cache.

## The cache key

The **cache key** is what the CDN uses to decide whether two requests want the same object. By default it is the host and path. You can add query strings, headers and cookies, but only when the response really depends on them.

- **Too much in the key** (every cookie, every query string) and each user gets a separate copy, so the hit ratio collapses.
- **Too little in the key** (ignoring a cookie or header that changes the response) and one user's page, with their name or basket, can be served to another.

Personalised responses should be `private` or `no-store`, so the CDN never shares them.

## Versioned file names beat invalidations

An **invalidation** tells the CDN to drop objects before they expire. It takes time to reach every edge, and some providers charge for it beyond a free allowance. A better pattern for static files is **versioned file names**: the build puts a content hash in the name, such as `app.3f2a1c.js`. A new build makes a new name, so there is nothing to invalidate. You can then cache those files for a very long time, marked `immutable`, and give the HTML that refers to them a short lifetime.

## Edge features and examples

Edges do more than cache: **TLS at the edge**, **web application firewalls**, **DDoS protection** and **edge functions** that run small pieces of code near users. Common CDNs are **Amazon CloudFront**, **Azure Front Door**, **Cloud CDN** on Google Cloud and **Cloudflare**.

## Protect the origin

If users can reach the origin directly, they bypass the cache, the firewall and the DDoS protection. Lock it down:

- **Origin access control**: a storage bucket accepts requests only from your CDN distribution.
- **Private origins**: the CDN reaches the origin over a private connection, and the origin has no public address.
- **Allow only the CDN**: firewall rules allow only the CDN's published ranges, often with a secret header checked by the origin.

## Worked example: read cache headers

```bash
curl -sI https://www.example.com/assets/app.3f2a1c.js | grep -iE 'cache-control|age'
# cache-control: public, max-age=31536000, immutable
# age: 5120

curl -sI https://www.example.com/index.html | grep -iE 'cache-control|etag'
# cache-control: public, max-age=60, s-maxage=300
# etag: "5d8c72a5"
```

The versioned script may be cached for a year, and the `age` shows this copy has been at the edge for 5,120 seconds. The HTML is cached by browsers for 60 seconds and by the CDN for 300, so a new release reaches every user within about five minutes, and it points at new versioned file names.

## Try it

1. Run `curl -sI https://example.com` and read the `cache-control`, `etag` and `age` headers if they are present.
2. Run it again a few seconds later and see whether `age` grows: that copy is coming from a cache.
3. Open your browser's developer tools, Network tab, reload a site you use, and look at the cache headers of a script with a hash in its name.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Caching HTML for a long time, so releases appear hours late.
- Adding all cookies to the cache key, which turns every request into a miss.
- Caching personalised pages without `private`, so users see each other's data.
- Relying on invalidations for every release instead of versioned file names.
- Leaving the origin open to the internet, so the CDN can be bypassed.

## Key terms

- **Edge location**: a CDN site close to users.
- **Cache hit and miss**: served from the edge, or fetched from the origin.
- **Origin**: where the CDN gets the real content.
- **Cache key**: what makes two requests the same object.
- **Invalidation**: removing objects from the cache before they expire.
