# Amazon CloudFront: origins, behaviors, cache policies, invalidations and caching issues

You deploy a new version of your site, and half your users still see the old one. Meanwhile the origin servers are busy, even though almost every page is the same for everyone. Both problems live in Amazon CloudFront's cache settings. This page explains how a distribution decides what to cache, for how long, and how to fix the usual problems.

## Distributions and origins

A **distribution** is CloudFront's configuration for one site or application, with a domain name such as `d111111abcdef8.cloudfront.net` (or your own, with an ACM certificate from us-east-1). It serves users from **edge locations** around the world.

An **origin** is where CloudFront fetches content on a cache miss:

- **Amazon S3 bucket**: keep the bucket private and use **origin access control (OAC)**. CloudFront signs its requests, and the bucket policy allows only your distribution. OAC replaces the older origin access identity (OAI).
- **Application Load Balancer** or EC2 for dynamic content.
- **Custom origins**: any HTTP server, including an S3 website endpoint.
- **Origin groups** pair a primary and a secondary origin. When the primary returns chosen error codes or times out, CloudFront retries the request on the secondary, for GET, HEAD and OPTIONS requests.

## Cache behaviors

A **cache behavior** applies settings to requests whose path matches a **path pattern**, such as `/api/*` or `/images/*.jpg`. Each behavior chooses an origin, a **viewer protocol policy** (for example redirect HTTP to HTTPS), allowed HTTP methods and its policies. Behaviors are checked **in order**, and the **default behavior** (`*`) catches everything else. Put specific patterns before general ones.

## Cache policies and the cache key

The **cache key** is what makes two requests "the same" for caching. By default it is the domain name and the URL path. A **cache policy** decides:

- which **headers**, **cookies** and **query strings** are added to the cache key;
- the **minimum, default and maximum TTL**.

Every value you add to the cache key creates more distinct cached copies and **lowers the cache hit ratio**. Adding all cookies, for example, can make almost every request a miss. Add only what really changes the response.

An **origin request policy** sends extra headers, cookies or query strings to the origin **without** adding them to the cache key. A **response headers policy** adds headers, such as security headers or CORS headers, to responses.

AWS provides managed policies, such as **CachingOptimized** for static content and **CachingDisabled** for content that must never be cached.

## TTLs and Cache-Control

How long an object stays in the cache depends on the origin's `Cache-Control` (`max-age`, `s-maxage`) or `Expires` headers, limited by the cache policy's minimum and maximum TTL. If the origin sends no caching headers, CloudFront uses the default TTL (24 hours in the managed CachingOptimized policy).

## Invalidations or versioned file names

When content changes before its TTL ends:

- An **invalidation** removes paths from every edge cache, for example `/index.html` or `/images/*`. It takes a little while to complete, and invalidations beyond a monthly free allowance are charged; check the current pricing page.
- **Versioned file names**, such as `app.3f2c1.js` or `/v2/logo.png`, make each release a new object. Nothing needs to be removed, old and new versions never mix, and you can roll back. For static assets, this is the better habit; keep invalidations for files whose names cannot change, such as `index.html`.

```bash
aws cloudfront create-invalidation --distribution-id E1EXAMPLE123 --paths "/index.html"
curl -sI https://d111111abcdef8.cloudfront.net/index.html | grep -i x-cache
```

The `x-cache` header shows `Hit from cloudfront` or `Miss from cloudfront`.

## Monitoring

- **CloudWatch metrics** (in US East (N. Virginia)): requests, bytes downloaded, and 4xx, 5xx and total error rates. **Additional metrics**, such as cache hit rate and origin latency, can be turned on for a charge.
- **Standard logs** (access logs): one record per request, with the edge result type (Hit, Miss, Error), status code and time taken, delivered to S3 or other destinations.
- **Real-time logs**: delivered within seconds to Amazon Kinesis Data Streams, for live dashboards.

## Fixing common issues

| Symptom | Likely cause | Fix |
|---|---|---|
| Users see old content | Long TTL, no invalidation | Invalidate, or use versioned names; lower the TTL |
| Low cache hit ratio | Cache key includes all headers, cookies or query strings | Narrow the cache policy; use an origin request policy |
| 403 from an S3 origin | Bucket policy does not allow the distribution through OAC; or objects use SSE-KMS and the key policy does not allow CloudFront | Update the bucket policy (the console offers it); allow the CloudFront service principal in the KMS key policy |
| 403 on the root URL | No default root object | Set `index.html` as the default root object |
| Requests go to the wrong origin | Behavior order: `*` or a broad pattern matches first | Move specific path patterns higher |
| 502 or 504 | Origin TLS problem, or origin too slow | Check the origin certificate and timeouts |

## Try it

1. Create a private S3 bucket and upload `index.html`.
2. In CloudFront, choose **Create distribution**, pick the bucket as the S3 origin with **Use recommended origin settings** (this creates the OAC and bucket policy), then set the default root object to `index.html` under **General > Settings > Edit**.
3. Wait for deployment, and open the distribution's domain name.
4. Clean up: disable the distribution, wait until it is deployed, delete it, then empty and delete the bucket.

## Exam tips

- Use origin access control so an S3 origin stays private.
- Fewer values in the cache key means a higher cache hit ratio.
- Versioned file names beat invalidations for static assets.
- A 403 from S3 behind CloudFront usually means the bucket policy, OAC or KMS key policy.
- Behaviors are evaluated in order; the default `*` behavior comes last.

## Key terms

- **Origin access control (OAC)**: lets only your distribution read a private S3 bucket.
- **Cache behavior**: settings applied to requests that match a path pattern.
- **Cache key**: the values that identify a cached object.
- **Invalidation**: removal of cached objects before their TTL ends.
- **Cache hit ratio**: the share of requests served from the edge cache.
