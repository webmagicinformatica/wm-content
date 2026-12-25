# Lab: Find and fix public access with IAM Access Analyzer, and check a policy before you use it

**Goal:** create an **IAM Access Analyzer** for your account, let it find a resource policy that makes an SQS queue public, fix the policy and watch the finding resolve itself. Then use Access Analyzer **policy validation** to catch mistakes and risky permissions in an IAM policy before it's attached to anything.

**Where and cost:** your own AWS account, in AWS CloudShell and the IAM console, Region us-east-1. About 20 minutes. External access analysis and policy validation are free. A couple of empty SQS queues cost nothing. (Unused access analysis and custom policy checks are paid features; this lab doesn't use them.)

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

## Part 1: Create an analyzer

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
AA=$(aws accessanalyzer list-analyzers --type ACCOUNT --query 'analyzers[0].arn' --output text)
if [ "$AA" = "None" ]; then
  AA=$(aws accessanalyzer create-analyzer --analyzer-name soa-lab-account --type ACCOUNT --query arn --output text); CREATED=yes
else
  CREATED=no
fi
echo "$AA created_by_lab=$CREATED"
```

An analyzer with the **zone of trust** `ACCOUNT` reports any resource in this Region that can be reached from **outside** your account: S3 buckets, IAM roles, KMS keys, Lambda functions, SQS queues, Secrets Manager secrets and more. With AWS Organizations, an `ORGANIZATION` analyzer treats the whole organization as trusted instead. Analyzers are per Region, and each Region can have one account analyzer, so if you kept one from an earlier lab, this lab uses it (`created_by_lab=no`).

## Part 2: Two queues, one of them public by mistake

```bash
PRIV_URL=$(aws sqs create-queue --queue-name soa-lab-orders --query QueueUrl --output text)
PUB_URL=$(aws sqs create-queue --queue-name soa-lab-notifications --query QueueUrl --output text)
cat > own-account.json <<EOF
{"Policy": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT_ID:root\"},\"Action\":\"sqs:SendMessage\",\"Resource\":\"arn:aws:sqs:us-east-1:$ACCOUNT_ID:soa-lab-orders\"}]}"}
EOF
cat > public.json <<EOF
{"Policy": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":\"*\",\"Action\":\"sqs:SendMessage\",\"Resource\":\"arn:aws:sqs:us-east-1:$ACCOUNT_ID:soa-lab-notifications\"}]}"}
EOF
aws sqs set-queue-attributes --queue-url $PRIV_URL --attributes file://own-account.json
aws sqs set-queue-attributes --queue-url $PUB_URL --attributes file://public.json
```

`soa-lab-orders` only lets your own account send. `soa-lab-notifications` was meant to receive messages from an SNS topic, but someone wrote `"Principal": "*"` with no condition: **anyone** with an AWS account can now send messages to it.

## Part 3: Read the finding

Access Analyzer scans when a policy changes; give it a minute or two:

```bash
sleep 90
aws accessanalyzer list-findings --analyzer-arn $AA --filter '{"resource": {"contains": ["soa-lab-"]}}' \
  --query 'findings[].[resourceType, resource, status, isPublic, action[0]]' --output text
```

You see one finding (the filter hides findings for other resources in your account, which you can look at in the console):

```text
AWS::SQS::Queue  arn:aws:sqs:us-east-1:...:soa-lab-notifications  ACTIVE  True  sqs:SendMessage
```

There's no finding for `soa-lab-orders`: access from inside your own account is within the zone of trust.

In the console, open **IAM**, **Access analyzer** (under **Access reports**), choose **Resource analysis** or **External access**, and select `soa-lab-account`. Open the finding: it shows the resource, the external principal (`All principals`), the action and the policy statement that grants it.

## Part 4: Fix the policy

The queue should accept messages only from your SNS topic. Restrict the policy with a condition on `aws:SourceArn`:

```bash
cat > fixed.json <<EOF
{"Policy": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"sns.amazonaws.com\"},\"Action\":\"sqs:SendMessage\",\"Resource\":\"arn:aws:sqs:us-east-1:$ACCOUNT_ID:soa-lab-notifications\",\"Condition\":{\"ArnEquals\":{\"aws:SourceArn\":\"arn:aws:sns:us-east-1:$ACCOUNT_ID:soa-lab-alerts\"}}}]}"}
EOF
aws sqs set-queue-attributes --queue-url $PUB_URL --attributes file://fixed.json
sleep 90
aws accessanalyzer list-findings --analyzer-arn $AA --filter '{"resource": {"contains": ["soa-lab-"]}}' \
  --query 'findings[].[resource, status]' --output text
```

The finding's status is now `RESOLVED`: Access Analyzer re-checked the queue after the change and found no external access. Findings move through three statuses:

- **Active**: needs attention.
- **Archived**: you reviewed it and the access is intended, for example a bucket that must be public. **Archive rules** archive matching future findings automatically.
- **Resolved**: the access was removed.

## Part 5: Validate a policy before using it

Access Analyzer can also check a policy **document** against IAM grammar and best practices. Here is a policy a colleague wants to attach to a deployment role:

```bash
cat > deploy-policy.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "iam:PassRole", "Resource": "*"},
    {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::soa-artifacts"},
    {"Effect": "Allow", "Action": "ec2:StartInstance", "Resource": "*"}
  ]
}
EOF
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY --policy-document file://deploy-policy.json \
  --query 'findings[].[findingType, issueCode]' --output text
```

You see several findings, for example:

- `SECURITY_WARNING  PASS_ROLE_WITH_STAR_IN_RESOURCE`: the role could pass **any** role to a service, which allows privilege escalation.
- `ERROR  INVALID_ACTION`: `ec2:StartInstance` doesn't exist (the action is `ec2:StartInstances`).
Validation doesn't catch everything. The second statement allows `s3:GetObject` on the **bucket** ARN, but the action applies to **objects**, so the resource should be `arn:aws:s3:::soa-artifacts/*`. As written, it grants nothing, and no check reports it. Policy validation finds grammar errors and known risky patterns; testing with the policy simulator or a real call is still needed.

The IAM console runs the same checks while you edit a policy in the JSON editor. In a pipeline, run `validate-policy` before deploying policies and fail the build on errors and security warnings.

## Check your work

- The analyzer reported `soa-lab-notifications` as public for `sqs:SendMessage`, and nothing for `soa-lab-orders`.
- After the fix, the finding's status is `RESOLVED`.
- `validate-policy` reported the `iam:PassRole` security warning and the invalid action.

## Clean up

```bash
aws sqs delete-queue --queue-url $PRIV_URL
aws sqs delete-queue --queue-url $PUB_URL
[ "$CREATED" = yes ] && aws accessanalyzer delete-analyzer --analyzer-name soa-lab-account
rm -f own-account.json public.json fixed.json deploy-policy.json
```

The analyzer is deleted only if this lab created it. Many teams keep an account analyzer running permanently, since external access analysis is free.

## Troubleshooting

- **No finding after 90 seconds**: wait a few more minutes; you can also ask for a rescan with `aws accessanalyzer start-resource-scan --analyzer-arn $AA --resource-arn arn:aws:sqs:us-east-1:$ACCOUNT_ID:soa-lab-notifications`.
- **The finding stays `ACTIVE` after the fix**: check the new policy with `aws sqs get-queue-attributes --queue-url $PUB_URL --attribute-names Policy`, then rescan.
- **`validate-policy` shows different or extra findings**: the checks are updated over time; look for the PassRole warning and the invalid action.
