# Cutting database, storage and observability costs: Aurora I/O-Optimized, Database Savings Plans, gp3 and log retention

A finance team looks at the bill and finds that compute is no longer the biggest cost. Databases, EBS volumes, years of backups and log groups that never expire now add up to more. Most of them come down to one setting each, and none needs a redesign: a capacity mode, a commitment, a volume type, a lifecycle rule or a retention period.

## Databases

**Amazon DynamoDB**

- **On-demand** mode charges per request and suits new, spiky or unpredictable tables.
- **Provisioned** mode with **auto scaling** costs less for steady, predictable traffic. **Reserved capacity** gives a further discount on provisioned capacity for a 1- or 3-year term.

**Amazon RDS and Amazon Aurora**

- The rule of thumb: steady traffic gets a commitment, spiky traffic gets on-demand or serverless capacity.
- **Reserved Instances** discount steady instances in return for a 1- or 3-year term.
- **Aurora Serverless v2** scales capacity up and down in fine steps, which suits variable load and development databases.
- **Aurora I/O-Optimized** removes per-request I/O charges in exchange for higher instance and storage prices. AWS guidance is to consider it when I/O charges are more than about **25% of your Aurora spend**. Aurora Standard is cheaper when I/O is low.

**Database Savings Plans** (launched December 2025) let you commit to an hourly spend for **one year** across many database services: Aurora, RDS, DynamoDB, ElastiCache, DocumentDB, Neptune, Keyspaces, Timestream and AWS DMS, with Amazon OpenSearch Service and Neptune Analytics added in 2026 (newer instance generations only; check the current list). The commitment follows you if you change engine, instance type or Region, or move to serverless. Discounts differ by service and deployment type, reaching up to 35% for serverless; check the current pricing page. A Savings Plan does not stack with Reserved Instances or reserved capacity on the same usage: usage already covered by a reservation is not discounted twice.

| Commitment | Flexibility | Best for |
|---|---|---|
| RDS Reserved Instances / DynamoDB reserved capacity | One engine or table setup | Very stable, long-lived usage |
| Database Savings Plans | Across database services, engines and Regions | Estates that change or move to serverless |

## Block storage

- **gp3** lets you set IOPS and throughput separately from size, with a baseline of 3,000 IOPS and 125 MiB/s on every volume, and costs less per GB than **gp2**. You can change a gp2 volume to gp3 in place, without detaching it.
- **io2** (Block Express) is for sustained high IOPS and very low latency, such as large production databases. Don't use it where gp3 meets the need.
- Delete unattached volumes and old snapshots.

## Object and file storage

- **S3 Intelligent-Tiering** moves objects between access tiers automatically based on access, for a small monitoring charge per object. It suits data with unknown or changing access patterns.
- **S3 Lifecycle rules** move objects with known patterns to **S3 Glacier Instant Retrieval**, **Glacier Flexible Retrieval** or **Glacier Deep Archive**, and expire them. Watch the minimum storage durations of colder classes.
- **Amazon EFS lifecycle management** moves files that haven't been read for a set time to **Infrequent Access** and then **Archive**.

## Backups

- **AWS Backup** lifecycle rules move recovery points to **cold storage** for supported resources and delete them at the end of retention. Cold storage has a minimum stay of 90 days.
- **Amazon Data Lifecycle Manager** creates, copies and deletes **EBS snapshots** and EBS-backed AMIs on a schedule.
- **EBS Snapshots Archive** stores rarely needed snapshots at lower cost; restores take longer and there is a minimum archive period.

## Observability

- **Log retention**: new CloudWatch log groups keep data forever by default. Set a retention period on every group.
- **Infrequent Access log class**: a lower ingestion price for logs you rarely query, with fewer features; check the documentation for what it supports.
- **Filter before ingestion**: drop debug logs and noisy fields at the source.
- **Metrics from logs**: derive metrics with metric filters or the embedded metric format from logs you already send, rather than extra API calls; keep dimensions few, because each unique combination is a separate metric.
- **Trace sampling**: AWS X-Ray sampling rules record a share of requests, not all of them.

## Worked example

A SaaS company reviews five dials:

1. **Database**: Aurora I/O is 40% of its Aurora spend, so the cluster moves to I/O-Optimized; a Database Savings Plan covers the steady baseline.
2. **Block**: 300 gp2 volumes become gp3 in place.
3. **Object**: data lake buckets move to S3 Intelligent-Tiering; old exports go to Glacier Deep Archive.
4. **Backup**: monthly recovery points move to cold storage after 30 days and are deleted after 7 years.
5. **Logs**: every log group gets a 30-day retention, debug logs are dropped in production, and audit logs go to the Infrequent Access class.

## Try it

1. In AWS CloudShell, list log groups with their retention; `None` means the group never expires:
   `aws logs describe-log-groups --query 'logGroups[].[logGroupName,retentionInDays]' --output table`
2. Find gp2 volumes: `aws ec2 describe-volumes --filters Name=volume-type,Values=gp2 --query 'Volumes[].VolumeId'`
3. Create a test log group and set retention: `aws logs create-log-group --log-group-name /demo/retention` then `aws logs put-retention-policy --log-group-name /demo/retention --retention-in-days 7`.
4. Clean up: `aws logs delete-log-group --log-group-name /demo/retention`.

## Exam tips

- High Aurora I/O charges point to **Aurora I/O-Optimized**.
- Flexible commitment across database engines and Regions points to **Database Savings Plans**; it does not discount usage already covered by RIs.
- gp2 volumes with performance needs that don't match their size point to **gp3**.
- Unknown access patterns point to **S3 Intelligent-Tiering**; known patterns point to **lifecycle rules**.

## Key terms

- **Aurora I/O-Optimized:** an Aurora storage configuration with no per-request I/O charges.
- **Database Savings Plans:** a 1-year hourly spend commitment across database services.
- **gp3:** a general purpose SSD volume with IOPS and throughput set separately.
- **Log class:** a CloudWatch Logs setting (Standard or Infrequent Access) that sets price and features.
