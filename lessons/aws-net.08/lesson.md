# Amazon Route 53: records, alias records, routing policies and health checks

Every visit to your application starts with a DNS lookup. **Amazon Route 53** is the managed DNS service of AWS, and it can do more than return a fixed address: it can choose the answer by weight, latency, location or health. That makes DNS one of your first tools for availability and performance.

## Hosted zones and domains

Route 53 can **register domain names**, and it hosts the DNS records for domains (registered with Route 53 or elsewhere).

- A **public hosted zone** answers queries from anyone on the internet, for example for `example.com`.
- A **private hosted zone** answers only inside the VPCs you associate with it, for internal names such as `db.internal`. The VPCs need DNS resolution and DNS hostnames turned on.

## Record types

| Record | What it holds |
|---|---|
| **A** | Name to IPv4 address |
| **AAAA** | Name to IPv6 address |
| **CNAME** | Name to another name (not allowed at the zone apex) |
| **MX** | Mail servers for the domain |
| **TXT** | Text, often used to prove domain ownership |

### Alias records

An **alias record** is a Route 53 extension. It points a name at an AWS resource: an Elastic Load Balancing load balancer, a CloudFront distribution, an S3 static website endpoint, an API Gateway API, a Global Accelerator accelerator or another record in the same zone, among others.

- It works at the **zone apex** (`example.com` itself), where a CNAME isn't allowed.
- Route 53 follows the target's changing IP addresses for you, and the target sets the TTL.
- Alias queries to AWS resources aren't charged.

## Routing policies

| Policy | How the answer is chosen | Typical use |
|---|---|---|
| **Simple** | One record, no health checks | A single resource |
| **Weighted** | By the weights you set, for example 90 and 10 | Testing a new version, gradual migration |
| **Latency-based** | The Region with the lowest latency for this user | Multi-Region applications |
| **Failover** | Primary while healthy, otherwise secondary | Active-passive disaster recovery |
| **Geolocation** | The user's continent or country (with a default record) | Local content, legal or licensing rules |
| **Geoproximity** | Distance to your resources, adjusted by a **bias** | Shifting load between Regions |
| **Multivalue answer** | Up to eight healthy records; the client picks | Simple client-side spreading |
| **IP-based** | The user's IP range, listed in a **CIDR collection** | Routing known networks, such as an ISP's |

Geolocation is about where users are; latency is about measured network delay. They often give different answers.

## Health checks

A **health check** monitors one of three things:

1. **An endpoint**: Route 53 health checkers in several locations probe it over HTTP, HTTPS (optionally matching a string in the response) or TCP.
2. **Other health checks** (a calculated health check): healthy when enough of its child checks are healthy.
3. **A CloudWatch alarm**: healthy while the alarm is OK. Use this for resources that health checkers on the internet can't reach, such as those in private subnets.

Attach health checks to records in any policy except simple. Route 53 then leaves unhealthy endpoints out of its answers.

## Failover

**Failover routing** gives an **active-passive** design: a primary record with a health check, and a secondary record used only when the primary is unhealthy. The secondary can be:

- a **standby Region** running a copy of the application, or
- a **static website on Amazon S3** that tells users the service is temporarily down.

For **active-active**, use latency, weighted or geoproximity records with health checks, so every healthy Region serves traffic.

## TTL and change speed

Resolvers cache each answer for its **TTL** (time to live). A long TTL means fewer queries and lower cost, but slower changes. Before a planned migration, lower the TTL well ahead of time (at least one old TTL before), make the change, then raise it again. Alias records to AWS resources use the target's TTL.

## Hybrid DNS with Route 53 Resolver

Inside a VPC, the **Route 53 Resolver** answers DNS queries. For hybrid networks connected by VPN or Direct Connect:

- An **inbound endpoint** gives on-premises DNS servers IP addresses in your VPC to forward queries to, so they can resolve private hosted zones.
- An **outbound endpoint** with **forwarding rules** sends queries for your corporate domains from the VPC to on-premises DNS servers.

## Worked example

A shop runs in two Regions. Its records for `www.example.com`:

- **Latency** records, one alias per Region pointing at that Region's Application Load Balancer, each with a health check on `/health`.
- A **weighted** pair under `beta.example.com`: 90 to the current version, 10 to the new one.
- A **failover** record for `status.example.com`: primary is the application, secondary is a static S3 website.
- Internal names in a **private hosted zone**, resolved from the office through an **inbound Resolver endpoint**.

## Try it

1. Open the Route 53 console and choose **Hosted zones > Create hosted zone**. Domain name: `lab.example.com`, Type: **Public hosted zone**.
2. Choose **Create record**. Record name: `www`, Type: **A**, Value: `203.0.113.10`, TTL: `300`, Routing policy: **Weighted**, Weight: `90`, Record ID: `blue`. Add a second record with value `203.0.113.20`, weight `10`, Record ID: `green`.
3. Open **Health checks > Create health check** and look at the endpoint, calculated and CloudWatch alarm options, then cancel.
4. Clean up: delete both records, then the hosted zone (hosted zones are billed monthly; check the current pricing page).

## Exam tips

- Associate-level questions that need a DNS name for the zone apex pointing at a load balancer or CloudFront point to an **alias record**, not a CNAME.
- "Lowest latency for global users" points to **latency-based routing**; "users in a country must reach a specific site" points to **geolocation**.
- "Fail over to a static maintenance page" points to **failover routing** with an **S3 static website** as the secondary.
- Health checks for private resources use a **CloudWatch alarm**.
- "On-premises servers must resolve private hosted zone names" points to a **Route 53 Resolver inbound endpoint**.

## Key terms

- **Hosted zone**: the container for one domain's records.
- **Zone apex**: the bare domain, such as `example.com`.
- **Alias record**: a Route 53 record that points at an AWS resource.
- **Routing policy**: the rule that chooses the answer.
- **TTL**: how long resolvers may cache an answer.
