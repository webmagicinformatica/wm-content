# Designing highly available architectures: removing single points of failure

A web shop runs on one EC2 instance, one database and one NAT gateway in a single Availability Zone (AZ). It works until that zone has a problem. Each of those parts is a **single point of failure**: one component whose loss takes the whole workload down. Designing for availability means finding each one and removing it, tier by tier.

## High availability, fault tolerance and disaster recovery

| Goal | What users see | Typical design | Cost |
|---|---|---|---|
| High availability | A short interruption while the system recovers on its own | Multi-AZ database with automatic failover; Auto Scaling replacing instances | Moderate |
| Fault tolerance | No interruption | Duplicate capacity already running and sharing the load | Higher: spare capacity is paid for all the time |
| Disaster recovery | Recovery after a large event, such as losing a Region | Backup and restore, pilot light, warm standby, multi-site | Depends on the strategy |

## Every tier across at least two AZs

- **Load balancing**: an Application Load Balancer or Network Load Balancer with subnets in at least two AZs. The load balancer is itself spread across them.
- **Compute**: an Auto Scaling group spanning two or more AZs. Health checks (EC2 or the load balancer's) replace failed instances, and the load balancer stops routing to unhealthy targets.
- **Databases**: RDS Multi-AZ (a standby in another AZ with automatic failover) or Aurora with replicas in other AZs. DynamoDB and S3 store data across multiple AZs in a Region by default.
- **NAT gateways**: a **zonal** NAT gateway lives in one AZ: create one per AZ and route each private subnet to the gateway in its own AZ, or use a **regional NAT gateway** (since November 2025), which spans the VPC's AZs automatically. One shared zonal gateway is cheaper but is a single point of failure.
- **Other zonal resources**: EBS volumes and individual instances live in one AZ; EFS (Regional), S3 and DynamoDB do not.

## Stop one failure from spreading

**Loose coupling** keeps a failure in one tier from cascading. With an Amazon SQS queue between the web tier and the order processors, the web tier keeps accepting orders when processors fail; messages wait in the queue (up to 14 days) until processing recovers. Retries with exponential backoff and timeouts help in the same way.

## Static stability

A design is **statically stable** when it keeps working through a failure without needing to change anything, such as launching new instances. If losing an AZ means Auto Scaling must launch many instances at once, recovery depends on those launches succeeding during an incident. Instead, pre-provision enough capacity in the remaining AZs to carry the full load. For example, across three AZs, running 50% of peak capacity in each means any two AZs can carry 100%.

## Service quotas and throttling

Quotas (for example, the number of running instances of a type) apply per account and per Region. A standby Region often still has default quotas. Request increases in Service Quotas **before** you need them, or a failover may be throttled or fail to launch.

## Improving a legacy application you can't change

| Problem | Improvement without code changes |
|---|---|
| One server | Put it behind a load balancer in an Auto Scaling group with minimum 1, maximum 1, across two AZs; a failed instance is replaced in another AZ |
| One database | Move to RDS Multi-AZ |
| One Region | Route 53 failover routing with health checks to a standby copy in another Region |
| Slow, fragile startup | Bake a custom AMI so replacements start quickly |

There is still a short outage while the replacement launches, so this is high availability, not fault tolerance.

## Worked example

Before: one instance, one NAT gateway, a single-AZ RDS database. After:

1. An Application Load Balancer across AZ A and AZ B.
2. An Auto Scaling group across both AZs, sized so either AZ alone can carry peak load.
3. RDS Multi-AZ.
4. A NAT gateway in each AZ, with matching route tables.
5. An SQS queue between the web tier and order processing.
6. Instance and other quotas raised in the standby Region.

## Try it

1. In the VPC console, open **Route tables** for a VPC you use and check which NAT gateway each private subnet's default route points to.
2. In the EC2 console, open **Auto Scaling groups** and check which AZs each group spans.
3. In the RDS console, check the **Multi-AZ** column for your databases.
4. Note any single points of failure you find. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions that say "highly available" almost always need resources in at least two AZs; one AZ is never the answer.
- "A single NAT gateway" in a scenario is usually the single point of failure to fix with one NAT gateway per AZ.
- "Cannot modify the application" points to wrapping it: load balancer, Auto Scaling group with min 1 max 1, RDS Multi-AZ, Route 53 failover.
- "Decouple" or "prevent failures from affecting other components" points to SQS.
- Fault tolerance (no interruption) costs more than high availability (short recovery); choose by the stated requirement.

## Key terms

- **Single point of failure**: a component whose loss stops the whole workload.
- **High availability**: recovering quickly and automatically from failures.
- **Fault tolerance**: continuing with no interruption when a component fails.
- **Static stability**: staying up through a failure without needing new resources.
- **Loose coupling**: connecting components so a failure in one doesn't stop the others.
