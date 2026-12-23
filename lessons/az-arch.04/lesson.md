# Recovery objectives: RTO, RPO, SLAs and composite availability

Every recovery design starts with two questions to the business: how long can this be down, and how much data can we lose? The answers decide whether a nightly backup is enough or whether you need a second region running all the time. Asking them first keeps you from spending too much on a quiet internal tool, or too little on the system that takes customer payments.

## RTO and RPO

- **Recovery time objective (RTO):** the longest a workload may be unavailable after a failure. "Back online within one hour" is an RTO of one hour.
- **Recovery point objective (RPO):** how much data, measured in time, may be lost. "Lose no more than 15 minutes of data" is an RPO of 15 minutes, so you need a copy at least every 15 minutes.

Picture a timeline with an outage in the middle. RPO is measured **backwards** from the outage to the last good copy. RTO is measured **forwards** from the outage to the moment service is restored.

## Backup and disaster recovery

They solve different problems, and most workloads need both:

| | Backup | Disaster recovery |
|---|---|---|
| **Recovers** | Data | Service |
| **Typical cause** | Accidental deletion, corruption, ransomware | A region or datacentre outage |
| **How** | Point-in-time copies kept for days to years | Replication to another zone or region, with failover |

Replication alone is not a backup: if data is deleted or encrypted by ransomware, the damage replicates too.

## Service level agreements

Each Azure service publishes an **SLA**: the availability Microsoft commits to, such as 99.9% or 99.99%, often depending on how you deploy it (for example, across availability zones).

When services **depend on each other in a chain**, the **composite SLA** is the product of their SLAs:

- Web app 99.95% × database 99.99% = 0.9995 × 0.9999 ≈ **99.94%**.

Every extra dependency lowers the total. **Redundancy** raises it: two independent copies, where either can serve, fail together only if both fail:

- 1 − (1 − 0.999)² = **99.9999%** for two independent 99.9% instances.

Remember the numbers: 99.9% allows about 8.8 hours of downtime a year; 99.99% about 53 minutes.

## Recovery tiers

| Tier | RTO | Cost |
|---|---|---|
| **Backup and restore** | Hours to days | Lowest |
| **Pilot light / warm standby:** a smaller copy in another region, scaled up on failover | Minutes to an hour | Medium |
| **Active-active:** full capacity in two regions, serving traffic | Near zero | Highest |

Pick the **cheapest option that meets both RTO and RPO**. Different parts of one system can use different tiers.

## Test it

Run **disaster recovery drills** and **test restores** on a schedule. An untested backup is a hope, not a plan. Test failovers also show how long recovery really takes, which is your real RTO.

## Worked example

An ordering system has a web tier and a database. The business says: back online within one hour, lose at most five minutes of orders, and the catalogue images can be restored within a day. The web tier is stateless, so a **warm standby** in a second region, scaled up on failover, meets one hour. The database needs an RPO of five minutes, so it uses **asynchronous geo-replication** to that region, which typically lags by seconds. Images use **geo-redundant storage** plus backup. Composite availability within the primary region is web app 99.95% × database 99.99% ≈ 99.94%, and a twice-yearly failover drill proves the RTO.

## Try it

1. Pick a system you know and write down its RTO and RPO as a sentence the business would agree with.
2. List its chained dependencies and their SLAs from the Microsoft SLA pages, then multiply them.
3. Decide which recovery tier each part needs. No Azure resources are needed, so there is nothing to clean up.

## Exam tips

- "Lose no more than X minutes of data" sets the **RPO**; "back within X hours" sets the **RTO**.
- Composite SLA of a chain: **multiply** the SLAs. Redundancy raises availability.
- Replication isn't backup: ransomware and deletions replicate.
- Choose the **cheapest** design that meets both objectives.

## Key terms

- **RTO:** maximum acceptable downtime.
- **RPO:** maximum acceptable data loss, in time.
- **SLA:** a provider's committed availability.
- **Composite SLA:** the combined availability of dependent services.
- **Warm standby:** a reduced copy in another region, scaled up on failover.
