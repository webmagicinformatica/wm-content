# Disaster recovery strategies: backup and restore, pilot light, warm standby and multi-site

High availability handles the loss of an instance or an Availability Zone. **Disaster recovery (DR)** handles larger events, such as losing a whole Region, data corruption or a ransomware attack. Two numbers decide how much DR you need, and the right strategy is the cheapest one that meets both.

## RPO and RTO

| Objective | Question it answers | What sets it |
|---|---|---|
| **Recovery point objective (RPO)** | How much data can we lose, measured in time? | How often data is copied: daily backups, hourly snapshots, continuous replication |
| **Recovery time objective (RTO)** | How long can we be down? | How much of the recovery environment is already running, and how automated recovery is |

An RPO of one hour means losing up to the last hour of changes is acceptable. An RTO of four hours means the workload must be serving again within four hours of the disaster.

## The four strategies

| Strategy | What runs in the recovery Region | Typical RPO and RTO | Cost |
|---|---|---|---|
| **Backup and restore** | Nothing but backups; everything is rebuilt from them | Hours | Lowest |
| **Pilot light** | Core data replicated live; application servers off or not yet created, started on demand | RPO minutes or less, RTO tens of minutes | Low |
| **Warm standby** | A complete, scaled-down copy running all the time; scaled up in a disaster | RPO seconds, RTO minutes | Higher |
| **Multi-site active-active** | Full capacity in two or more Regions, all serving users | Near zero | Highest |

The values are typical ranges, not guarantees: real RPO and RTO depend on your design and on practising recovery.

## Services behind each strategy

- **AWS Backup**: central backup plans with copies to another Region (and another account). The basis of backup and restore.
- **Infrastructure as code** (AWS CloudFormation, AWS CDK): rebuilds networks, servers and settings quickly and consistently. Without it, backup and restore takes much longer.
- **Amazon S3 replication**: Cross-Region Replication copies new objects to a bucket in another Region.
- **Amazon Aurora Global Database**: storage-level replication to secondary Regions, typically with under a second of lag; a secondary Region can be promoted to take writes. Fits pilot light and warm standby.
- **Amazon DynamoDB global tables**: multi-Region, multi-active tables; every Region accepts writes. Fits multi-site.
- **RDS cross-Region read replicas**: a replica you can promote in a disaster.
- **Amazon Route 53 failover routing** with health checks: sends users to the recovery Region when the primary fails.
- **AWS Elastic Disaster Recovery**: continuous block-level replication of servers (on premises, other clouds or AWS) into a low-cost staging area in AWS, with recovery instances launched on demand. AWS describes it as giving an RPO of seconds and an RTO of minutes.

## Worked example

| Workload | Requirement | Strategy |
|---|---|---|
| Internal reporting tool | RPO 24 hours, RTO 1 day | Backup and restore: AWS Backup copies to a second Region, CloudFormation to rebuild |
| Order system | RPO minutes, RTO under an hour | Pilot light: Aurora Global Database replicating, AMIs and templates ready, instances started on demand |
| Payment API | RPO seconds, RTO minutes | Warm standby: a small Auto Scaling group running in the second Region, scaled up during failover |
| Global consumer app | Near-zero RPO and RTO | Multi-site: DynamoDB global tables, full capacity in two Regions, Route 53 latency routing |

For each one, the chosen strategy is the cheapest that meets both numbers.

## Try it

1. In the Aurora console, choose a cluster and open **Actions**: note the option to add a Region (Global Database). Don't confirm.
2. In the S3 console, open a bucket's **Management** tab and look at **Replication rules**. Don't create one.
3. In the Route 53 console, start creating a record and look at the **Failover** routing policy, then cancel.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions give an RPO and RTO and ask for the MOST cost-effective strategy: pick the cheapest one that still meets both.
- "Hours of downtime acceptable, lowest cost" points to backup and restore.
- "Core database replicated, servers started only when needed" describes pilot light; "scaled-down but fully functional copy" describes warm standby.
- "Near-zero RPO and RTO" or "active-active in two Regions" points to multi-site, often with DynamoDB global tables or Aurora Global Database.
- "Replicate on-premises servers to AWS for recovery" points to AWS Elastic Disaster Recovery.

## Key terms

- **RPO**: the maximum acceptable data loss, measured in time.
- **RTO**: the maximum acceptable downtime.
- **Pilot light**: only the core (usually data) runs in the recovery Region.
- **Warm standby**: a scaled-down full copy runs in the recovery Region.
- **Active-active**: two or more Regions serve users at the same time.
