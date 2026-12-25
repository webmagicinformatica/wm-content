# Lab: Immutable rollouts on EC2: an Auto Scaling instance refresh with checkpoints, skip matching and rollback

## Goal

Replace every instance in an Auto Scaling group with a new launch template version using an **instance refresh**: pause at a **checkpoint**, skip instances that already match, then start a second refresh and **roll it back**. This is the immutable way to update an EC2 fleet: new instances from a new version, never changes on running ones.

## Where and cost

- Your own AWS account: AWS CloudShell and the EC2 console in us-east-1, default VPC.
- About 40 minutes.
- Cost: a few cents. Two to four `t3.micro` instances for under an hour (about US$0.01 an hour each, or covered by free plan credits). No load balancer is used.

## Before you start

- Watch the lessons "Deployment strategies: rolling, blue/green, canary and feature flags" and "Immutable vs mutable deployments on EC2: instance refresh, Elastic Beanstalk policies and storage patterns".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A launch template with version 1

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
SUBNETS=$(aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC Name=default-for-az,Values=true \
  --query 'Subnets[0:2].SubnetId' --output text | tr '\t' ',')
AMI=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --query Parameter.Value --output text); echo $AMI
ud() { printf '#!/bin/bash\necho "release %s" > /etc/release-note\n' $1 | base64 -w0; }
aws ec2 create-launch-template --launch-template-name dop-lt --version-description v1 --launch-template-data \
  "{\"ImageId\":\"$AMI\",\"InstanceType\":\"t3.micro\",\"UserData\":\"$(ud v1)\",\"TagSpecifications\":[{\"ResourceType\":\"instance\",\"Tags\":[{\"Key\":\"release\",\"Value\":\"v1\"}]}]}" \
  --query 'LaunchTemplate.LatestVersionNumber' --output text
```

Output: `1`. The `release` tag on each instance tells you which version launched it. The AMI ID is looked up once and written into the template, rather than using `resolve:ssm:` inside the template: instance refresh **rollback** is not supported when the launch template's image is a Systems Manager parameter.

## Step 2: The Auto Scaling group

```bash
aws autoscaling create-auto-scaling-group --auto-scaling-group-name dop-fleet \
  --launch-template LaunchTemplateName=dop-lt,Version=1 \
  --min-size 2 --max-size 4 --desired-capacity 2 --vpc-zone-identifier $SUBNETS
sleep 90
show() { aws ec2 describe-instances --filters Name=tag:aws:autoscaling:groupName,Values=dop-fleet Name=instance-state-name,Values=pending,running \
  --query 'Reservations[].Instances[].[InstanceId,Tags[?Key==`release`]|[0].Value,State.Name]' --output text; }
show
```

Two instances tagged `v1` are `running`. The group points at version `1`, not `$Latest` or `$Default`: rollback is also not supported for groups that use those. A successful refresh moves the group to the version you ask for.

## Step 3: Version 2 and a refresh with a checkpoint

```bash
aws ec2 create-launch-template-version --launch-template-name dop-lt --version-description v2 --source-version 1 \
  --launch-template-data "{\"UserData\":\"$(ud v2)\",\"TagSpecifications\":[{\"ResourceType\":\"instance\",\"Tags\":[{\"Key\":\"release\",\"Value\":\"v2\"}]}]}" \
  --query 'LaunchTemplateVersion.VersionNumber' --output text
aws autoscaling start-instance-refresh --auto-scaling-group-name dop-fleet \
  --desired-configuration '{"LaunchTemplate":{"LaunchTemplateName":"dop-lt","Version":"2"}}' \
  --preferences '{"MinHealthyPercentage":50,"InstanceWarmup":60,"SkipMatching":true,"CheckpointPercentages":[50,100],"CheckpointDelay":180,"AutoRollback":true}'
```

The second command prints an `InstanceRefreshId`. With `MinHealthyPercentage` 50, the group replaces one of its two instances at a time. At 50% it reaches a **checkpoint** and waits 180 seconds: the time to look at metrics or run smoke tests before going on. Watch it:

```bash
st() { aws autoscaling describe-instance-refreshes --auto-scaling-group-name dop-fleet --max-records 1 \
  --query 'InstanceRefreshes[0].[Status,PercentageComplete,StatusReason]' --output text; }
