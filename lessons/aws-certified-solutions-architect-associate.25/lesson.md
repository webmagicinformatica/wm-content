# Cost-optimized storage and databases

Storage cost grows quietly: data that was hot once stays in the most expensive class, failed uploads and old versions pile up, volumes outlive their instances, and databases run when nobody uses them. Each AWS storage and database service has a setting that fixes this, usually automatically.

## Amazon S3

| Technique | What it does |
|---|---|
| **Lifecycle rules** | Transition objects to colder classes after a number of days (for example Standard-IA after 30, a Glacier class after 90) and **expire** them at the end of retention |
| **S3 Intelligent-Tiering** | Moves each object between access tiers based on its own access; a small per-object monitoring charge, no retrieval fees. Best when patterns are unknown or change |
| **Abort incomplete multipart uploads** | A lifecycle action that removes parts of failed uploads after a set number of days; those parts are charged but not listed as objects |
| **Expire noncurrent versions** | With versioning on, delete old versions after a set time or keep only a few |
| **S3 Storage Lens** | Shows where storage and waste are across buckets and accounts |

Mind the minimum storage durations and per-request transition charges of colder classes: moving many tiny objects can cost more than it saves.

## Amazon EBS

- **gp3 instead of gp2**: gp3 has a lower price per GB and a baseline of 3,000 IOPS and 125 MiB/s regardless of size; extra IOPS and throughput are bought separately. gp2 ties performance to size, so teams often over-provision capacity. Change the type in place with Elastic Volumes, with no downtime.
- **Unattached volumes** are still charged. Snapshot them if needed, then delete.
- **Snapshots**: automate creation and deletion with **Amazon Data Lifecycle Manager** or **AWS Backup**. Snapshots are incremental, but old ones still add up.
- **EBS Snapshots Archive**: lower-cost storage for snapshots kept long term; a minimum archive period applies and restores take longer (hours, not minutes); check the documentation.
- Right-size volumes and consider **st1** or **sc1** HDD for large sequential or cold data.

## Amazon EFS

- **Lifecycle management** moves files not accessed for a set period from **Standard** to **Infrequent Access (IA)** and then to **Archive**, each cheaper to store and charged per access.
- Optionally move a file back to Standard on first access.
- **One Zone** storage classes cost less when Multi-AZ resilience isn't needed (for example development).

## Databases

| Need | Cost-effective choice |
|---|---|
| Unpredictable, spiky or low DynamoDB traffic | **On-demand** capacity (pay per request) |
| Steady, predictable DynamoDB traffic | **Provisioned** capacity with **auto scaling**; reserved capacity for long-term base |
| Rarely read DynamoDB data | **Standard-IA table class** |
| Variable relational load | **Aurora Serverless v2**, which scales capacity with demand |
| Relational instances running all year | **Reserved DB instances** |
| Development databases | Stop when unused (RDS starts a stopped instance again after 7 days, so schedule it) |

- **Caching** with ElastiCache (or DAX for DynamoDB) reduces database load, which can allow a smaller instance or fewer read capacity units.
- **Read replicas** add a full instance each: add them when metrics show read pressure, not by default.

## Backup retention and frequency

Match snapshot frequency and retention to the real **RPO** and compliance needs. Hourly snapshots kept for a year cost far more than daily snapshots kept for 35 days and may protect nothing extra. Use AWS Backup lifecycle rules to move long-term backups to cold storage where supported.

## Worked example

1. Lifecycle rule on the logs bucket: Standard-IA at 30 days, Glacier Flexible Retrieval at 90, expire at 7 years; abort incomplete uploads after 7 days; expire noncurrent versions after 30 days.
2. All gp2 volumes changed to gp3 in place; 12 unattached volumes snapshotted and deleted.
3. EFS lifecycle: IA after 30 days, Archive after 90.
4. The development Aurora cluster moves to Aurora Serverless v2; the production RDS instance gets a reserved DB instance after right-sizing.
5. Backups: daily, kept 35 days, monthly kept 1 year in cold storage.

## Try it

1. In the S3 console, open a bucket's **Management** tab and choose **Create lifecycle rule**. Look at the transition, expiration and incomplete multipart upload options. Cancel.
2. In the EC2 console, open **Volumes**, filter by **Volume state = available** (unattached), and check the **Type** column for gp2.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- SAA-C03 questions about "data accessed frequently at first, then rarely" point to lifecycle rules; "unknown or changing access patterns" points to S3 Intelligent-Tiering.
- "Reduce EBS cost without downtime" points to gp2 to gp3 with Elastic Volumes.
- "Unpredictable DynamoDB traffic" points to on-demand; "steady and predictable" points to provisioned with auto scaling.
- "Intermittent relational workload" points to Aurora Serverless v2.
- Backup retention beyond what the RPO and compliance require is waste.

## Key terms

- **Lifecycle rule**: an S3 or EFS policy that moves or deletes data over time.
- **Noncurrent version**: an older version of an object in a versioned bucket.
- **Multipart upload**: uploading an object in parts.
- **Capacity mode**: how DynamoDB charges for reads and writes.
- **Elastic Volumes**: changing an EBS volume's type or size in place.
