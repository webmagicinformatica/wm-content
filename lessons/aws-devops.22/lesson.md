# Disaster recovery strategies: backup and restore, pilot light, warm standby and multi-site

The business asks a simple question: "If our main Region goes down, how long until customers can order again, and how many orders could we lose?" You could answer "almost zero" to both, but that means running everything twice, at full size. Most workloads do not need that. Disaster recovery on AWS is a choice along a scale, from cheap and slow to expensive and instant, and the business's answers decide where you sit on it.

## RTO and RPO

- **Recovery time objective (RTO)**: how long the workload may be unavailable after a disaster before it must be working again.
- **Recovery point objective (RPO)**: how much data, measured in time, the business accepts losing. An RPO of one hour means losing up to the last hour of changes is acceptable.

Both are set by the business, not by engineers, because they trade cost against the impact of an outage. The lower each target, the more the recovery Region must already be running, and the more it costs.

## The four strategies

| Strategy | What runs in the recovery Region | Typical RTO | Typical RPO | Cost |
|---|---|---|---|---|
| Backup and restore | Backups only | Hours | Hours (time since last backup) | Lowest |
| Pilot light | Replicated data; core infrastructure off or minimal | Tens of minutes | Minutes or less | Low |
| Warm standby | A smaller, working copy of the full stack | Minutes | Seconds to minutes | Medium |
| Multi-site active-active | Full capacity, serving traffic | Near zero | Near zero | Highest |

These ranges are typical, not guarantees; your own numbers come from testing.

### Backup and restore

You copy backups to another Region, and ideally another account, so a problem in one account cannot delete them. Nothing else runs there. After a disaster, you rebuild the infrastructure from infrastructure as code (CloudFormation, AWS CDK or Terraform) and restore the data. It is the cheapest option, and recovery takes hours.

### Pilot light

Think of the pilot light in a gas boiler: almost nothing is burning, but the heating comes on fast when you turn it up. The data is replicated continuously to the recovery Region, and the core pieces exist but are switched off or at minimum size: for example, an Auto Scaling group set to zero instances and a launch template ready to go. On failover, you turn things on and scale up. Recovery takes tens of minutes.

### Warm standby

A complete copy of the stack runs in the recovery Region, at reduced size, and handles little or no production traffic. Because it already works, you can test it at any time. On failover, you scale it up to full size and move traffic to it. Recovery takes minutes.

### Multi-site active-active

Two or more Regions run at full capacity and serve users at the same time. If one fails, the others carry the load, so RTO and RPO approach zero. It costs the most, and the application must handle data written in several Regions.

## The data mechanisms behind each strategy

- **AWS Backup**: backup plans with copies to another Region and account, the basis of backup and restore.
- **Amazon S3 Cross-Region Replication**: continuous copies of objects.
- **Amazon Aurora Global Database**: a secondary Region typically under a second behind, for pilot light and warm standby.
- **Amazon DynamoDB global tables**: multi-active replication for multi-site designs.
- **AWS Elastic Disaster Recovery**: continuous block-level replication of servers into a low-cost staging area, with recovery instances launched only when needed. It suits servers you cannot easily rebuild from code, and gives pilot light style recovery.

## Matching scenario wording to a strategy

- "RPO of one hour, RTO of 24 hours, lowest cost": **backup and restore** with hourly backups copied to another Region.
- "Data must be current; recovery in under an hour; minimise cost": **pilot light**.
- "RTO of minutes; some extra cost is acceptable": **warm standby**.
- "No downtime and no data loss, regardless of cost": **multi-site active-active**.

## A worked example

An order system has an RTO of 30 minutes and an RPO of 1 minute. Backup and restore is too slow. The team chooses pilot light: an Aurora Global Database secondary in the recovery Region, S3 replication for documents, the application's CloudFormation stack deployed with its Auto Scaling group at zero, and a runbook that promotes the database, scales the group up and changes Route 53. They run the runbook in a drill every quarter and record the real recovery time.

## Try it

1. In the AWS Backup console, create a backup vault named `lab-dr-vault` in a second Region.
2. In your main Region, create a backup plan with a daily rule and a **copy to destination** pointing at `lab-dr-vault`.
3. Assign one small test resource, such as a DynamoDB table, to the plan.
4. Clean up: delete the plan, delete any recovery points in both vaults, then delete the vaults and the test table.

## Exam tips

- Read the RTO, RPO and cost words first; "lowest cost" with an RTO of hours is **backup and restore**.
- **Pilot light** keeps data live and compute off; **warm standby** keeps a smaller working stack running.
- Near-zero RTO and RPO is **multi-site active-active**.
- Servers that cannot be rebuilt from code: **AWS Elastic Disaster Recovery**.
- Backups copied to **another Region and another account** protect against both Regional and account-level problems.

## Key terms

- **RTO**: the maximum acceptable time to restore service.
- **RPO**: the maximum acceptable data loss, measured in time.
- **Pilot light**: replicated data with minimal, switched-off core infrastructure.
- **Warm standby**: a scaled-down but fully working copy of the stack.
