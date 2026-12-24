# Scalability and performance: autoscaling, caching, content delivery and latency

A streaming service announces a new series. At 8 p.m. ten times the usual number of viewers arrive in five minutes. If the design scales by someone resizing a server, the first viewers get errors and the rest get bored. A scalable design absorbs the spike automatically and keeps response times steady while it does.

## Scale out, not up

- **Vertical scaling** (scaling up) makes one machine bigger. It's simple, but it has a ceiling and usually needs a restart.
- **Horizontal scaling** (scaling out) adds more copies. It has no practical ceiling and survives the loss of one copy, but the service must be **stateless**: session data and files live in shared services such as Memorystore, Firestore or Cloud Storage, not on the instance.

## Autoscaling options on Google Cloud

| Platform | What scales | Signals |
|---|---|---|
| Managed instance groups | Number of VMs | CPU utilisation, load balancer serving capacity, Cloud Monitoring metrics, schedules (for predictable peaks) |
| GKE | Pods (Horizontal Pod Autoscaler), Pod size (Vertical Pod Autoscaler), nodes (cluster autoscaler; Autopilot manages nodes for you) | CPU, memory, custom and external metrics |
| Cloud Run | Container instances | Concurrent requests and CPU; minimum instances to avoid cold starts, maximum instances to cap cost |

Autoscaling takes time: a new VM needs to boot and pass health checks. For a known peak, scale up beforehand with a schedule or by raising the minimum.

## Caching at every layer

- **At the edge:** Cloud CDN caches content from your load balancer at Google's edge locations; **Media CDN** is built for large media files and video streaming.
- **In the application tier:** **Memorystore** (for Redis or Valkey, or Memcached) keeps hot data in memory, such as sessions, catalogue pages and computed results.
- **For analytics:** BigQuery caches query results, and **BI Engine** speeds up dashboards.

A cache needs a plan for expiry and for what happens on a miss.

## Decouple to absorb spikes

Put **Pub/Sub** between the part that receives work and the part that does it. The front end accepts requests quickly and publishes messages; workers process them at their own pace and scale with the backlog. Users wait less, and a slow downstream system no longer slows the front door.

## Latency: put things near users

- Run compute in regions near your users, and use the **global external Application Load Balancer** to send each user to the nearest healthy backend.
- Use the **Premium network tier** so traffic rides Google's network from the edge close to the user.
- Put **read replicas** close to readers (Cloud SQL cross-region read replicas), or use services that scale globally (Spanner multi-region, Firestore).
- Keep chatty components in the same region; every cross-region call adds round-trip time.

## Databases that scale

- **Cloud SQL:** scale up the instance and add read replicas for read-heavy work; writes go to one primary.
- **AlloyDB:** PostgreSQL-compatible with read pools for heavy reads and fast analytics.
- **Spanner:** relational, strongly consistent and horizontally scalable, regionally or across regions.
- **Bigtable:** very high throughput for time series and large key-value workloads.
- **Firestore:** serverless document database that scales automatically.

## Plan for the peak

Know your quotas before the busy day, request increases early, and use **reservations** when you must be sure capacity is there. Load-test at the expected peak (and above it) to find the first bottleneck.

## Worked example: a product launch

Expected: ten times normal traffic for two hours, mostly reading product pages, with orders processed in the background.

1. Cloud CDN on the global external Application Load Balancer for images and cacheable pages.
2. The web tier on Cloud Run with a raised minimum of instances for the launch window and a maximum that protects the database.
3. Memorystore for sessions and hot product data.
4. Orders published to Pub/Sub and processed by workers that scale with the backlog.
5. Cloud SQL read replicas for product queries; quotas checked and a load test run a week before.

## Try it

1. Pick an app you know and mark which parts are stateless and which hold state.
2. For each part, choose an autoscaling signal.
3. Name one thing you would cache and where.
4. Find one synchronous call you could replace with Pub/Sub.
5. Nothing to clean up: this is a design exercise.

## Exam tips

- "Unpredictable spikes" points to autoscaling and serverless; "predictable daily peak" adds scheduled scaling or a higher minimum.
- Static and media content at global scale points to Cloud CDN or Media CDN.
- "Front end slows when the back end is slow" points to decoupling with Pub/Sub.
- Global, strongly consistent relational data at scale points to Spanner; read-heavy relational work points to read replicas.

## Key terms

- **Horizontal scaling:** adding copies; needs stateless services.
- **Cold start:** the delay while a new instance starts.
- **Cache hit / miss:** whether data was found in the cache.
- **Backlog:** messages waiting to be processed.
