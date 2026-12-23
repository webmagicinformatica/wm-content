# Amazon CloudFront: caching, origins and securing content at the edge

When content lives in one Region, users far away wait for every request to cross the world. **Amazon CloudFront** is the content delivery network (CDN) of AWS: it keeps copies of your content in edge locations close to users, so they get it faster, your origin does less work, and you can secure content before requests ever reach your servers.

## How caching works

1. DNS sends the user to a nearby **edge location**.
2. **Cache hit**: the edge has a valid copy and answers at once.
3. **Cache miss**: the edge asks a **regional edge cache**, a larger cache shared by many edge locations.
4. If that also misses, CloudFront fetches the object from the **origin**, then caches it on the way back.

More hits mean lower latency for users and fewer requests to the origin. The CloudFront console shows the cache hit ratio, which is worth watching.

## Origins

- **Amazon S3** buckets for static files.
- **Application Load Balancers** and **EC2** instances for dynamic content (CloudFront also speeds up uncached, dynamic requests by keeping connections to the origin open over the AWS network).
- **Any HTTP server** (a custom origin), even outside AWS.
- **Origin groups**: a primary and a secondary origin. If the primary is unreachable or returns status codes you choose, CloudFront retries on the secondary.

## Cache behaviours, policies and invalidations

A **distribution** has a default cache behaviour (`*`) and can add more by **path pattern**, such as `/images/*` or `/api/*`. Each behaviour picks an origin and its settings: allowed HTTP methods, viewer protocol policy (for example redirect HTTP to HTTPS) and policies.

- A **cache policy** sets the **minimum, default and maximum TTL** and the **cache key**: which headers, cookies and query strings make two requests different. A smaller cache key gives more hits.
- An **origin request policy** sends extra values to the origin without adding them to the cache key.
- An **invalidation** removes objects from edge caches before their TTL ends (for example `/images/*`). Invalidations beyond a monthly free allowance are charged; check the current pricing page.
- **Versioned file names** (`app.v2.js`) avoid invalidations: a changed file is a new object.

## Origin access control (OAC)

If users can reach a bucket directly, they bypass CloudFront's HTTPS, WAF, geographic and signed URL rules. **Origin access control** fixes this:

- CloudFront signs its requests to S3.
- The bucket policy allows the `cloudfront.amazonaws.com` service principal, with a condition on your distribution's ARN.
- **Block Public Access** stays on, so direct requests are denied.

OAC replaces the older origin access identity (OAI) and supports buckets encrypted with SSE-KMS.

```json
{
  "Effect": "Allow",
  "Principal": { "Service": "cloudfront.amazonaws.com" },
  "Action": "s3:GetObject",
  "Resource": "arn:aws:s3:::my-media-bucket/*",
  "Condition": { "StringEquals": { "AWS:SourceArn": "arn:aws:cloudfront::111122223333:distribution/EDFDVBD6EXAMPLE" } }
}
```

For load balancer origins, allow only CloudFront in the security group (AWS publishes a managed prefix list for CloudFront), or use CloudFront VPC origins to reach a load balancer or instance in a private subnet.

## Securing content at the edge

| Feature | What it does |
|---|---|
| **HTTPS with ACM** | A certificate for your own domain, requested or imported in **us-east-1** (N. Virginia) |
| **AWS WAF** | A web ACL on the distribution filters attacks such as SQL injection; AWS Shield Standard is included |
| **Geographic restrictions** | Allow or block whole countries |
| **Signed URLs** | Access to one file, for example a single download |
| **Signed cookies** | Access to many files, for example a members' video library |

Signed URLs and cookies are verified with public keys in a **trusted key group**.

## Logic at the edge

| | CloudFront Functions | Lambda@Edge |
|---|---|---|
| Language | Lightweight JavaScript | Node.js or Python |
| Events | Viewer request and viewer response | Viewer and origin request and response |
| Network access | No | Yes |
| Typical use | Header changes, redirects, URL rewrites, simple token checks | Heavier logic, calls to other services |

Choose CloudFront Functions for small, high-volume tasks; they cost less. Check the current documentation for the limits of each.

## Cost

CloudFront often lowers cost as well as latency: cached requests don't reach the origin, and data transfer from AWS origins to CloudFront isn't charged. **Price classes** let you leave out the more expensive edge Regions if your users don't need them. Check the current pricing page for rates and plans.

## Worked example

A media site stores files in a private S3 bucket and runs its API behind an ALB:

- Default behaviour `*` and `/images/*` go to S3 through **OAC**, with a long TTL and versioned file names.
- `/api/*` goes to the ALB with caching disabled and all methods allowed.
- `www.example.com` uses an **ACM certificate in us-east-1**, a **WAF web ACL**, and **signed cookies** for members-only videos.
- A **CloudFront Function** redirects old URLs.

## Try it

1. Create a private S3 bucket and upload `index.html`.
2. In the CloudFront console choose **Create distribution**, pick the bucket as the origin and choose **Origin access control** (let CloudFront update the bucket policy). Choose pay-as-you-go if asked for a plan, and **Do not enable security protections** (WAF is charged).
3. Open the distribution's domain name (it looks like `d111111abcdef8.cloudfront.net`) followed by `/index.html`, and see the page. Try the S3 object URL directly and see **Access Denied**.
4. Clean up: disable, then delete the distribution; empty and delete the bucket.

## Exam tips

- Questions about "serve S3 content only through CloudFront" point to **origin access control** with a bucket policy.
- "Certificate for a CloudFront custom domain" means **ACM in us-east-1**.
- "Paid content for logged-in users": **signed URLs** for single files, **signed cookies** for many.
- "Reduce load on the origin and latency for global static content" points to CloudFront caching, often the most cost-effective answer.
- Header rewrites and redirects at high scale point to **CloudFront Functions**; network calls point to **Lambda@Edge**.

## Key terms

- **Edge location**: a CloudFront site that caches content near users.
- **Origin**: where the content really lives.
- **Cache behaviour**: settings for requests matching a path pattern.
- **OAC**: lets only CloudFront read a private S3 bucket.
- **TTL**: how long an object stays cached.
