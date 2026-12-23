# Disaster recovery strategies: backup and restore, pilot light, warm standby and active/active

Multi-AZ designs survive the loss of a data centre. **Disaster recovery (DR)** plans for something bigger: a whole Region unavailable, a corrupted dataset, or an account compromised. AWS describes four strategies. They differ in **how much runs in the recovery Region before the disaster**, which sets the RTO, the RPO and the cost.

## The four strategies

| Strategy | What runs in the recovery Region beforehand | Typical RPO | Typical RTO | Cost |
|---|---|---|---|---|
| **Backup and restore** | nothing but backups (copied snapshots, AMIs, templates) | hours | hours to a day | lowest |
| **Pilot light** | live **data** (replicated database, S3 replication); compute switched off or not created | seconds to minutes | tens of minutes | low |
| **Warm standby** | a **scaled-down but working** copy of the whole stack, taking little or no traffic | seconds to minutes | minutes | medium |
| **Multi-site active/active** | a **full-size** copy serving production traffic | near zero | near zero | highest |

The numbers are typical, not fixed: a well-automated backup and restore can be faster than a neglected pilot light.

### Backup and restore

Copy backups to the recovery Region (AWS Backup cross-Region copies, EBS snapshot copies, S3 replication), and keep **infrastructure as code** so you can rebuild the stack there. In a disaster you deploy the templates, restore the data and switch DNS. Cheap, slow, and only works if the templates and restores are tested.

### Pilot light

Keep the parts that are slowest to rebuild, the **data**, running and replicated: an Aurora Global Database secondary, a cross-Region RDS read replica, DynamoDB global tables, S3 replication. Application servers exist only as AMIs, launch templates and an Auto Scaling group set to zero. In a disaster you **promote** the database, scale compute up and switch traffic.

### Warm standby

Run a **complete but smaller** copy: the database replica plus a small Auto Scaling group and load balancer that can serve requests. It can be tested at any time. In a disaster you **scale it out** to full size, promote the database and switch traffic.

### Multi-site active/active

Run full production in two or more Regions at once, with traffic split by Route 53 (latency, weighted or geolocation routing) and data replicated both ways (DynamoDB global tables, Aurora Global Database with write forwarding, or an application designed for it). A Region failure just means its share of traffic moves. It's the most expensive and the most complex to keep consistent.

## Moving data between Regions

| Data | Cross-Region option |
|---|---|
| S3 objects | Cross-Region Replication (with RTC for a 15-minute target) |
| Aurora | Aurora Global Database (typically under a second of lag; managed failover or switchover) |
| RDS | cross-Region read replicas; cross-Region automated backup replication |
| DynamoDB | global tables |
| EBS, EC2 | snapshot and AMI copies; AWS Elastic Disaster Recovery |
| Everything AWS Backup supports | cross-Region copy rules |

## AWS Elastic Disaster Recovery

AWS Elastic Disaster Recovery (AWS DRS) replicates **servers** (on premises, in another cloud, or EC2 in another Region) continuously at block level into a low-cost **staging area** in the recovery Region. When needed, it **launches recovery instances** in minutes, with an RPO of seconds. You can run **drills** without affecting replication, and **fail back** when the source is repaired. It suits lift-and-shift applications you can't easily redesign.

## Switching traffic

- **Route 53 failover routing**: a primary record with a **health check**, and a secondary record used when the health check fails.
- **Application Recovery Controller routing control**: on/off switches for Regions with a highly available data plane, plus **readiness checks** that confirm the standby is scaled and configured to take the load.
- Keep DNS TTLs short on records you plan to fail over.

## Runbooks and testing

- A **runbook** lists every step: who declares the disaster, how to promote the database, scale compute, switch DNS, and verify. Automate the steps with Systems Manager Automation where you can.
- **Failback** is a separate plan: getting back to the primary Region without losing the data written during the disaster.
- **Test regularly**: game days, AWS DRS drills, Aurora Global Database switchovers, and AWS Fault Injection Service experiments. An untested plan's real RTO is unknown.

## Choosing from a question

1. Read the **RTO** and **RPO** and the budget.
2. Hours are acceptable and cost matters most: **backup and restore**.
3. Data loss must be minimal but tens of minutes of downtime is fine, at low cost: **pilot light**.
4. Only minutes of downtime: **warm standby**.
5. No downtime and no data loss: **multi-site active/active**.

## Try it

1. Write the RTO and RPO for an application you know. Which strategy is the cheapest that meets them?
2. In **Route 53**, look at how a failover record pair and a health check are set up.
3. In **AWS Elastic Disaster Recovery**, read the getting started steps for adding a source server.

## Exam tips

- Data live, compute off: pilot light. Smaller but working copy: warm standby.
- Lowest cost, hours to recover: backup and restore.
- Near-zero RTO and RPO: active/active.
- Continuous server replication with launch in minutes: AWS Elastic Disaster Recovery.
- DNS failover on health: Route 53 failover routing.

## Key terms

- **Recovery Region**: the Region you fail over to.
- **Failover** and **failback**: moving to the recovery Region and back.
- **Staging area**: AWS DRS's low-cost replication servers and volumes.
- **Game day**: a planned rehearsal of a failure.
