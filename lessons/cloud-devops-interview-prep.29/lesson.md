# High availability and disaster recovery: zones, regions, RTO and RPO

It's 2 a.m. and a data centre in your cloud region loses power. Does your site stay up? Now imagine the whole region has a problem for a day. How long until you're back, and how much data do you lose?

**High availability (HA)** is about staying up through small, common failures. **Disaster recovery (DR)** is about coming back after big, rare ones. Interviewers expect clear words and rough numbers for both.

## What the "nines" mean

Availability is the share of time a system works. Targets are often written as "nines". Use these rough figures (a year has about 8,760 hours):

| Availability | Downtime per year | Downtime per month (about) |
|---|---|---|
| 99% | about 3.65 days | about 7.3 hours |
| 99.9% | about 8.76 hours | about 43.8 minutes |
| 99.95% | about 4.38 hours | about 21.9 minutes |
| 99.99% | about 52.6 minutes | about 4.4 minutes |
| 99.999% | about 5.3 minutes | about 26 seconds |

Each extra nine cuts allowed downtime by ten times, and usually costs much more. Ask what the business really needs before promising 99.99%.

Components in a chain multiply: two parts at 99.9% each give about 99.8% together. Redundant copies add up the other way: two independent copies at 99% each, where either can serve, give about 99.99%. That is why removing single points of failure matters so much.

## Single points of failure

A **single point of failure** is any one part whose failure stops the whole system: one server, one database, one NAT gateway, one person who knows the password. Find them in your diagram and remove them:

- Run at least two app servers behind a load balancer.
- Use a managed database with a standby in another zone.
- Use managed services (load balancers, queues, object storage) that are already redundant.

## Zones for HA, regions for DR

- An **availability zone** is one or more data centres with their own power, cooling and networking, within a region. Zones in a region are close enough for fast, synchronous replication.
- A **region** is a separate geographic area with several zones.

AWS calls them Availability Zones, Azure calls them availability zones, and Google Cloud calls them zones. Not every region has zones, so check the documentation for the region you use.

Spread servers and databases across **two or three zones** for high availability: a zone failure becomes a non-event. Use **a second region** for disaster recovery, or when users in another part of the world need low latency, or when rules require data in a specific country.

## RTO and RPO

Two numbers define a DR plan:

- **RTO (recovery time objective)**: how long the system may be down before it's back. "We must be running again within 1 hour."
- **RPO (recovery point objective)**: how much data, measured in time, you can afford to lose. "We can lose at most 5 minutes of orders."

RPO depends on how often you copy data: nightly backups mean an RPO of up to 24 hours; continuous replication means seconds or minutes. RTO depends on how much is already running in the recovery site and how automated the failover is.

## Four DR strategies

| Strategy | What runs in the second region | Typical RTO / RPO | Cost |
|---|---|---|---|
| Backup and restore | Only backups, copied to another region | Hours | Lowest |
| Pilot light | Data replicated; core pieces such as the database running, app servers off | Tens of minutes | Low |
| Warm standby | A scaled-down but working copy of the whole system | Minutes | Medium |
| Multi-site active-active | Full system in both regions, both serving traffic | Near zero | Highest |

The pattern: the faster the recovery and the less data you can lose, the more you pay to keep running in the second region. Pick the cheapest strategy that meets the RTO and RPO the business agreed.

Services that help: AWS Backup, Azure Backup and Google Cloud Backup and DR Service for backups; cross-region database replicas such as Aurora Global Database, Azure SQL Database failover groups and Cloud SQL cross-region read replicas; and DNS failover with Amazon Route 53, Azure Traffic Manager or Front Door, or Cloud DNS routing policies.

## Worked example

A shop runs in one region across three zones, with RTO 1 hour and RPO 15 minutes.

- **A zone fails.** Load balancer health checks stop sending traffic to that zone. The database fails over to its standby in another zone. Users may see a brief error, then carry on.
- **The region fails.** The team uses **pilot light**: the database is replicated to a second region continuously, so the RPO is the replication lag, seconds to minutes. They promote the replica, scale up app servers from the same container image, and switch DNS. With practice and automation, that fits inside 1 hour.

## Test it, or it doesn't count

An untested backup is a hope, not a plan. Restore backups on a schedule and check the data. Run failover drills, sometimes called game days, and time them against your RTO. Write down every manual step and automate it next time.

## Try it

1. For a system you know, write its availability target, RTO and RPO as you'd agree them with the business.
2. Mark every single point of failure on its diagram.
3. Choose a DR strategy and write one sentence on why it meets the RTO and RPO at the lowest cost. Nothing to clean up.

## Common mistakes

- **Mixing up RTO and RPO.** Time to recover versus data you lose.
- **Calling multi-zone a DR plan.** Zones protect against data-centre failures, not a regional outage or a deleted database.
- **Replication without backups.** A bad delete replicates too; you still need point-in-time backups.
- **Promising five nines** without asking what the business needs or will pay for.
- **Never testing restores.**

## Key terms

- **High availability**: staying up through common failures, usually with redundancy across zones.
- **Disaster recovery**: restoring service after a major failure, often in another region.
- **Availability zone**: an isolated location within a region.
- **RTO**: the maximum acceptable time to recover.
- **RPO**: the maximum acceptable data loss, measured in time.
- **Pilot light / warm standby**: DR strategies with a minimal or scaled-down copy running in a second region.
