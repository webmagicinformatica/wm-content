# Multi-Region designs: Route 53 failover, DynamoDB global tables, Aurora Global Database, S3 replication and CloudFront origin failover

Your application already runs across three Availability Zones, and it survived the last zone problem without anyone noticing. Then a question arrives: what happens if the whole Region has a serious problem, or your customers in another continent complain that every page is slow? A Multi-AZ design cannot answer either. That is when you look at running in more than one AWS Region.

## Why go multi-Region, and what it costs

There are three common reasons:

- **Disaster recovery**: keep the workload available, or recoverable, if a Region is impaired.
- **Latency**: serve users from a Region close to them.
- **Data residency**: keep some customers' data in a particular geography.

The price is real. You pay for resources in a second Region and for data transfer between Regions, and you take on harder problems: replicating data, handling conflicts, deploying everything twice and testing failover. Choose multi-Region because a requirement needs it, not by default.

A multi-Region design has three layers: data, routing and compute.

## The data layer

- **Amazon DynamoDB global tables** replicate a table to the Regions you choose. Every replica takes reads and writes (multi-active). With the default eventual consistency, replication is asynchronous and conflicting writes to the same item are resolved with **last writer wins**. Global tables also offer a **multi-Region strong consistency** option for applications that must always read the latest write; check the documentation for its Region requirements.
- **Amazon Aurora Global Database** has one primary Region with the only writer and up to several read-only secondary Regions. Storage-level replication typically keeps secondaries under a second behind. A **switchover** is a planned move of the writer with no data loss; a **failover** is the unplanned version after an outage, and may lose the most recent writes.
- **Amazon RDS cross-Region read replicas** copy a database asynchronously to another Region, where you can promote a replica to a standalone database.
- **Amazon S3 Cross-Region Replication** copies new objects to a bucket in another Region. **S3 Replication Time Control** adds a predictable replication time backed by an SLA, plus metrics and notifications.

## The routing layer

- **Amazon Route 53** routing policies decide which Region answers:
  - **failover**: send everyone to the primary unless its health check fails;
  - **latency**: send each user to the Region with the lowest latency for them;
  - **geolocation**: route by the user's location, useful for data residency;
  - **weighted**: split traffic by percentage.
  Attach health checks so that unhealthy Regions stop receiving traffic.
- **Amazon CloudFront origin groups** pair a primary and a secondary origin. If the primary returns chosen error codes or cannot be reached, CloudFront retries the request against the secondary.
- **AWS Global Accelerator** gives you static anycast IP addresses at the AWS edge and sends traffic to healthy endpoints in the nearest Region, without waiting for DNS caches to expire.

## The compute layer

Deploy the **same infrastructure as code** to every Region, with CloudFormation StackSets or a pipeline with one stage per Region. Copy AMIs and container images to each Region (for example with Amazon ECR replication), and replicate secrets with **AWS Secrets Manager** replica secrets so each Region reads them locally.

## Active-passive or active-active

| | Active-passive | Active-active |
|---|---|---|
| Who takes writes | Only the primary Region | Every Region |
| Conflicts | None in normal running | Must be designed for |
| Typical data | Aurora Global Database | DynamoDB global tables |
| Users during failover | A short interruption while traffic moves | Users of the failed Region move to others |

## Testing a Regional failover

A failover you have never tested is a guess. A simple drill: run an Aurora **switchover** to the second Region, make the primary's Route 53 health check fail (for example by pointing it at a path that returns an error), confirm that DNS now answers with the second Region, and run checks against the application there.

**Amazon Application Recovery Controller (ARC)** adds readiness checks and routing controls for planned and controlled Regional failover; it is covered with recovery.

## A worked example

An online store runs in two Regions. Shopping carts live in a DynamoDB global table, so both Regions read and write them. Orders live in an Aurora Global Database with the writer in the primary Region. Product images replicate with S3 Cross-Region Replication, and CloudFront uses an origin group with both buckets. Route 53 failover records point at the primary's load balancer, with a health check, and at the secondary as the backup.

## Try it

1. In the DynamoDB console, create a table named `lab-global` with a partition key `pk` (on-demand capacity).
2. On the **Global tables** tab, choose **Create replica** and pick a second Region.
3. Add an item in the first Region and open the table in the second Region to see it.
4. Clean up: delete the replica, then delete the table.

## Exam tips

- Multi-active writes in several Regions point to **DynamoDB global tables**; one writer with low-lag readers points to **Aurora Global Database**.
- Planned Regional moves with no data loss: Aurora **switchover**; unplanned: **failover**.
- Predictable S3 replication time: **S3 Replication Time Control**.
- Static IP addresses and fast failover without DNS caching: **AWS Global Accelerator**; origin failover for a CDN: **CloudFront origin groups**.

## Key terms

- **Global table**: a DynamoDB table replicated across Regions, writable in each.
- **Switchover**: a planned, lossless move of the Aurora writer to another Region.
- **Origin group**: a primary and secondary CloudFront origin used for failover.
- **Anycast IP**: one IP address announced from many edge locations.