for i in $(seq 1 30); do st; show; echo ---; case "$(st)" in Successful*|Failed*|Cancelled*) break;; esac; sleep 30; done
```

You see the status `InProgress`, then the percentage stop at 50 with a reason mentioning the checkpoint, one `v2` instance next to one `v1`, then the second replacement and `Successful`. Both instances are `v2` at the end.

## Step 4: Skip matching

Start the same refresh again:

```bash
aws autoscaling start-instance-refresh --auto-scaling-group-name dop-fleet \
  --desired-configuration '{"LaunchTemplate":{"LaunchTemplateName":"dop-lt","Version":"2"}}' \
  --preferences '{"SkipMatching":true}'
sleep 30; st
```

It finishes `Successful` in seconds and replaces nothing: **skip matching** leaves instances that already use the desired configuration. That makes a refresh safe to repeat, for example after a failed pipeline run.

## Step 5: Roll back a refresh

Start a refresh to a version 3, then decide halfway that it is bad:

```bash
aws ec2 create-launch-template-version --launch-template-name dop-lt --version-description v3 --source-version 1 \
  --launch-template-data "{\"UserData\":\"$(ud v3)\",\"TagSpecifications\":[{\"ResourceType\":\"instance\",\"Tags\":[{\"Key\":\"release\",\"Value\":\"v3\"}]}]}" >/dev/null
aws autoscaling start-instance-refresh --auto-scaling-group-name dop-fleet \
  --desired-configuration '{"LaunchTemplate":{"LaunchTemplateName":"dop-lt","Version":"3"}}' \
  --preferences '{"MinHealthyPercentage":50,"InstanceWarmup":60,"SkipMatching":true,"CheckpointPercentages":[50,100],"CheckpointDelay":600}'
```

Wait until `st` shows the refresh at its 50% checkpoint (one `v3` instance), then:

```bash
aws autoscaling rollback-instance-refresh --auto-scaling-group-name dop-fleet
for i in $(seq 1 30); do st; show; echo ---; case "$(st)" in RollbackSuccessful*|RollbackFailed*) break;; esac; sleep 30; done
```

The status goes `RollbackInProgress`, then `RollbackSuccessful`, and the `v3` instance is replaced by one launched from the previous configuration. With `"AutoRollback": true` and CloudWatch alarms in the preferences (`"AlarmSpecification"`), the group rolls back by itself when an alarm fires during the refresh.

## Check your work

- The first refresh paused at 50% and finished with two `v2` instances.
- The repeated refresh replaced nothing because of skip matching.
- The rollback removed the `v3` instance and the refresh ended `RollbackSuccessful`.

## Clean up

```bash
aws autoscaling delete-auto-scaling-group --auto-scaling-group-name dop-fleet --force-delete
sleep 60; show
aws ec2 delete-launch-template --launch-template-name dop-lt --query LaunchTemplate.LaunchTemplateName --output text
```

`--force-delete` terminates the instances with the group. `show` prints nothing (or `shutting-down` lines) when they are going.

## Troubleshooting

- **`start-instance-refresh` fails with `InstanceRefreshInProgress`:** wait for the current refresh to finish, or cancel it with `aws autoscaling cancel-instance-refresh --auto-scaling-group-name dop-fleet`.
- **`rollback-instance-refresh` says there is nothing to roll back:** the refresh already finished; increase `CheckpointDelay` and try Step 5 again.
- **`AutoRollback` or `rollback-instance-refresh` is rejected as not supported:** the group uses `$Latest` or `$Default`, or the launch template uses a `resolve:ssm:` image ID. Recreate them as in Steps 1 and 2 (a fixed AMI ID and `Version=1`).
- **Instances do not launch:** check the group's **Activity** tab in **EC2 > Auto Scaling groups**; a common cause is a subnet with no free IP addresses or an instance type not offered in that Availability Zone.
