# Worked design: a scalable web application on the cloud

"Design a product catalogue website for a retailer. Traffic is quiet most of the year, then jumps during festival sales." This is one of the most common cloud design questions, because it touches every building block. Here is a complete answer, in the order you'd give it in a 45-minute round.

## Step 1: requirements

Ask, then write the answers on the left of the board. Assume the interviewer told you:

**Functional**

- Shoppers browse categories, search and view product pages with images.
- Staff add and update products and prices.

**Non-functional**

- **Spiky traffic**: quiet most days, many times busier during sales.
- **High availability**: target 99.9% (about 8.76 hours of downtime a year).
- **Fast pages** for users across India.
- **Low cost when quiet**.
- **Secure** admin access, and **easy to operate** with a small team.

## Step 2: rough estimates

```text
Assume 1 million page views a day         = about 10 per second on average
Assume sales bring 20 times the average   = about 200 per second at peak
Most traffic is reads; product updates are a few per minute
Assume 100,000 products x 5 images x 200 KB = about 100 GB of images
```

Two conclusions: reads dominate, so caching and a CDN pay off; the data is small, so one managed relational database with a replica is enough.

## Step 3: high-level design

Draw the request path from left to right:

1. **DNS** points the domain at the CDN.
2. A **CDN** serves images, CSS and JavaScript from locations near users, and caches public product pages for a short TTL. A **web application firewall (WAF)** in front blocks common attacks and abusive traffic.
3. A **layer 7 load balancer** sends the rest to the app.
4. **Stateless containers** (or VMs) run in an **autoscaling group across three availability zones**. They scale out on CPU or requests per target during a sale, and back in afterwards.
5. An **in-memory cache** holds hot product data, so most reads never reach the database.
6. A **managed relational database** with a **standby in another zone** for automatic failover, plus a **read replica** for search and reporting.
7. **Object storage** holds product images, served through the CDN.

| Block | AWS | Azure | Google Cloud |
|---|---|---|---|
| DNS | Route 53 | Azure DNS | Cloud DNS |
| CDN and WAF | CloudFront, AWS WAF | Front Door with Web Application Firewall | Cloud CDN, Cloud Armor |
| Load balancer | Application Load Balancer | Application Gateway or Front Door | Application Load Balancer |
| Containers | Amazon ECS on AWS Fargate, or EKS | Azure Container Apps, or AKS | Cloud Run, or GKE |
| Cache | ElastiCache | Azure Managed Redis | Memorystore |
| Database | RDS or Aurora, Multi-AZ | Azure Database for PostgreSQL flexible server, zone-redundant HA | Cloud SQL with high availability |
| Object storage | S3 | Blob Storage | Cloud Storage |

## Step 4: deep dive on security and operations

**Security**

- **Private subnets** for the app and database; only the load balancer and CDN face the internet.
- **Least-privilege roles** for the app (an IAM role, a managed identity or a service account) that can read only its own bucket and secrets.
- Database passwords and API keys in a **secrets manager** (AWS Secrets Manager, Azure Key Vault, Google Cloud Secret Manager), never in code or images.
- TLS everywhere, encryption at rest, and staff admin pages behind single sign-on.

**Operations**

- **CI/CD**: on each merge, run tests, build a container image, push it to a registry, and deploy **blue/green**. The new version (green) runs beside the old one (blue); the load balancer switches traffic once health checks pass, and switches back if errors rise.
- **Metrics, logs and alerts**: latency, traffic, errors and saturation on a dashboard; logs in one central place; alerts on what users feel, such as error rate and slow pages.
- **Backups**: automated database backups with point-in-time restore, copied to a second region. For a catalogue, backup and restore is often enough for DR; agree the RTO and RPO with the business.

## Step 5: trade-offs

- **Containers vs serverless.** Serverless containers or functions scale to zero, so they're cheap when quiet, but you accept cold starts and platform limits. Always-on containers give more control at a steady minimum cost.
- **Managed vs self-run database.** Managed services handle patching, backups and failover for a higher price. Self-running on VMs saves money only if you have the skills and time.
- **Cost vs availability.** Three zones in one region meets 99.9% for most catalogues. A second active region costs far more and only makes sense if the business needs it.

## "How would you scale it ten times?"

Don't just say "add servers". Walk through the bottleneck, using your estimates: 200 requests per second becomes about 2,000.

1. **CDN and cache first**: raise the hit ratio so most of the extra traffic never reaches the app.
2. **App tier**: raise the autoscaling maximum and check cloud quotas.
3. **Database**: add read replicas and connection pooling; writes are still small.
4. **Load test** before the sale, not during it.
5. Only then consider sharding or a second region.

## Presenting it in the time

Spend about 7 minutes on requirements, 3 on estimates and 12 on the diagram. Then ask which part to go deeper on. Tick each requirement on the left as a block covers it, so the interviewer sees the design meet every need.

## Try it

1. Redraw this design from memory on paper, for the cloud your target job uses.
2. Tick each requirement as you add the block that meets it.
3. Answer "ten times the traffic" out loud in two minutes. Nothing to clean up.

## Common mistakes

- **Putting the database in a public subnet.**
- **Ignoring the quiet periods** when the requirement says low cost.
- **Forgetting deployment and monitoring**, which are what DevOps interviewers care about.
- **Answering "ten times" with only "more servers"** instead of finding the bottleneck.

## Key terms

- **Blue/green deployment**: running the new version beside the old and switching traffic between them.
- **WAF**: a web application firewall that filters malicious HTTP traffic.
- **Cache hit ratio**: the share of requests served from a cache.
- **Least privilege**: giving each identity only the permissions it needs.
