# EC2 Auto Scaling: launch templates, scaling policies, warm pools and instance refresh

An EC2 Auto Scaling group does two jobs: it keeps the **right number** of instances running as load changes, and it keeps them **healthy** by replacing any that fail. For a CloudOps engineer it is also a daily source of tickets: "it didn't scale", "it keeps replacing instances", "the new version didn't roll out". This lesson covers how groups are built and how to troubleshoot them.

## The parts of a group

- **Launch template**: what to launch (AMI, instance type, security groups, instance profile, user data, storage). Templates have **versions**; the group uses a chosen version, `$Default` or `$Latest`. Launch configurations are legacy.
- **Capacity**: **minimum**, **maximum** and **desired**. The group never goes below minimum or above maximum.
- **Network**: subnets in **several Availability Zones**. The group balances instances across zones and launches in other zones if one has a problem.
- **Load balancer**: optional target groups the group registers instances with.

## Health checks

| Check | Marks unhealthy when |
|---|---|
| **EC2** (always on) | the instance is not running or fails EC2 status checks |
| **ELB** (turn on) | the load balancer's target group health check fails |
| **VPC Lattice** or custom | the service or your script says so (`set-instance-health`) |

Turn on **ELB health checks** when the group is behind a load balancer, or an instance whose web server has crashed stays in service. The **health check grace period** gives new instances time to boot before checks count; too short and instances are replaced in a loop while they're still starting.

## Scaling policies

| Policy | How it works | Use when |
|---|---|---|
| **Target tracking** | keeps a metric at a target, such as average CPU 50% or requests per target 1,000 | most workloads; the simplest |
| **Step scaling** | adds or removes amounts based on how far an alarm is breached | you need different responses to small and large spikes |
| **Simple scaling** | one adjustment per alarm, then a cooldown | legacy; prefer step or target tracking |
| **Scheduled** | sets capacity at a time | known patterns, such as business hours |
| **Predictive** | forecasts daily and weekly patterns from history and scales ahead | regular cycles with slow-starting instances |

**Default instance warmup** tells the group how long a new instance takes before its metrics count, which stops it over-scaling while instances start.

## Instance types and Spot

A **mixed instances policy** lets one group use several instance types and a mix of On-Demand and **Spot** capacity. Use several types and the **price-capacity-optimized** Spot allocation strategy so the group can find capacity. **Capacity Rebalancing** launches a replacement when a Spot instance gets a rebalance recommendation, before it is interrupted.

## Lifecycle hooks, warm pools and instance refresh

- **Lifecycle hooks** pause an instance in `Pending:Wait` or `Terminating:Wait`, so you can install software, register it somewhere, or copy logs off before it ends. Finish with `complete-lifecycle-action`, or the hook times out (default one hour) and the default result applies.
- **Warm pools** keep pre-initialised instances **stopped**, **hibernated** or **running** beside the group, so scale-out takes seconds instead of minutes for applications with long start-up times.
- **Instance refresh** replaces instances in rolling batches, for example after a new launch template version or AMI. Set a **minimum healthy percentage**, optional **checkpoints**, **skip matching** to leave instances already on the new version, and **auto rollback** if the refresh fails or an alarm fires.

## Troubleshooting

Start with the group's **Activity** tab (or `describe-scaling-activities`); every failed launch has a status message.

| Message or symptom | Cause and fix |
|---|---|
| `InsufficientInstanceCapacity` | the zone has no capacity for that type: add instance types or zones |
| launch template or AMI not found, invalid parameter | fix the template version or AMI |
| not authorised to pass the role | the caller (or service-linked role) needs `iam:PassRole` for the instance profile |
| desired capacity stays at maximum | it is at **max**: raise it if the load is real |
| instances replaced in a loop | health check grace period too short, or a failing health check path |
| no scaling at all | the alarm or metric isn't breaching, the policy is disabled, or **scaling processes** are suspended |

You can **suspend processes** such as `Launch`, `Terminate`, `HealthCheck` or `ReplaceUnhealthy` while troubleshooting, and put an instance in **Standby** to work on it without it being replaced.

## Try it

1. In **EC2 > Auto Scaling groups**, open a group and read its **Activity** history.
2. Open **Automatic scaling** and look at the policies; create a target tracking policy on average CPU 50% for a test group.
3. On **Instance management**, see the lifecycle hooks and warm pool settings.

## Exam tips

- Behind a load balancer: turn on ELB health checks.
- Simplest policy that keeps a metric steady: target tracking. Known schedule: scheduled. Regular patterns with slow start: predictive plus warm pools.
- Run a script before an instance terminates: lifecycle hook.
- Roll out a new AMI safely: instance refresh with minimum healthy percentage.

## Key terms

- **Desired capacity**: the number of instances the group aims to run.
- **Lifecycle hook**: a pause during launch or termination for custom actions.
- **Warm pool**: pre-initialised instances ready to join the group.
- **Instance refresh**: a rolling replacement of the group's instances.
