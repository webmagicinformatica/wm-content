# Resilience from business requirements: SLAs, single points of failure and Multi-AZ by design

Your product manager says the checkout service must be "always up". Your web server runs on one Amazon EC2 instance in one Availability Zone, and the database sits next to it in the same zone. Nothing is wrong today, but a single failed host or a zone problem would take checkout down. Resilience starts with turning "always up" into a number, then finding every place where one failure stops the whole workload.

## From business words to numbers

- An **SLA** (service level agreement) is a promise to customers, usually with credits if it is missed.
- An **SLO** (service level objective) is the internal target you design and alert against, set a little tighter than the SLA.
- **Availability** is the share of time the workload works. The numbers grow strict quickly:

| Availability | Downtime allowed per year (approx.) |
|---|---|
| 99.9% | about 8.8 hours |
| 99.99% | about 53 minutes |
| 99.999% | about 5 minutes |

Two rules of availability maths matter in design:

- **Serial dependencies multiply.** If a request needs a load balancer, a web tier and a database, and each is 99.9% available, the chain is roughly 99.9% × 99.9% × 99.9%, about 99.7%. Every extra hard dependency lowers the total.
- **Redundancy adds.** Two independent copies, each 99.9% available, are both down only 0.1% × 0.1% of the time, so the pair reaches about 99.9999% for that component, as long as failures really are independent.

Recovery targets come from the business too. **RTO** (recovery time objective) is how long you may take to recover, and **RPO** (recovery point objective) is how much data you may lose, measured in time.

## Shared responsibility for resilience

AWS publishes SLAs for its services, and it is responsible for the resilience of the infrastructure: Regions, Availability Zones and the hardware underneath. You are responsible for resilience *in* the cloud: how many instances you run, in how many zones, how you back up data and how you deploy. A service with a high SLA does not make your workload highly available if you put all of it in one zone. The workload's design decides its availability.

## Finding single points of failure

A single point of failure is any component whose loss stops the workload. Walk the request path and ask "what if this disappears?" Common ones:

- one EC2 instance, or all instances in **one Availability Zone**
- **one NAT gateway** that private subnets in every zone route through
- a **single-AZ database**
- a **hard-coded IP address** instead of a DNS name or load balancer
- a **manual step**, such as one person who knows how to restore the database

## Multi-AZ patterns

- **Compute**: an Auto Scaling group spread across three Availability Zones behind an Application Load Balancer, with cross-zone load balancing so traffic spreads evenly over all healthy targets.
- **Relational data**: **Amazon RDS Multi-AZ** keeps a synchronous standby in another zone and fails over automatically. **Amazon Aurora** stores data across three zones and can promote an Aurora Replica in another zone.
- **Files**: **Amazon EFS** regional file systems store data across multiple zones.
- **Built in**: **Amazon DynamoDB** and **Amazon S3** (standard storage classes) are spread across zones by default.
- **Network**: one NAT gateway per zone, with each zone's route table pointing at its own.

## Static stability

A design is **statically stable** when it keeps working through a failure without having to change anything first. If you lose one of three zones, the remaining two must already carry the full load. With three zones and a peak need of six instances, run three per zone (nine in total), so that losing a zone still leaves six. Relying on Auto Scaling to launch replacements during a zone event is risky, because scaling takes time and capacity may be under pressure.

## Replacing instances without downtime

The load balancer **health check** sends requests to a path such as `/health`; targets that fail are taken out of rotation. When you remove an instance on purpose, **connection draining** (called **deregistration delay** on target groups) lets in-flight requests finish before the target stops receiving traffic. Together they allow rolling replacements with zero downtime.

**AWS Resilience Hub** assesses an application against the RTO and RPO targets you set and recommends changes where the design falls short.

## A worked example

The checkout service has an SLO of 99.95%. Today it has one EC2 instance, a single-AZ RDS database, and one NAT gateway. The team:

1. Moves the instance into an Auto Scaling group across three zones behind an Application Load Balancer, sized for static stability.
2. Converts the database to RDS Multi-AZ.
3. Adds a NAT gateway in each zone.
4. Replaces a hard-coded database IP with the RDS endpoint name.
5. Writes the restore procedure as a runbook instead of keeping it in one person's head.

## Try it

1. In the EC2 console, create a launch template for a small test instance.
2. Create an Auto Scaling group from it with a minimum and desired capacity of 3, spread across three subnets in different Availability Zones.
3. Terminate one instance and watch the group launch a replacement.
4. Clean up: delete the Auto Scaling group and the launch template.

## Exam tips

- Serial dependencies lower availability; redundant, independent copies raise it.
- "Survive the loss of an AZ with no scaling delay" means static stability: pre-provision capacity in the remaining zones.
- One NAT gateway, a single-AZ database or a hard-coded IP in a scenario is the single point of failure to fix.
- RDS Multi-AZ is for availability; read replicas are for read scaling.
- Use deregistration delay and health checks for zero-downtime instance replacement.

## Key terms

- **SLO**: the internal availability target a team designs for.
- **Single point of failure**: a component whose loss stops the workload.
- **Static stability**: working through a failure without needing to change or scale first.
- **Deregistration delay**: time a load balancer lets in-flight requests finish before removing a target.
