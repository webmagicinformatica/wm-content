# Lab: Patch Manager with a custom baseline, a patch group and a maintenance window

## Goal

Patch EC2 instances the way an operations team does at scale: define a **custom patch baseline**, attach it to a **patch group** through a tag, scan for missing patches, then install them inside a **maintenance window** with rate control, and read the compliance result.

## Where and cost

- Your own AWS account: AWS CloudShell and the Systems Manager console in us-east-1, default VPC.
- About 45 minutes (part of it waiting for the window).
- Cost: a few cents. One `t3.micro` instance for under an hour (about US$0.01 an hour, or covered by free plan credits). Patch Manager, Run Command and maintenance windows have no extra charge for EC2 instances.

## Before you start

- Watch the lessons "AWS Systems Manager: managed nodes, Session Manager, Run Command and Parameter Store" and "Patch Manager, State Manager and maintenance windows".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A managed instance in a patch group

```bash
aws iam create-role --role-name dop-patch-ec2 --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ec2.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name dop-patch-ec2 --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam create-instance-profile --instance-profile-name dop-patch-ec2 >/dev/null
aws iam add-role-to-instance-profile --instance-profile-name dop-patch-ec2 --role-name dop-patch-ec2
sleep 15
I=$(aws ec2 run-instances --instance-type t3.micro \
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --iam-instance-profile Name=dop-patch-ec2 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=dop-patch-1},{Key=Patch Group,Value=dop-web}]' \
  --query 'Instances[0].InstanceId' --output text); echo $I
```

The tag key **`Patch Group`** (with the space) is what Patch Manager uses to pick a baseline. The instance has no inbound ports open; Systems Manager reaches it through the agent's outbound connection. Wait until it is managed (two to three minutes):

```bash
aws ssm describe-instance-information --filters Key=InstanceIds,Values=$I \
  --query 'InstanceInformationList[0].PingStatus' --output text
```

Repeat until it prints `Online`.

## Step 2: A custom baseline for the patch group

```bash
BL=$(aws ssm create-patch-baseline --name dop-al2023-baseline --operating-system AMAZON_LINUX_2023 \
  --approval-rules 'PatchRules=[{PatchFilterGroup={PatchFilters=[{Key=CLASSIFICATION,Values=[Security]},{Key=SEVERITY,Values=[Critical,Important]}]},ApproveAfterDays=7}]' \
  --description "Security patches, Critical and Important, 7 days after release" --query BaselineId --output text)
aws ssm register-patch-baseline-for-patch-group --baseline-id $BL --patch-group dop-web
echo $BL
```

The baseline approves Critical and Important security updates seven days after release: long enough for problems to surface elsewhere, short enough for compliance. Instances tagged `Patch Group = dop-web` now use it instead of the default baseline.

## Step 3: Scan first

```bash
CMD=$(aws ssm send-command --document-name AWS-RunPatchBaseline --targets Key=tag:Patch\ Group,Values=dop-web \
  --parameters Operation=Scan --query Command.CommandId --output text)
sleep 5; aws ssm wait command-executed --command-id $CMD --instance-id $I
aws ssm list-command-invocations --command-id $CMD --query 'CommandInvocations[].Status' --output text
aws ssm describe-instance-patch-states --instance-ids $I \
  --query 'InstancePatchStates[0].[BaselineId,PatchGroup,InstalledCount,MissingCount,Operation]' --output text
```

The command shows `Success`; the patch state names your baseline, the patch group `dop-web`, and the counts of installed and missing patches. On an instance launched from the latest Amazon Linux 2023 AMI, `MissingCount` is usually `0`: the AMI already contains every update in its release, and your baseline only approves security updates seven days after release. That is the expected result; in a real fleet, older instances show missing patches here. A scan changes nothing on the instance either way.

## Step 4: Install in a maintenance window

Create a one-time window that opens in about 10 minutes:

```bash
AT=$(date -u -d '+10 minutes' +%Y-%m-%dT%H:%M:00)
MW=$(aws ssm create-maintenance-window --name dop-patch-window --schedule "at($AT)" \
  --duration 1 --cutoff 0 --no-allow-unassociated-targets --query WindowId --output text)
TGT=$(aws ssm register-target-with-maintenance-window --window-id $MW --resource-type INSTANCE \
  --targets "Key=tag:Patch Group,Values=dop-web" --query WindowTargetId --output text)
aws ssm register-task-with-maintenance-window --window-id $MW --task-type RUN_COMMAND \
  --task-arn AWS-RunPatchBaseline --targets Key=WindowTargetIds,Values=$TGT \
  --max-concurrency 1 --max-errors 0 --priority 1 \
  --task-invocation-parameters '{"RunCommand":{"Parameters":{"Operation":["Install"],"RebootOption":["RebootIfNeeded"]}}}' \
  --query WindowTaskId --output text
echo "window opens at $AT UTC"
```

`--max-concurrency 1` patches one instance at a time and `--max-errors 0` stops at the first failure, so a bad patch cannot take down a whole fleet. Wait until the window has run (about 15 minutes), then:

```bash
aws ssm describe-maintenance-window-executions --window-id $MW --query 'WindowExecutions[].[Status,StartTime]' --output text
aws ssm describe-instance-patch-states --instance-ids $I \
  --query 'InstancePatchStates[0].[InstalledCount,MissingCount,Operation,OperationEndTime]' --output text
```

The window execution is `SUCCESS`, the operation is `Install` and `MissingCount` is `0`. If the scan found nothing missing, the install run still applies the baseline, reports `Install`, and records the instance as compliant; it just has nothing to install.

## Step 5: Read compliance

Open **Systems Manager > Patch Manager > Compliance reporting** (or **Dashboard**). The instance shows **Compliant** against `dop-al2023-baseline`. In a fleet, this view and the **Compliance** page answer the auditor's question "which nodes are missing which patches" in one place.

## Check your work

- The instance uses `dop-al2023-baseline` through its `Patch Group` tag.
- The scan reported the instance's patch state (usually 0 missing on a current AMI) without installing anything.
- The maintenance window ran the `Install` operation, and the instance is compliant.

## Clean up

```bash
aws ec2 terminate-instances --instance-ids $I >/dev/null
aws ssm delete-maintenance-window --window-id $MW >/dev/null
aws ssm deregister-patch-baseline-for-patch-group --baseline-id $BL --patch-group dop-web >/dev/null
aws ssm delete-patch-baseline --baseline-id $BL >/dev/null
aws ec2 wait instance-terminated --instance-ids $I
aws iam remove-role-from-instance-profile --instance-profile-name dop-patch-ec2 --role-name dop-patch-ec2
aws iam delete-instance-profile --instance-profile-name dop-patch-ec2
aws iam detach-role-policy --role-name dop-patch-ec2 --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role --role-name dop-patch-ec2
```

## Troubleshooting

- **`PingStatus` stays empty:** the instance cannot reach Systems Manager. Use a default VPC subnet (it has internet access) and check the instance profile is attached.
- **The window execution shows no task invocations:** the target did not match; the tag key must be exactly `Patch Group`.
- **`ValidationException` on the schedule:** the `at()` time must be in the future and in UTC; run the `AT=` line again just before creating the window.
