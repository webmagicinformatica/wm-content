# Lab: Scale an Auto Scaling group with target tracking and pause launches with a lifecycle hook

**Goal:** Build an EC2 Auto Scaling group that scales on average CPU with a target tracking policy, hold each new instance in `Pending:Wait` with a launch lifecycle hook until you release it, and watch the group scale back in.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Under US$0.10 for one or two t3.micro instances for this time, plus a little for detailed monitoring and any CPU credit surplus from the stress test. Check the current EC2 pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**. Your account needs its default VPC.
- If you do not already have it, create the role `dop-ssm-ec2`: **IAM > Roles > Create role**, trusted entity **AWS service**, use case **EC2**, policy `AmazonSSMManagedInstanceCore`.

## Step 1: Create the launch template

1. Open **EC2 > Launch templates > Create launch template**. Name `dop-lt`.
2. AMI **Amazon Linux 2023**, Instance type `t3.micro`, Key pair **Don't include in launch template**.
3. Network settings: leave **Subnet** empty. Choose or create a security group in the default VPC with no inbound rules.
4. **Advanced details**: IAM instance profile `dop-ssm-ec2`, Detailed CloudWatch monitoring **Enable** (one-minute metrics make scaling react faster). User data:

```bash
#!/bin/bash
dnf install -y stress-ng
```

5. **Create launch template**.

## Step 2: Create the Auto Scaling group

1. Open **EC2 > Auto Scaling groups > Create Auto Scaling group**. Name `dop-asg`, launch template `dop-lt`, version **Latest**. **Next**.
2. VPC: the default VPC. Availability Zones and subnets: choose two subnets. **Next**, **Next**.
3. Group size: Desired `1`, Min `1`, Max `3`.
4. Automatic scaling: **Target tracking scaling policy**, Metric type **Average CPU utilization**, Target value `50`, Instance warmup `60` seconds.
5. Keep the remaining defaults and **Create Auto Scaling group**.

The policy creates two CloudWatch alarms for you: one to scale out when CPU stays above 50% and one to scale in when it stays well below.

## Step 3: Add the launch lifecycle hook

1. Open `dop-asg`, tab **Instance management**, section **Lifecycle hooks**, **Create lifecycle hook**.
2. Name `dop-launch-hook`, Lifecycle transition **Instance launch**, Heartbeat timeout `300` seconds, Default result **ABANDON**. **Create**.

CLI fallback:

```bash
aws autoscaling put-lifecycle-hook --auto-scaling-group-name dop-asg --lifecycle-hook-name dop-launch-hook \
  --lifecycle-transition autoscaling:EC2_INSTANCE_LAUNCHING --heartbeat-timeout 300 --default-result ABANDON
```

The hook only affects instances launched from now on. Each new instance waits in `Pending:Wait`, where you could run checks or configuration, until someone completes the action or 300 seconds pass. With ABANDON as the default, an instance that times out is terminated instead of joining the group.

## Step 4: Load the CPU

1. In the **Instance management** tab, open the running instance, choose **Connect > Session Manager > Connect**.
2. Run:

```bash
stress-ng --cpu 2 --timeout 600
```

A t3.micro has 2 vCPUs, so CPU goes to about 100% for 10 minutes.

3. Open **CloudWatch > Alarms**. After about three minutes the alarm whose name starts with `TargetTracking-dop-asg-AlarmHigh` goes to **In alarm**, and the group's desired capacity rises to 2.

## Step 5: Release the waiting instance

In **CloudShell**, find the instance that is waiting:

```bash
aws autoscaling describe-auto-scaling-instances --query "AutoScalingInstances[?AutoScalingGroupName=='dop-asg'].[InstanceId,LifecycleState]" --output table
```

One instance shows `Pending:Wait`. Release it within the 300 seconds:

```bash
ID=$(aws autoscaling describe-auto-scaling-instances --query "AutoScalingInstances[?LifecycleState=='Pending:Wait'].InstanceId" --output text)
aws autoscaling complete-lifecycle-action --auto-scaling-group-name dop-asg --lifecycle-hook-name dop-launch-hook \
  --lifecycle-action-result CONTINUE --instance-id "$ID"
```

Run the first command again: the instance moves to `InService`. If you miss the timeout, the instance is abandoned and the group launches another one; release that one instead.

## Step 6: Scale in and read the history

1. Let `stress-ng` finish, or press **Ctrl+C** in the session.
2. The scale-in alarm (`TargetTracking-dop-asg-AlarmLow-...`) needs a longer run of low CPU than the scale-out alarm, so it takes roughly 15 minutes. Then the group returns to 1 instance.
3. Open `dop-asg` > **Activity** > **Activity history**. Read the entries: one launch with a cause that mentions the target tracking alarm and a capacity change from 1 to 2, and one termination with a change from 2 to 1.

## Check your work

- Activity history shows a scale-out caused by the target tracking policy, followed by a scale-in.
- The new instance was in `Pending:Wait` until your `complete-lifecycle-action` call moved it to `InService`.

## Clean up

```bash
aws autoscaling delete-auto-scaling-group --auto-scaling-group-name dop-asg --force-delete
aws ec2 delete-launch-template --launch-template-name dop-lt
```

`--force-delete` terminates the instances and deletes the group, its policy, alarms and hook. After the instances terminate, delete the security group you created. Keep `dop-ssm-ec2` only if you use it again; otherwise delete it in IAM.
