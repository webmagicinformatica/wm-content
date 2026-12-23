# Using multiple Availability Zones and Regions: resilience, disaster recovery, latency and data sovereignty

A payments company runs everything in one data centre. One evening a power fault takes the building offline, and so does the business. On AWS the same company can spread its systems across **Availability Zones** in a Region, and, when it needs to, across **Regions**. Knowing when each is worth it is a core cloud skill.

## Availability Zones: high availability inside a Region

An AWS **Region** is a separate geographic area. Each Region contains several **Availability Zones (AZs)**. Each AZ is one or more data centres with **independent power, cooling and networking**, physically separated from the other AZs by a meaningful distance, yet connected to them by fast, low-latency private links.

Because AZs **don't share single points of failure**, a problem in one (a power cut, a flood, a network fault) shouldn't take down another. That makes multi-AZ design the standard way to get **high availability**:

- Run application instances in two or more AZs behind **Elastic Load Balancing**; the load balancer sends traffic only to healthy instances.
- Use **Amazon RDS Multi-AZ**, which keeps a standby database in another AZ and fails over automatically.
- Many services are multi-AZ for you: **Amazon S3**, **Amazon DynamoDB**, **Amazon SQS** and **AWS Lambda** spread across AZs in a Region without extra work.

## When to use more than one Region

Multiple AZs protect against the loss of a data centre. Some needs go further:

| Reason | What it means | Example |
|---|---|---|
| **Disaster recovery and business continuity** | Keep a copy of systems and data in another Region in case a whole Region has a serious problem | A bank keeps a standby environment in a second Region |
| **Low latency for users far away** | Serve users from infrastructure closer to them | A game serves players in Asia from an Asian Region and in Europe from a European Region |
| **Data sovereignty and residency** | Laws or contracts require data to be stored or processed in a particular country | Customer data for one country stays in a Region inside it |

Multi-Region costs more: data transfer between Regions is charged, there is more to run, and data must be kept in sync.

## Services that help across Regions

- **Amazon S3 Cross-Region Replication** copies objects to a bucket in another Region.
- **Amazon DynamoDB global tables** keep a table replicated across Regions.
- **Amazon Route 53** failover routing sends users to a healthy Region.
- **AWS Elastic Disaster Recovery** replicates servers so they can be launched in another Region quickly.
- **AWS Backup** copies backups to another Region.

## Edge locations: lower latency without a full copy

**Edge locations** are sites in many more cities than there are Regions.

- **Amazon CloudFront** caches content at edge locations, close to users.
- **AWS Global Accelerator** gives your application static IP addresses and brings users onto the AWS global network at the nearest edge location, then routes them to the best healthy endpoint.

Both reduce latency without running a full copy of your application in every Region.

## Worked example

The payments company:

1. Runs its application in **three AZs** in its home Region, behind a load balancer, with **RDS Multi-AZ**. A single data centre failure is now a non-event.
2. Keeps a **disaster recovery** copy in a second Region with **AWS Elastic Disaster Recovery** and cross-Region backups, and **Route 53** failover.
3. Keeps each country's customer data in a Region inside that country where the law requires it.

## Try it

1. In the console, open **EC2** and choose a Region; on the EC2 dashboard, find the list of Availability Zones in that Region.
2. Switch to another Region and compare. Nothing to clean up.

## Exam tips

- "Survive the failure of a data centre" points to **multiple Availability Zones**.
- AZs are isolated: they **don't share single points of failure**.
- Reasons for **multiple Regions**: disaster recovery, business continuity, low latency for distant users, data sovereignty.
- **Edge locations** are used by CloudFront, Route 53 and Global Accelerator to reduce latency.

## Key terms

- **Availability Zone**: one or more isolated data centres in a Region.
- **Disaster recovery (DR)**: restoring service after a major failure, often in another Region.
- **Data sovereignty**: data being subject to the laws of the country where it is stored.
- **Edge location**: a site close to users that caches content or accepts traffic onto the AWS network.
