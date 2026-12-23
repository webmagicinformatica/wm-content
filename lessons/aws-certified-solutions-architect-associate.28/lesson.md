# Review: high-performing and cost-optimized architecture scenarios

High-performing and cost-optimized designs make up 24% and 20% of SAA-C03's scored content. Their questions describe a workload's access pattern, load shape and constraints, then ask for the best-performing or MOST cost-effective option. Matching those details to a short list of patterns gets you most of the way.

## Patterns that repeat

**Storage by access pattern**

| Need | Choice |
|---|---|
| Block storage for one instance | Amazon EBS (gp3 by default; io2 for high IOPS) |
| Shared file system for Linux, across AZs | Amazon EFS |
| Windows SMB shares | Amazon FSx for Windows File Server |
| High-performance computing file system | Amazon FSx for Lustre |
| Objects at any scale, static content, data lake | Amazon S3 |

**Compute by run time and load shape**

- Short, event-driven, spiky: **AWS Lambda** (15-minute maximum).
- Packaged services without managing servers: **ECS or EKS on AWS Fargate**.
- Long-running batch: **AWS Batch**; full control or steady high use: **EC2** with Auto Scaling.

**Databases by data model**

- Relational: RDS or Aurora; key-value at scale: DynamoDB; graph: Neptune; warehouse: Redshift.
- Repeated reads: **ElastiCache** (or **DAX** for DynamoDB); read scaling: read replicas.

**Network and edge**

- **CloudFront**: caches HTTP content at the edge.
- **Global Accelerator**: static anycast IPs, TCP and UDP over the AWS network, fast Regional failover.
- **VPC endpoints**: private, cheaper access to AWS services; **Transit Gateway**: many VPCs.

**Cost levers**

- Purchase options: Savings Plans for steady use, Spot for interruptible work, On-Demand for peaks.
- Storage classes and lifecycle rules.
- Data transfer paths: endpoints instead of NAT, CloudFront for data out, same-AZ placement for chatty components.

## Five worked scenarios

**1. Linux instances in three AZs must share the same files.**

- Key words: *shared*, *Linux*, *several AZs*.
- Answer: **Amazon EFS**.
- EBS: one AZ; Multi-Attach works only within one AZ for certain io1/io2 volumes.
- S3: object storage through an API, not a mountable file system for the application.
- FSx for Windows File Server: SMB for Windows clients.

**2. A thumbnail for each S3 upload, within seconds, unpredictable volume, least overhead.**

- Key words: *each upload*, *seconds*, *unpredictable*, *least operational overhead*.
- Answer: **AWS Lambda** triggered by S3 event notifications.
- EC2 Auto Scaling group: works, but pays for idle capacity and needs patching.
- AWS Batch: designed for long-running jobs.

**3. RDS for MySQL is read-heavy with the same queries repeated; pages are slow.**

- Key words: *read-heavy*, *same queries*, *latency*.
- Answer: **Amazon ElastiCache** in front of the database.
- Multi-AZ: availability only; the standby serves no reads (for a Multi-AZ DB instance).
- Larger instance: more cost, same repeated work. Read replicas would help, but caching fits identical repeated queries best.

**4. A UDP game, global players, fixed IP addresses, fast Regional failover.**

- Key words: *UDP*, *static IP*, *fast failover*.
- Answer: **AWS Global Accelerator**.
- CloudFront: caches HTTP content; doesn't fit UDP game traffic.
- Route 53 failover alone: depends on DNS, and resolvers cache answers until the TTL expires.

**5. Records kept ten years, almost never read, retrieval within 12 hours acceptable. MOST cost-effective?**

- Key words: *rarely accessed*, *12 hours*.
- Answer: **S3 Glacier Deep Archive** (standard retrieval within 12 hours).
- Glacier Instant Retrieval: millisecond access you would pay for and not use.
- S3 Standard-IA: far higher storage price for data this cold.

## How to work a question

1. Find the deciding phrase: *lowest latency*, *MOST cost-effective*, *LEAST operational overhead*.
2. Note the access pattern, run time, protocol and data model.
3. Cross out options that break a requirement or solve a different problem.
4. Prefer managed and serverless options when overhead matters; prefer commitments and colder classes when cost matters.

## Try it

1. Write the five scenarios above on cards with only the key words; a day later, answer them from the key words alone.
2. For each, name the most tempting distractor and the requirement it breaks.
3. Nothing is created in AWS, so there is nothing to clean up.

## Exam tips

- SAA-C03 questions about "shared file storage for Linux across AZs" point to EFS; "Windows" points to FSx for Windows File Server.
- "Unpredictable, event-driven, least overhead" points to Lambda.
- "Repeated identical reads" points to ElastiCache; "read scaling" also allows read replicas.
- "UDP", "static IP addresses" or "non-HTTP" points to Global Accelerator, not CloudFront.
- "Rarely accessed, hours to retrieve, lowest cost" points to Glacier Deep Archive; "steady use, flexibility across families and Regions" points to Compute Savings Plans.

## Key terms

- **Access pattern**: how often and how data is read and written.
- **Load shape**: how demand varies over time (steady, spiky, idle).
- **Anycast IP**: one address announced from many locations.
- **Retrieval time**: how long a cold storage class takes to return data.
- **Compute Savings Plan**: a flexible commitment across instance families, Regions, Fargate and Lambda.
