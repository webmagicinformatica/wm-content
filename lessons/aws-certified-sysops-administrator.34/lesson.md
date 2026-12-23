# Final review: monitoring, remediation, performance and reliability (Domains 1 and 2)

Monitoring, remediation and performance (Domain 1) and reliability and business continuity (Domain 2) together make up 44 percent of the scored exam. Here is one board per area: the facts to recall instantly and the traps. Go back to the full topic for anything unfamiliar.

## CloudWatch metrics, agent and alarms

- EC2 sends CPU, network, disk I/O and status checks by default: every **5 minutes** (basic) or **1 minute** (detailed, charged).
- **Memory and disk space** use need the **CloudWatch agent** with an instance profile that has `CloudWatchAgentServerPolicy`. Its metrics land in the `CWAgent` namespace.
- High-resolution custom metrics go down to **1 second**. Retention: under 60 seconds for 3 hours, 1-minute data 15 days, 5-minute data 63 days, 1-hour data 15 months.
- Alarm states: **OK**, **ALARM**, **INSUFFICIENT_DATA**. "M out of N" datapoints to alarm reduces flapping.
- **Missing data** can be treated as missing, notBreaching, breaching or ignore. Wrong treatment causes false alarms or alarms that never fire.
- **Composite alarms** combine alarms with AND, OR and NOT and can suppress actions to cut noise.
- Alarm actions: SNS, EC2 actions (stop, terminate, reboot, **recover**), Auto Scaling policies, Systems Manager OpsItems and incidents.

## Logs, dashboards and notifications

- Log groups **never expire by default**: set retention.
- **Metric filter**: turn matching log lines into a metric and alarm on it. **Subscription filter**: stream log events to Lambda, Data Firehose or Kinesis.
- **Logs Insights** queries: `fields`, `filter`, `stats`, `sort`, `parse`.
- **Cross-account observability** links source accounts to a monitoring account; dashboards can show several Regions.
- An SNS email that never arrives: the subscription was never **confirmed**, the topic policy blocks the publisher, or an encrypted topic's KMS key policy blocks the service.

## Events and automation

- **EventBridge** rules match event patterns and send to targets; **input transformers** reshape the event; **dead-letter queues** and the `FailedInvocations` metric catch delivery failures. A rule that never fires usually has a pattern that does not match exactly.
- A **managed node** needs the SSM Agent, an instance profile (such as `AmazonSSMManagedInstanceCore`) or Default Host Management Configuration, and a route to the Systems Manager endpoints (internet, NAT or VPC endpoints).
- **Run Command** for one-off commands across tagged instances, with rate control and error thresholds; **Automation runbooks** for multi-step fixes with approvals; **Patch Manager** with patch baselines and **maintenance windows**; **State Manager** to keep configuration.
- **AWS Config** rules with automatic remediation through Automation runbooks.
- AWS DevOps Agent investigates incidents and suggests mitigations; people approve changes.

## Performance

| Resource | Remember |
|---|---|
| EC2 | Burstable T instances use CPU credits; Compute Optimizer needs the agent for memory recommendations; placement groups: **cluster** (low latency), **spread** (separate hardware), **partition** (large distributed systems) |
| EBS | **gp3**: baseline 3,000 IOPS and 125 MB/s, tuned separately; **gp2**: IOPS tied to size, burst credits (`BurstBalance`); io2 Block Express for sustained IOPS; Elastic Volumes changes type and size in place, then waits before the next change |
| S3 | Multipart upload (recommended over 100 MB) and a lifecycle rule to abort incomplete uploads; Transfer Acceleration for long distances; DataSync to move data in; lifecycle transitions to cheaper classes |
| Shared storage | EFS for Linux NFS; FSx for Windows File Server for SMB and Active Directory; FSx for Lustre for HPC; FSx for NetApp ONTAP for multi-protocol; S3 Files to mount S3 data as a file system |
| RDS | Performance Insights and Database Insights show load by wait and SQL; Enhanced Monitoring for OS metrics; **RDS Proxy** pools many short connections, such as from Lambda |

## Scaling and high availability

- Auto Scaling policies: **target tracking** (keep a metric at a value), **step**, **scheduled** and **predictive**. Use **ELB health checks** so instances failing the load balancer check are replaced.
- **Lifecycle hooks** pause instances while they start or stop; **instance refresh** rolls out a new launch template.
- **ALB** for HTTP rules by path and host; **NLB** for TCP and UDP, static IPs and very high throughput.
- **502**: the target sent a bad response; **503**: no healthy or registered targets; **504**: the target did not answer in time. `HTTPCode_ELB_5XX` versus `HTTPCode_Target_5XX` says who failed.
- Caching: **lazy loading** fills the cache on misses (data can be stale); **write-through** updates it on every write. **DAX** caches DynamoDB; ElastiCache (Valkey, Redis OSS, Memcached) caches anything.
- **Read replicas** scale reads; **Multi-AZ** gives automatic failover. DynamoDB throttling: switch to on-demand or raise provisioned capacity, and fix hot partition keys.
- **Zonal shift** in Application Recovery Controller moves load balancer traffic away from an impaired Availability Zone.

## Backup, restore and disaster recovery

- **AWS Backup** plans assign resources **by tag**, copy to other Regions or accounts, and **Vault Lock** prevents deletion.
- **RTO**: how long recovery may take. **RPO**: how much data you can lose.
- RDS automated backups allow **point-in-time restore** to a **new** instance, with retention up to 35 days. DynamoDB point-in-time recovery restores to a **new table**. Update endpoints afterwards.
- Sharing an **encrypted** snapshot needs a customer managed KMS key shared with the other account.
- S3 **versioning**: remove the **delete marker** to restore an object. **Replication** needs versioning on both buckets and an IAM role.
- DR strategies from cheapest and slowest: **backup and restore**, **pilot light** (core data replicated, servers off), **warm standby** (a scaled-down copy running), **multi-site active/active**.

## The traps

- Detailed monitoring never adds memory metrics.
- Missing data treatment explains alarms that flap or never fire.
- gp2 slows down when burst credits run out; gp3 does not depend on credits.
- Multi-AZ is for availability, read replicas for read scale.
- Restores create new resources with new endpoints.

## Try it

1. Without looking, write the four DR strategies in order of cost and the three alarm states.
2. Explain 502, 503 and 504 to yourself in one sentence each.
3. Nothing to clean up.

## Exam tips

- Memory and disk on EC2: CloudWatch agent.
- Noisy alarms: composite alarms; false alarms: check missing data treatment.
- gp2 credits gone: move to gp3 in place.
- RDS point-in-time restore and DynamoDB PITR create new resources.
- Choose the DR strategy from RTO, RPO and budget.

## Key terms

- **Composite alarm**: an alarm built from the states of other alarms.
- **Managed node**: a machine Systems Manager can manage.
- **Lifecycle hook**: a pause in an Auto Scaling launch or termination.
- **RPO and RTO**: acceptable data loss and recovery time.
- **Pilot light**: a DR strategy with data replicated and minimal servers ready to start.
