# Amazon EC2 Auto Scaling: launch templates, scaling policies and health checks

Traffic to a site doubles every evening and falls away after midnight. Running enough servers for the evening all day wastes money; running fewer gives evening visitors errors. **Amazon EC2 Auto Scaling** adds and removes instances to match demand and replaces instances that fail, so you always have the right number of healthy instances.

## The Auto Scaling group

- **Launch template**: every instance is launched from the same template version, so instances are identical.
- **Capacity**: the **minimum** (never fewer), **maximum** (never more, which protects your budget) and **desired** capacity (how many to run now). Scaling policies change the desired capacity within those limits.
- **Availability Zones**: give the group subnets in several AZs and it balances instances across them; if an AZ fails, it launches replacements in the remaining AZs.
- **Load balancer**: attach a target group and new instances are registered automatically.

## Scaling policies

| Policy | How it works | Example |
|---|---|---|
| **Target tracking** | Keeps a metric near a target value | Average CPU at 50%, or ALB requests per target at 1,000 |
| **Step scaling** | Adds or removes capacity in steps based on CloudWatch alarm thresholds | +1 instance above 70% CPU, +3 above 90% |
| **Scheduled** | Changes capacity at set times | Raise the minimum every weekday at 08:00 |
| **Predictive** | Forecasts load from history and scales ahead of it | Daily and weekly traffic patterns |

Target tracking is the usual first choice. Predictive scaling works alongside a dynamic policy, which still handles unexpected spikes.

## Health checks

| | EC2 status checks | Elastic Load Balancing health checks |
|---|---|---|
| Default | Always on | Must be turned on for the group |
| Checks | Instance and host are running | The application responds on its health check path |
| Catches a crashed web server? | No | Yes |

Unhealthy instances are terminated and replaced. A **health check grace period** gives new instances time to start before checks count.

## Timing and change

- **Instance warm-up**: a new instance's metrics are not counted until it has warmed up, so the group does not over-scale.
- **Cooldown**: after a simple scaling action, the group waits before another (target tracking and step scaling use warm-up instead).
- **Lifecycle hooks**: pause an instance while launching (for example, to install software or register with a service) or terminating (for example, to copy logs away).
- **Instance refresh**: replaces instances in batches to roll out a new launch template version or AMI, keeping a minimum healthy percentage in service; it can roll back if checks fail.
- **Warm pools**: keep pre-initialised instances (stopped, running or hibernated) ready, so applications with long start-up times scale out quickly. Stopped instances in the pool incur storage charges but not instance charges.

## Mixed instances and Spot

A **mixed instances policy** lists several instance types and sets:

- an **On-Demand base** (for example, the first 2 instances are always On-Demand);
- the **percentage On-Demand above the base** (for example, 30% On-Demand and 70% Spot);
- a Spot **allocation strategy** (price-capacity-optimized is the usual recommendation).

**Capacity rebalancing** launches a replacement when AWS signals that a Spot Instance is at elevated risk of interruption, before it is reclaimed.

## Worked example

A web shop's group uses launch template version 5, minimum 2, maximum 20, across three AZs, attached to an Application Load Balancer target group with ELB health checks on. A target tracking policy holds average CPU at 50%, and predictive scaling prepares for the evening rise. A mixed instances policy keeps 2 On-Demand instances as the base and runs 70% of the rest on Spot across four instance types, with capacity rebalancing on. When a patched AMI is ready, the team creates version 6 and starts an instance refresh with a minimum healthy percentage of 90%.

## Try it

1. In the EC2 console in `us-east-1`, create a launch template `lab-lt` with Amazon Linux 2023 and a Free Tier eligible type.
2. Open **Auto Scaling groups > Create Auto Scaling group**, choose `lab-lt`, select two subnets in different AZs, and set minimum 1, desired 1, maximum 2. Add a target tracking policy on average CPU at 50%.
3. Terminate the instance from the **Instances** page and watch the group launch a replacement in its **Activity** tab.
4. Clean up: delete the Auto Scaling group (this terminates its instances), then delete the launch template.

## Exam tips

- "Replace instances when the application fails" points to ELB health checks on the Auto Scaling group.
- "Known daily or weekly pattern" points to scheduled or predictive scaling; "keep CPU at a value" points to target tracking.
- "Survive the loss of an AZ" means the group spans at least two AZs.
- "Applications that take a long time to start" points to warm pools.
- Mixed instances policies combine On-Demand and Spot to reduce cost.

## Key terms

- **Desired capacity**: the number of instances the group currently aims to run.
- **Target tracking policy**: scales to keep a metric at a target value.
- **Lifecycle hook**: pauses an instance during launch or termination for custom actions.
- **Instance refresh**: a rolling replacement of instances.
- **Warm pool**: pre-initialised instances waiting to join the group.
