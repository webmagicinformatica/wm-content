# Lab: Watch an Auto Scaling group heal itself across two Availability Zones

**Goal:** create an Amazon EC2 Auto Scaling group that keeps two instances running in two Availability Zones, terminate one on purpose and watch the group replace it, change the desired capacity, and add a target tracking scaling policy.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Auto Scaling itself is free; you pay for the instances it runs. Two or three `t3.micro` instances for half an hour are covered by your Free Tier credits, and otherwise cost a few cents. The instances get no public IP address, so there is no public IPv4 charge. Delete the group at the end, or it keeps two instances running.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**. This lab uses the default VPC; if you deleted it, recreate it in the VPC console with **Actions**, **Create default VPC**.

## 1. Find two subnets in different Availability Zones

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC \
  --query 'Subnets[].[SubnetId,AvailabilityZone]' --output table
SUBNETS=$(aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC \
  --query 'Subnets[?AvailabilityZone==`us-east-1a` || AvailabilityZone==`us-east-1b`].SubnetId' --output text | tr '\t' ',')
echo $SUBNETS
```

The table shows one default subnet per Availability Zone. `SUBNETS` holds two subnet IDs separated by a comma.

## 2. Create a launch template

A launch template says what each instance looks like: the AMI, the instance type and the network settings.

```bash
aws ec2 create-launch-template --launch-template-name clf-lab-asg-lt \
  --launch-template-data '{
    "ImageId": "resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64",
    "InstanceType": "t3.micro",
    "NetworkInterfaces": [{"DeviceIndex": 0, "AssociatePublicIpAddress": false}],
    "TagSpecifications": [{"ResourceType": "instance", "Tags": [{"Key": "Name", "Value": "clf-lab-asg"}]}]
  }' --query 'LaunchTemplate.LaunchTemplateName' --output text
```

Output: `clf-lab-asg-lt`. `resolve:ssm:` looks up the latest Amazon Linux 2023 AMI each time an instance launches, so you don't paste an AMI ID.

## 3. Create the Auto Scaling group

```bash
aws autoscaling create-auto-scaling-group --auto-scaling-group-name clf-lab-asg \
  --launch-template LaunchTemplateName=clf-lab-asg-lt,Version='$Latest' \
  --min-size 2 --max-size 4 --desired-capacity 2 \
  --vpc-zone-identifier "$SUBNETS"
```

No output means it worked. Wait a minute, then list the instances:

```bash
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names clf-lab-asg \
  --query 'AutoScalingGroups[0].Instances[].[InstanceId,AvailabilityZone,LifecycleState,HealthStatus]' --output table
```

You see two instances, one in `us-east-1a` and one in `us-east-1b`, both `InService` and `Healthy`. Auto Scaling spreads instances evenly across the group's Availability Zones, so losing one zone doesn't take the whole application down.

## 4. Break something and watch it heal

1. Terminate one instance yourself, as if it had failed:

```bash
VICTIM=$(aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names clf-lab-asg \
  --query 'AutoScalingGroups[0].Instances[0].InstanceId' --output text)
aws ec2 terminate-instances --instance-ids $VICTIM --query 'TerminatingInstances[0].CurrentState.Name' --output text
```

Output: `shutting-down`.

2. Wait about two minutes, then run the instance list from step 3 again. A **new** instance ID has replaced the terminated one, in the same Availability Zone. The group noticed it had fewer than two healthy instances and launched another.

3. Read the group's history:

```bash
aws autoscaling describe-scaling-activities --auto-scaling-group-name clf-lab-asg \
  --max-items 4 --query 'Activities[].[StartTime,StatusCode,Description,Cause]' --output table
```

The newest activity says it launched an instance; its cause mentions an increase in capacity to bring the group back to its desired size. The activity before it, **Terminating** your instance, has the cause: the instance was taken out of service because a health check found it terminated or stopped. (Long causes are cut off in the table; add `--output json` to read them in full.)

You can watch the same thing in the console: open **EC2**, then **Auto Scaling Groups**, choose `clf-lab-asg`, and open the **Activity** and **Instance management** tabs.

## 5. Scale out and in by hand

```bash
aws autoscaling set-desired-capacity --auto-scaling-group-name clf-lab-asg --desired-capacity 3
```

After a minute the instance list shows three instances. Set it back:

```bash
aws autoscaling set-desired-capacity --auto-scaling-group-name clf-lab-asg --desired-capacity 2
```

One instance moves to `Terminating` and the group returns to two, still balanced across both zones. The desired capacity must stay between the minimum (2) and the maximum (4).

## 6. Let a policy decide

A target tracking policy changes the desired capacity for you to keep a metric near a target, like a thermostat:

```bash
aws autoscaling put-scaling-policy --auto-scaling-group-name clf-lab-asg \
  --policy-name cpu50 --policy-type TargetTrackingScaling \
  --target-tracking-configuration '{"PredefinedMetricSpecification":{"PredefinedMetricType":"ASGAverageCPUUtilization"},"TargetValue":50.0}' \
  --query 'Alarms[].AlarmName' --output text
```

The output lists two CloudWatch alarms that Auto Scaling created for you: one to scale out when average CPU stays above 50%, and one to scale in when it stays well below. Open **CloudWatch**, then **Alarms**, to see them. The idle instances use almost no CPU, so the scale-in alarm goes into **In alarm**, but the group never goes below its minimum of 2.

## Check your work

- After you terminated an instance, the group launched a replacement on its own, and `describe-scaling-activities` shows it.
- The group has two instances in two different Availability Zones.
- CloudWatch shows two `TargetTracking-clf-lab-asg-...` alarms.

## Clean up

```bash
aws autoscaling delete-auto-scaling-group --auto-scaling-group-name clf-lab-asg --force-delete
aws ec2 delete-launch-template --launch-template-name clf-lab-asg-lt --query 'LaunchTemplate.LaunchTemplateName' --output text
```

`--force-delete` terminates the group's instances and deletes the group, its scaling policy and the policy's alarms. After two or three minutes, check **EC2**, **Instances**: every `clf-lab-asg` instance shows **Terminated**.

## Troubleshooting

- **`SUBNETS` is empty**: your default VPC has no subnet in `us-east-1a` or `us-east-1b`; pick two other zones from the table in step 1 and change the filter.
- **`InsufficientInstanceCapacity` or `t3.micro` not supported in a zone**: change `InstanceType` to `t2.micro` with `aws ec2 create-launch-template-version`, or choose two other zones.
- **The group shows `Launching` errors on the Activity tab**: read the message; a missing default VPC or a blocked instance type are the usual causes.
