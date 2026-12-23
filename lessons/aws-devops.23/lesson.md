# Automated recovery: health checks, EC2 automatic recovery, Route 53 ARC and AWS Elastic Disaster Recovery

At three in the morning, one web server stops answering. An hour later, an Availability Zone starts dropping a share of its requests. If recovery depends on someone waking up, reading alarms and clicking through the console, users feel every minute of it. The goal is a workload that notices failures and routes around or replaces the broken part on its own, while people are told what happened.

## Load balancers and Auto Scaling

A load balancer sends health checks to each target, for example `GET /health` every few seconds. After a set number of failures in a row (the **unhealthy threshold**) the target is marked unhealthy and stops receiving requests; after enough successes (the **healthy threshold**) it comes back.

On its own, the load balancer only stops sending traffic. To **replace** the instance, set the Auto Scaling group's health check type to include **ELB** health checks. The group then terminates instances the load balancer marks unhealthy and launches new ones.

## EC2 automatic recovery

When the AWS hardware under an instance has a problem, the **system status check** fails. **Simplified automatic recovery** is on by default for supported instance types: EC2 moves the instance to healthy hardware and keeps its instance ID, private IP addresses, Elastic IP addresses and metadata.

You can also attach a **CloudWatch alarm action** to an instance:

- **recover** on `StatusCheckFailed_System`, for problems with the underlying host;
- **reboot** on `StatusCheckFailed_Instance`, for problems inside the operating system.

Recovery suits single instances that cannot simply be replaced. For stateless fleets, replacement by Auto Scaling is usually better.

## Route 53 health checks and failover

Amazon Route 53 health checks come in three kinds:

- **Endpoint** checks: Route 53 health checkers call an IP address or domain name over HTTP, HTTPS or TCP.
- **Calculated** checks: combine other health checks, for example "healthy if at least two of three are healthy".
- **CloudWatch alarm** checks: follow an alarm's state, which is how you check resources the public health checkers cannot reach, such as a private endpoint.

With **failover** records, Route 53 answers with the primary while its health check passes and with the secondary when it fails, so DNS moves users without a person.

## Amazon Application Recovery Controller (ARC)

ARC, earlier called Route 53 Application Recovery Controller, helps you move traffic in a controlled way:

- **Zonal shift**: temporarily move traffic for a supported resource, such as an Application Load Balancer, away from one Availability Zone that looks impaired. It expires after the time you set.
- **Zonal autoshift**: AWS starts a zonal shift for you when it detects an AZ impairment that could affect your resources. It runs regular practice runs so you know the workload copes with one zone fewer.
- **Readiness checks**: check that a recovery environment has the capacity and configuration to take over.
- **Routing controls**: simple on and off switches, backed by Route 53 health checks, for failing traffic over between cells or Regions.
- **Region switch plans**: an orchestrated multi-Region failover, with steps such as scaling up, promoting databases and changing routing.

## AWS Elastic Disaster Recovery

AWS Elastic Disaster Recovery replicates servers continuously at the block level into a **staging area** in the recovery Region, built from low-cost resources. You define **launch settings** for the recovery instances. You can run non-disruptive **drills** at any time, launch recovery instances in minutes when you need them, and **fail back** to the original site once it is healthy.

## Runbooks and testing

Some recoveries need several steps: restore a database from a backup, promote a read replica, update a parameter, then notify the team. Write them as **Systems Manager Automation** runbooks, so they run the same way every time and can be started from an alarm, an EventBridge rule or a person.

Automation you have never exercised may fail when it matters. Test it with **game days**, **AWS Fault Injection Service** experiments (for example stopping instances or disrupting an Availability Zone) and recovery drills on a schedule.

## A worked example

A web application runs behind an Application Load Balancer in three zones, with an Auto Scaling group that uses ELB health checks. One instance hangs: the load balancer marks it unhealthy, and the group replaces it. Later, one zone starts returning errors. Zonal autoshift is on for the load balancer, so traffic moves to the two healthy zones, and because the group was sized for static stability, users notice nothing.

For a single instance outside an Auto Scaling group, an alarm on the system status check recovers it onto healthy hardware after two failed minutes:

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name web-1-system-check \
  --namespace AWS/EC2 --metric-name StatusCheckFailed_System \
  --dimensions Name=InstanceId,Value=i-0123456789abcdef0 \
  --statistic Maximum --period 60 --evaluation-periods 2 \
  --threshold 1 --comparison-operator GreaterThanOrEqualToThreshold \
  --alarm-actions arn:aws:automate:us-east-1:ec2:recover
```

And when a zone misbehaves, a manual zonal shift moves traffic away from it:

```bash
aws arc-zonal-shift start-zonal-shift \
  --resource-identifier arn:aws:elasticloadbalancing:us-east-1:111122223333:loadbalancer/app/web-alb/1234567890abcdef \
  --away-from use1-az1 \
  --expires-in 2h \
  --comment "AZ errors"
```

## Try it

1. Launch a small test EC2 instance.
2. In CloudWatch, create an alarm on `StatusCheckFailed_System` for the instance, with the EC2 action **Recover this instance**.
3. Open the alarm and check that its action is listed.
4. Clean up: delete the alarm and terminate the instance.

## Exam tips

- Instances failing load balancer checks but not replaced: set the group's health check type to **ELB**.
- Host hardware failure on a single instance: **EC2 automatic recovery** or an alarm with the **recover** action.
- Route 53 checks for a private resource: a **CloudWatch alarm-based** health check.
- Move traffic away from an impaired AZ: **ARC zonal shift** or **zonal autoshift**.
- Lift-and-shift servers needing cross-Region recovery with low RPO: **AWS Elastic Disaster Recovery**.

## Key terms

- **Unhealthy threshold**: failed checks in a row before a target is marked unhealthy.
- **Zonal shift**: a temporary move of traffic away from one Availability Zone.
- **Calculated health check**: a Route 53 check built from other checks.
- **Staging area**: low-cost resources that receive Elastic Disaster Recovery replication.
