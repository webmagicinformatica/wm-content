# EC2 Auto Scaling in depth: target tracking, step, scheduled and predictive scaling, warm pools and lifecycle hooks

Every weekday at nine in the morning, traffic to your web tier triples. Your Auto Scaling group does respond, but new instances take several minutes to install software and warm their caches, so users see slow pages until capacity catches up. Then, in the evening, instances are terminated in the middle of processing jobs. Both problems have the same fix: configure the group properly, from the metric it scales on to how instances start and stop.

## Choosing a scaling metric

A good scaling metric rises and falls in proportion to load, and adding instances brings it back down.

- **Average CPU utilization** suits CPU-bound work.
- **ALB RequestCountPerTarget** suits web tiers behind an Application Load Balancer: requests per instance.
- **SQS backlog per instance** suits queue workers. Publish a custom metric: visible messages in the queue divided by the number of running instances, and set the target to how many messages one instance can clear in an acceptable time.

A metric that does not move with load, such as memory on an application that caches everything, makes the group scale at the wrong times.

## Scaling policies

| Policy | How it works | When to use it |
|---|---|---|
| **Target tracking** | Keeps a metric near a target value, like a thermostat | The default choice |
| **Step scaling** | CloudWatch alarms add or remove capacity in steps by how far the metric breaches | When you need different responses to small and large breaches |
| **Simple scaling** | One alarm, one adjustment, then a cooldown | Legacy; prefer the others |
| **Scheduled actions** | Change minimum, maximum or desired capacity at set times | Known events and daily patterns |
| **Predictive scaling** | Forecasts load from history and launches capacity ahead of it | Regular, cyclical traffic |

You can combine them. Predictive scaling and target tracking together are a common pattern: the forecast launches capacity before nine o'clock, and target tracking handles anything the forecast missed.

## Warm-up, cooldown and maintenance

- **Instance warm-up** (the default instance warmup setting) tells the group how long a new instance needs before its metrics count, so it does not keep adding instances while the first ones are still starting.
- **Cooldown** applies to simple scaling: after an activity, the group waits before another one.
- An **instance maintenance policy** sets the minimum and maximum healthy percentage while instances are replaced, for example during an instance refresh, so you can choose between launching before terminating and terminating before launching.

## Lifecycle hooks

A lifecycle hook pauses an instance at a transition so you can run your own actions:

- On launch, the instance waits in **Pending:Wait** before it enters service. Use this to install software, register with a configuration tool or pull a large file.
- On termination, it waits in **Terminating:Wait**. Use this to drain work, copy logs or deregister from another system.

The hook sends a notification through **Amazon EventBridge** or **Amazon SNS**, and your automation (a Lambda function, a script on the instance, a Systems Manager document) does the work, then calls **complete-lifecycle-action** with `CONTINUE` or `ABANDON`. If nothing answers before the **heartbeat timeout**, the group applies the hook's default result. You can extend the wait with a heartbeat call.

## Warm pools

A **warm pool** keeps pre-initialised instances beside the group, in the **Stopped**, **Running** or **Hibernated** state. Their slow first boot, software installation and cache warming have already happened. On scale-out, the group moves an instance from the pool into service, which is much faster than launching from scratch. Stopped instances in the pool cost storage but not instance hours.

## Health checks

By default the group uses **EC2 status checks**. Turn on **ELB health checks** too, so an instance whose application fails the load balancer's check is replaced even though the instance itself is running. The **health check grace period** gives new instances time to start before checks count; too short, and healthy instances are replaced in a loop.

## Mixed instances, Spot and failed launches

A **mixed instances policy** combines several instance types and both On-Demand and Spot capacity. For Spot, the **price-capacity-optimized** allocation strategy picks pools with the most spare capacity at a low price. **Capacity Rebalancing** launches a replacement when a Spot instance is at elevated risk of interruption. When launches fail, read the group's **activity history**: common causes are a service quota, insufficient capacity for one instance type, a deleted AMI or an error in the launch template.

## A worked example

A group named `web-asg` scales on RequestCountPerTarget. A launch lifecycle hook installs a monitoring agent before the instance takes traffic, and a warm pool of stopped instances cuts scale-out time.

```bash
aws autoscaling put-lifecycle-hook \
  --auto-scaling-group-name web-asg \
  --lifecycle-hook-name install-agent \
  --lifecycle-transition autoscaling:EC2_INSTANCE_LAUNCHING \
  --heartbeat-timeout 600 --default-result ABANDON

aws autoscaling complete-lifecycle-action \
  --auto-scaling-group-name web-asg \
  --lifecycle-hook-name install-agent \
  --instance-id i-0123456789abcdef0 \
  --lifecycle-action-result CONTINUE

aws autoscaling put-warm-pool \
  --auto-scaling-group-name web-asg --pool-state Stopped --min-size 2
```

## Try it

1. Create a launch template and an Auto Scaling group with a minimum of 1 and a maximum of 3.
2. Add a target tracking policy on average CPU utilization at 50 percent.
3. Open the **Activity** tab and the **Instance management** tab to see launches and their status.
4. Clean up: delete the group (this terminates its instances) and the launch template.

## Exam tips

- Queue workers scale on **backlog per instance**, a custom metric, not on queue length alone.
- Run code before an instance takes traffic or before it terminates: a **lifecycle hook** and complete-lifecycle-action.
- Slow boot makes scale-out late: a **warm pool**, or predictive scaling for regular patterns.
- Instances failing application checks but not replaced: turn on **ELB health checks** for the group.

## Key terms

- **Target tracking**: a policy that keeps a metric near a target value.
- **Lifecycle hook**: a pause at launch or termination for custom actions.
- **Warm pool**: pre-initialised instances ready to join the group.
- **Heartbeat timeout**: how long a lifecycle hook waits before its default result.
