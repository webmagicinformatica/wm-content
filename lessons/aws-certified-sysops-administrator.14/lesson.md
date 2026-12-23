# Fault tolerance: Multi-AZ deployments, stateless design and Application Recovery Controller

Availability Zones fail rarely, but they do fail: a power problem, a network fault, a bad deployment that only reached one zone. A fault-tolerant system keeps serving when one zone is lost, without anyone rebuilding anything. On AWS that comes from three habits: **spread every tier across zones**, **keep state out of the servers**, and **practise the failure** before it happens for real.

## Regions and Availability Zones

A **Region** is a geographic area with several **Availability Zones**: separate data centres with independent power, cooling and networking, connected by low-latency links. Design so that losing **one zone** leaves enough capacity in the others:

- Load balancers enabled in at least two zones.
- Auto Scaling groups with subnets in two or three zones, and enough maximum capacity to absorb a lost zone.
- Databases with a standby or replicas in another zone.
- NAT gateways **one per zone**, with each private subnet routing to the NAT gateway in its own zone.

## Database options compared

| Option | What it gives | Readable copies? | Failover |
|---|---|---|---|
| **RDS Multi-AZ DB instance** | one synchronous **standby** in another zone | no | automatic, usually 1 to 2 minutes; the DNS endpoint moves to the standby |
| **RDS Multi-AZ DB cluster** (MySQL, PostgreSQL) | a writer and **two readable standbys** in three zones | yes | automatic, typically under 35 seconds |
| **RDS read replicas** | asynchronous copies for reads | yes | none automatic: promote by hand |
| **Aurora** | storage in three zones; Aurora Replicas | yes | automatic promotion of a replica, usually about 30 seconds |

The application must **reconnect using the endpoint name**, not an IP address, and should retry on connection errors. RDS Proxy shortens failover time further for applications that use it.

Test failover with **Reboot with failover** on a Multi-AZ instance, or **Failover** on an Aurora cluster.

## Stateless web tiers

If a web server holds user sessions or uploaded files on its own disk, losing it loses them, and Auto Scaling can't freely replace it.

- **Sessions** in ElastiCache or DynamoDB, not in server memory.
- **Shared files** on Amazon EFS or in Amazon S3, not on an instance's EBS volume.
- **Configuration** in Parameter Store or AppConfig, baked AMIs or launch-time scripts, so any new instance is identical.

Then any instance can serve any request, and replacing one is routine.

## Amazon Application Recovery Controller (ARC)

ARC helps you move traffic away from trouble quickly and safely.

- **Zonal shift**: temporarily move traffic for a supported resource (Application and Network Load Balancers, EC2 Auto Scaling groups, Amazon EKS) **away from one Availability Zone**, for a period you set, with one action. Use it when one zone is impaired or a deployment went bad in one zone.
- **Zonal autoshift**: AWS starts a zonal shift **for you** when it detects an impairment in a zone, and runs regular **practice runs** so you know your capacity can handle it.
- **Routing control** and **readiness checks**: for multi-Region applications, highly reliable switches for failing over between Regions, and checks that the standby Region is scaled and configured to take the load.

For zonal shift to work, the remaining zones need enough capacity: either keep spare capacity, or let Auto Scaling grow quickly.

## Testing failure

- **Reboot with failover** for RDS, **Failover** for Aurora.
- **AWS Fault Injection Service (FIS)**: run controlled experiments, such as stopping instances, adding latency, throttling APIs, or the **AZ availability: power interruption** scenario. Set **stop conditions** with CloudWatch alarms so an experiment ends if it goes too far.
- **Game days**: rehearse the runbook with the team.

## A two-zone failure, step by step

1. Zone A becomes impaired.
2. Load balancer health checks fail for targets in zone A; traffic goes to zone B (or you start a zonal shift to make it explicit).
3. The Auto Scaling group launches replacements in zone B (and C, if configured).
4. The RDS Multi-AZ standby in zone B becomes primary; the endpoint name now points there.
5. Users with sessions in ElastiCache stay logged in.

## Try it

1. Open **Amazon Application Recovery Controller > Zonal shift** and see which of your resources are listed.
2. On a test Multi-AZ RDS instance, choose **Actions > Reboot** with **Reboot with failover**, and watch the **Events** list.
3. In **AWS FIS > Scenario library**, read the AZ power interruption scenario.

## Exam tips

- Multi-AZ DB instance: high availability, standby not readable. Read replicas: scale reads, manual promotion.
- Multi-AZ DB cluster: two readable standbys and faster failover.
- Move traffic away from one zone quickly: ARC zonal shift.
- Sessions in ElastiCache or DynamoDB make web tiers stateless.
- Prove it works: FIS with stop conditions.

## Key terms

- **Availability Zone**: an isolated location within a Region.
- **Standby**: a synchronous copy ready to take over.
- **Zonal shift**: moving traffic away from one Availability Zone.
- **Stop condition**: an alarm that ends a fault injection experiment.
