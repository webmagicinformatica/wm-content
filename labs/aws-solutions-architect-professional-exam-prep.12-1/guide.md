# Lab: A controlled experiment with AWS Fault Injection Service

## Goal

Terminate one instance of an Auto Scaling group on purpose with AWS Fault Injection Service (FIS), with an alarm as a stop condition, and measure how fast the group recovers.

## Where and cost

- Your own AWS account: the AWS console in us-east-1.
- About 35 minutes.
- Cost: two t3.micro instances for about half an hour (cents, or Free Tier) and FIS action-minutes for one short action (cents).

## Before you start

Sign in as your admin identity in **us-east-1**. You need a default VPC, or any VPC with subnets in two Availability Zones.

## Step 1: Launch template and Auto Scaling group

1. **EC2 > Launch templates > Create launch template**. Name `sap-lt`, AMI **Amazon Linux 2023**, instance type `t3.micro`, no key pair. Create it.
2. **EC2 > Auto Scaling groups > Create Auto Scaling group**. Name `sap-asg`, launch template `sap-lt`. Choose **Next**.
3. Network: your default VPC and subnets in two Availability Zones. Choose **Next** twice.
4. Group size: desired `2`, minimum `2`, maximum `2`.
5. Under **Monitoring**, select **Enable group metrics collection within CloudWatch**.
6. Add tag: key `chaos`, value `yes`, with **Tag new instances** selected. Create the group and wait until two instances show **InService**.

## Step 2: The stop-condition alarm

1. **CloudWatch > Alarms > Create alarm > Select metric > Auto Scaling > Group Metrics**, and choose `GroupInServiceInstances` for `sap-asg`.
2. Statistic **Minimum**, period **1 minute**. Condition: **Lower than** `1`.
3. Skip notifications. Name `sap-asg-empty`. Create the alarm.

If the group ever drops to zero healthy instances, the alarm stops the experiment.

## Step 3: The experiment template

1. Open **AWS FIS > Experiment templates > Create experiment template**, for **This AWS account**.
2. Description `Terminate one tagged instance`. Name `sap-terminate-one`.
3. **Add action**: name `terminate`, action type **aws:ec2:terminate-instances**. Save.
4. Edit the target the action created (`Instances-Target-1`): resource type `aws:ec2:instance`, target method **Resource tags, filters and parameters**, tag `chaos` = `yes`, selection mode **Count** `1`. Save.
5. Stop conditions: choose the alarm `sap-asg-empty`.
6. Service access: **Create a new role for the experiment template**.
7. Create the experiment template and confirm.

## Step 4: Run it

1. Choose **Start experiment**, type `start` and confirm.
2. Note the time. The experiment state moves to **Running**, then **Completed** within a minute or two.
3. Open **EC2 > Auto Scaling groups > sap-asg > Activity**. You see the instance terminated, then a new instance launched to restore the desired capacity of 2.

## Step 5: Measure recovery

On the **Activity** tab, compare the start time of the replacement launch with the termination time, and look at **Instance management** until two instances show **InService** again. Write down the total, typically a few minutes. That number is your measured recovery time for an instance failure, evidence for your reliability design.

## Check your work

- The experiment shows **Completed**.
- One instance was terminated, and the group returned to 2 **InService** instances.
- You have a recovery time written down.

## Clean up

1. FIS: delete the experiment template `sap-terminate-one`.
2. Auto Scaling: edit `sap-asg` to desired, minimum and maximum `0`, wait for the instances to terminate, then delete the group.
3. Delete the launch template `sap-lt` and the alarm `sap-asg-empty`.
4. IAM: delete the role FIS created (its name starts with `AWSFISIAMRole`).
