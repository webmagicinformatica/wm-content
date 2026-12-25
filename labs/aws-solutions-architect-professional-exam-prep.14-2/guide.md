# Lab: A custom Systems Manager Automation runbook with an approval step and rate control

## Goal

Write your own **Systems Manager Automation** runbook that checks a resource, waits for a human **approval**, makes a change through the AWS API and verifies it. Run it once with approval, once with a rejection, and then across several targets with **rate control** so a change rolls out one target at a time.

## Where and cost

- Your own AWS account: AWS CloudShell and the Systems Manager console in us-east-1.
- About 35 minutes.
- Cost: nothing in practice. A few dozen Automation steps on three empty S3 buckets; Automation step charges for this volume are a fraction of a cent at most.

## Before you start

- Watch the lessons "Systems Manager Automation runbooks: AWS-owned and custom, approvals and rate control" and "Safe operational automation: circuit breakers, bulkheads, backoff, load shedding and quotas".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Three buckets without versioning, and your approver ARN

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
for N in 1 2 3; do aws s3 mb s3://sap-runbook-$N-$ACCOUNT; done
CALLER=$(aws sts get-caller-identity --query Arn --output text); echo $CALLER
if [[ $CALLER == *":assumed-role/"* ]]; then
  APPROVER=$(aws iam get-role --role-name $(echo $CALLER | cut -d/ -f2) --query Role.Arn --output text)
else APPROVER=$CALLER; fi
echo $APPROVER
```

The approver is your IAM user ARN, or, if you sign in through IAM Identity Center or another role, the ARN of that role.

## Step 2: Write the runbook

```bash
cat > runbook.yaml <<YAML
schemaVersion: '0.3'
description: Turn on versioning for an S3 bucket after an approval.
parameters:
  BucketName:
    type: String
    description: The bucket to change.
mainSteps:
  - name: ReadCurrentState
    action: aws:executeAwsApi
    inputs:
      Service: s3
      Api: GetBucketVersioning
      Bucket: '{{ BucketName }}'
  - name: Approve
    action: aws:approve
    timeoutSeconds: 3600
    onFailure: Abort
    inputs:
      Message: 'Turn on versioning for {{ BucketName }}?'
      MinRequiredApprovals: 1
      Approvers:
        - $APPROVER
  - name: EnableVersioning
    action: aws:executeAwsApi
    inputs:
      Service: s3
      Api: PutBucketVersioning
      Bucket: '{{ BucketName }}'
      VersioningConfiguration:
        Status: Enabled
  - name: Verify
    action: aws:assertAwsResourceProperty
    inputs:
      Service: s3
      Api: GetBucketVersioning
      Bucket: '{{ BucketName }}'
      PropertySelector: $.Status
      DesiredValues:
        - Enabled
YAML
aws ssm create-document --name SapEnableBucketVersioning --document-type Automation \
  --document-format YAML --content file://runbook.yaml --query DocumentDescription.Status --output text
```

Output: `Creating` (it becomes `Active` in seconds). The first step records the bucket's current versioning response in the execution history (a bucket that never had versioning returns no `Status`). The `{{ BucketName }}` placeholders are filled at run time; `$APPROVER` was filled in by the shell when you wrote the file. Without an `AutomationAssumeRole` parameter, the runbook acts with **your** permissions; in production, give runbooks a dedicated role with only the permissions they need.

## Step 3: Run it and approve

```bash
EX=$(aws ssm start-automation-execution --document-name SapEnableBucketVersioning \
  --parameters BucketName=sap-runbook-1-$ACCOUNT --query AutomationExecutionId --output text)
sleep 10
aws ssm get-automation-execution --automation-execution-id $EX \
  --query 'AutomationExecution.[AutomationExecutionStatus,CurrentStepName]' --output text
```

Output: `Waiting Approve`. The change is paused until a named approver decides. In the console, **Systems Manager > Automation** shows the execution as **Waiting**. Approve it:

```bash
aws ssm send-automation-signal --automation-execution-id $EX --signal-type Approve --payload Comment="Change ticket 42"
sleep 15
aws ssm get-automation-execution --automation-execution-id $EX --query AutomationExecution.AutomationExecutionStatus --output text
aws s3api get-bucket-versioning --bucket sap-runbook-1-$ACCOUNT --query Status --output text
```

Output: `Success` and `Enabled`. Open the execution in the console and read each step's inputs and outputs, including the approval comment: this is the audit trail of the change.

## Step 4: Run it and reject

```bash
EX2=$(aws ssm start-automation-execution --document-name SapEnableBucketVersioning \
  --parameters BucketName=sap-runbook-2-$ACCOUNT --query AutomationExecutionId --output text)
sleep 10
aws ssm send-automation-signal --automation-execution-id $EX2 --signal-type Reject --payload Comment="Not approved"
sleep 10
aws ssm get-automation-execution --automation-execution-id $EX2 --query AutomationExecution.AutomationExecutionStatus --output text
aws s3api get-bucket-versioning --bucket sap-runbook-2-$ACCOUNT --query Status --output text
```

The execution ends as `Failed` (the approval step was rejected and `onFailure: Abort` stopped the runbook), and versioning is unchanged (`None`).

## Step 5: Roll out to several targets with rate control

Run the runbook against buckets 2 and 3, one at a time, stopping at the first error:

```bash
P=$(aws ssm start-automation-execution --document-name SapEnableBucketVersioning \
  --target-parameter-name BucketName \
  --targets Key=ParameterValues,Values=sap-runbook-2-$ACCOUNT,sap-runbook-3-$ACCOUNT \
  --max-concurrency 1 --max-errors 0 --query AutomationExecutionId --output text)
sleep 15
aws ssm describe-automation-executions --filters Key=ParentExecutionId,Values=$P \
  --query 'AutomationExecutionMetadataList[].[AutomationExecutionId,AutomationExecutionStatus,Target]' --output text
```

One child execution is `Waiting` for approval; the second has not started, because `--max-concurrency 1` allows one at a time. Approve the waiting child with `send-automation-signal` (use its ID from the list), wait 15 seconds, list again, and approve the next one. When both have succeeded, the parent execution is `Success`. With `--max-errors 0`, a single failure stops the rest of the rollout: a simple circuit breaker for operational changes.

## Check your work

- Bucket 1 got versioning after an approval; bucket 2 was left unchanged after a rejection.
- The rate-controlled run changed buckets 2 and 3 one after the other.
- Each execution's steps, inputs, outputs and approval comments are visible in **Systems Manager > Automation**.

## Clean up

```bash
for N in 1 2 3; do aws s3 rb s3://sap-runbook-$N-$ACCOUNT --force; done
aws ssm delete-document --name SapEnableBucketVersioning
rm runbook.yaml
```

Automation execution history needs no clean-up; it expires on its own.

## Troubleshooting

- **The status stays `InProgress` instead of `Waiting`:** wait a few more seconds; the first step runs before the approval.
- **`send-automation-signal` fails with `AccessDenied` or the approval is ignored:** the approver in the runbook must match the identity you are signed in as. Print `grep -A1 Approvers runbook.yaml` and compare with `aws sts get-caller-identity`.
- **`InvalidAutomationExecutionParametersException`:** check the bucket name in `--parameters` exists.
- **The rate-controlled children fail at once:** a bucket name in `--targets` is wrong; the parent stops after the first error because `--max-errors` is 0.
