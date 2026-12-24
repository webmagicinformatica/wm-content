# Designing global front ends: Application Load Balancer, Cloud CDN, Cloud Armor and Service Extensions

A streaming site launches a new season and traffic jumps tenfold in an hour. Users in three continents expect pages and video to start quickly, and bots start hammering the login page. The front end, the part of the architecture users reach first, has to be fast, global and protected at the same time. On Google Cloud, that front end is usually a global external Application Load Balancer with Cloud CDN and Cloud Armor attached.

## The global external Application Load Balancer

- **One anycast IP address.** Users everywhere connect to the same IP, and Google's network routes them to the nearest edge location, where TLS ends.
- **URL map.** Rules on host and path send requests to different **backend services** or **backend buckets**: `/api/*` to one service, `/static/*` to a Cloud Storage bucket.
- **Backends.** Managed instance groups, network endpoint groups (NEGs), **serverless NEGs** for Cloud Run, Cloud Run functions and App Engine, and backend buckets for static content.
- **Protocols.** HTTPS with HTTP/2 and HTTP/3 (QUIC) to clients. Certificates come from **Certificate Manager**, including Google-managed certificates that renew automatically.
- **Traffic management.** Weighted traffic splits, header-based routing, redirects and rewrites, useful for canary releases.

## Cloud CDN and Media CDN

- **Cloud CDN** caches responses at Google's edge for backends behind the Application Load Balancer. Control it with cache modes, TTLs and cache keys, and use **signed URLs or signed cookies** for private content.
- **Media CDN** is built for large media and video streaming, with very high throughput from Google's edge infrastructure. A media company with a large video library fits Media CDN.

## Cloud Armor

Cloud Armor policies attach to backend services and check requests at Google's edge, before they reach your backends.

- **WAF rules:** preconfigured rules based on the OWASP Top 10 (SQL injection, cross-site scripting and more).
- **Rate limiting:** throttle or ban clients that send too many requests.
- **Adaptive Protection:** machine learning that spots layer 7 attacks and suggests rules.
- **Bot management:** with reCAPTCHA, assess and challenge bots.
- **Allow and deny lists:** by IP range or geography.
- **Policy types:** **backend security policies** check requests before they reach a backend; **edge security policies** filter before the cache, so they protect cached content and buckets.
- DDoS protection for layer 3 and 4 is always on for these load balancers.

## Service Extensions

**Service Extensions** let you add custom logic in the load balancer's data path:

- **Callouts** send requests to your own service (for example, a custom authorisation check or header changes).
- **Plugins** run small WebAssembly programs directly in the data path for low-latency changes.

Use them when built-in routing and security features aren't enough.

## Private and user-facing access

- **Internal Application Load Balancer** gives private services a load-balanced internal IP. The **cross-region** internal version lets clients in several regions reach backends in several regions, with failover.
- **Identity-Aware Proxy (IAP)** on the load balancer checks a user's identity and context before letting them reach an internal web app, without a VPN.

## Worked example: a media site

1. Global external Application Load Balancer with one anycast IP and a Google-managed certificate.
2. URL map: `/api/*` to a serverless NEG for Cloud Run in two regions, `/assets/*` to a backend bucket.
3. Cloud CDN on the bucket for images; Media CDN for the video library.
4. Cloud Armor: OWASP rules and rate limiting on `/login`, Adaptive Protection on, an edge security policy on the bucket.
5. An admin tool behind IAP for staff only.

## Try it

In Cloud Shell (Cloud Armor policies themselves cost little; delete them after):

1. `gcloud compute security-policies create demo-policy --description="demo"`
2. Add a preconfigured WAF rule: `gcloud compute security-policies rules create 1000 --security-policy=demo-policy --expression="evaluatePreconfiguredWaf('sqli-v33-stable')" --action=deny-403`
3. List the rules: `gcloud compute security-policies describe demo-policy --format="yaml(rules)"`
4. Clean up: `gcloud compute security-policies delete demo-policy --quiet`

## Exam tips

- One global IP, users worldwide, HTTP traffic: global external Application Load Balancer.
- OWASP attacks, rate limits or geography rules: Cloud Armor.
- Static or cacheable content close to users: Cloud CDN. Large video libraries: Media CDN.
- Cloud Run behind a load balancer: serverless NEG.
- Staff access to an internal web app without a VPN: IAP.

## Key terms

- **Anycast:** one IP address announced from many locations, so users reach the nearest one.
- **URL map:** the routing rules of an Application Load Balancer.
- **Serverless NEG:** a backend that points at a serverless service such as Cloud Run.
- **WAF:** web application firewall, rules that inspect HTTP requests.
