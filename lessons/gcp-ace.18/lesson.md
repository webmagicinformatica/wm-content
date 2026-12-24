# Database Center and multi-region redundancy across data services

An operations lead is asked two questions in one meeting: "Which of our forty databases have no backups?" and "If a whole region goes down, how much data would we lose, and for how long would we be down?" Database Center answers the first. The redundancy options of each data service answer the second.

## Database Center

Database Center is one view of your database fleet across projects. It covers Cloud SQL, AlloyDB, Spanner, Bigtable, Firestore and Memorystore, and shows:

- an **inventory** of every instance, with engine, version, location and labels;
- **health issues and recommendations**, such as no automated backups, an outdated minor version, a public IP address, high availability not configured, or deletion protection off;
- filters by project, engine, location and issue, so you can work through one problem across the fleet.

You can also **ask Gemini in Database Center** questions in natural language, such as "Which production instances have no backups?" or "Which instances are on an outdated version?", and get a filtered list back. Treat its answers as a starting point and check the instances it lists.

## RPO and RTO in plain words

- **RPO (recovery point objective)**: how much recent data you can afford to lose, measured in time. An RPO of zero means no committed write may be lost.
- **RTO (recovery time objective)**: how long the service may be unavailable before it is working again.

Lower RPO and RTO cost more, because they need synchronous replication or warm standby copies. Agree the numbers with the business first, then pick the option.

## Redundancy options by service

| Service | Multi-region option | What a regional outage looks like |
|---|---|---|
| Cloud Storage | **Dual-region** or **multi-region** buckets, replicated asynchronously (default RPO up to 12 hours); **turbo replication** for dual-region buckets gives an RPO of 15 minutes | Data stays readable from the other region |
| Spanner | **Multi-region instance configurations** (Enterprise Plus edition) with synchronous replication | Automatic; no data loss for committed writes |
| Firestore | **Multi-region locations** | Automatic, synchronous replication |
| Bigtable | **Replication** to clusters in other regions; app profiles route traffic | Multi-cluster routing fails over; replication is eventually consistent |
| Cloud SQL | **Cross-region read replicas**, promoted when needed | You promote the replica and point the app at it |
| AlloyDB | **Cross-region secondary clusters** | You promote the secondary cluster |
| BigQuery | **Multi-region** dataset locations such as US or EU, and **cross-region dataset replication** or managed disaster recovery (Enterprise Plus edition) for a planned failover | Depends on the option; check the documentation |

Two groups emerge. Spanner and Firestore multi-region replicate **synchronously and fail over for you**: RPO near zero and very short RTO. Dual-region and multi-region Cloud Storage stay readable from the other region automatically, but replicate **asynchronously**: default RPO up to 12 hours, 15 minutes with turbo replication. Cloud SQL, AlloyDB and Bigtable replicas are **asynchronous**: a few recent writes can be lost, and for Cloud SQL and AlloyDB someone (or an automation) must **promote** the copy.

```bash
gcloud sql instances create orders-dr --master-instance-name=orders \
  --region=europe-west1
gcloud sql instances promote-replica orders-dr
```

A plain promotion is **one way**: the old primary doesn't rejoin by itself, so you build a new replica afterwards. Cloud SQL Enterprise Plus instances can instead use a **DR replica** with **switchover** and **failover**, which brings the old primary back as a replica.

## Test it, don't just configure it

A replica you have never promoted is a hope, not a plan.

- Run **failover drills**: promote a replica in a test project, time it, and record the real RTO.
- **Restore backups** regularly into a new instance and check the data.
- Update **runbooks**: connection strings, DNS names, secrets and who approves the failover.
- After a drill, rebuild the original topology so you are protected again.

## Worked example

A retail company sets targets: orders, RPO near zero and RTO of minutes; the analytics warehouse, RPO of hours. Orders move to a Spanner multi-region configuration. The Cloud SQL catalogue database gets a cross-region read replica with a quarterly promotion drill. Product images go in a dual-region bucket with turbo replication. Database Center then shows any instance that later loses its backups or high availability.

## Try it

1. Open **Database Center** in the console and review the inventory and the health issues it lists.
2. Filter for instances with no automated backups, and open one recommendation.
3. Ask Gemini in Database Center: "Which instances have high availability turned off?"
4. Write down the RPO and RTO each service you use would give in a regional outage, using the table above.
5. Clean up: nothing to delete if you only viewed the dashboard.

## Exam tips

- "Survive a regional outage with no data loss and automatic failover" points to Spanner multi-region or Firestore multi-region.
- "Cloud SQL in another region for disaster recovery" points to a cross-region read replica that you promote.
- "Fleet-wide view of database health, backups and versions across projects" points to Database Center.
- Cloud Storage dual-region and multi-region replication is asynchronous; turbo replication on a dual-region bucket brings the RPO down to 15 minutes.
- Always test failover and restores; configuration alone doesn't prove recovery.

## Key terms

- **RPO**: the maximum acceptable data loss, measured in time.
- **RTO**: the maximum acceptable downtime.
- **Cross-region read replica**: an asynchronous copy in another region that can be promoted.
- **Turbo replication**: faster, time-bound replication for dual-region buckets.
- **Multi-region configuration**: a Spanner instance layout that replicates across regions.
