# Lab: Mask email addresses in CloudWatch Logs with a data protection policy

**Goal:** add a data protection policy to a log group so that email addresses in new log events are masked automatically, then prove that only a principal with `logs:Unmask` can see the original value.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) us-east-1. About 15 minutes. A few log events cost a fraction of a cent to store; data protection is charged by the amount of data scanned, which for this lab is tiny. Check the CloudWatch pricing page. The log group keeps data for only 1 day.

**Before you start:** sign in as your admin identity, select **US East (N. Virginia)** and open **AWS CloudShell**. Your admin identity (with `AdministratorAccess`) has `logs:Unmask`.

## Step 1: Create the log group

1. Open **CloudWatch > Logs > Log groups > Create log group**.
2. **Log group name**: `scs-lab-masking`. **Retention setting**: `1 day`. Leave the log class as **Standard** and the KMS key ARN empty.
3. Choose **Create**.

CLI fallback:

```bash
aws logs create-log-group --log-group-name scs-lab-masking
aws logs put-retention-policy --log-group-name scs-lab-masking --retention-in-days 1
```

## Step 2: Add a data protection policy

1. Open the log group `scs-lab-masking` and choose the **Data protection** tab, then **Create policy**. (Console names can change; if you don't see the tab, use the CLI fallback below.)
2. **Managed data identifiers**: search for and select **EmailAddress**.
3. **Audit destination**: leave it empty (no destination). Findings are still counted.
4. Choose **Activate data protection**.

CLI fallback: save the policy and attach it.

```bash
cat > dp-policy.json <<'JSON'
{
  "Name": "scs-lab-mask-emails",
  "Version": "2021-06-01",
  "Statement": [
    {
      "Sid": "audit",
      "DataIdentifier": ["arn:aws:dataprotection::aws:data-identifier/EmailAddress"],
      "Operation": {"Audit": {"FindingsDestination": {}}}
    },
    {
      "Sid": "mask",
      "DataIdentifier": ["arn:aws:dataprotection::aws:data-identifier/EmailAddress"],
      "Operation": {"Deidentify": {"MaskConfig": {}}}
    }
  ]
}
JSON
aws logs put-data-protection-policy --log-group-identifier scs-lab-masking \
  --policy-document file://dp-policy.json
aws logs get-data-protection-policy --log-group-identifier scs-lab-masking
```

The second command prints the policy back, so you know it is attached. The policy only applies to events that arrive after this point.

## Step 3: Send a log event with an email address

```bash
aws logs create-log-stream --log-group-name scs-lab-masking --log-stream-name app-1
aws logs put-log-events --log-group-name scs-lab-masking --log-stream-name app-1 \
  --log-events timestamp=$(date +%s000),message="New sign-up from asha@example.com on plan basic"
```

You should see a JSON response, normally with a `nextSequenceToken` and no `rejectedLogEventsInfo`.

## Step 4: See the masked value, then unmask it

1. In CloudShell, read the event:

```bash
aws logs get-log-events --log-group-name scs-lab-masking --log-stream-name app-1 \
  --query 'events[].message'
```

The email address is replaced by asterisks, for example `New sign-up from ****************** on plan basic`. If you still see it in plain text, wait a few seconds and send a new event: the policy may not have been active yet.

2. In the console, open **CloudWatch > Logs > Log groups > scs-lab-masking > app-1**. The event shows the masked value.
3. Choose **Display > Unmask**. Because your admin identity has `logs:Unmask`, the original address appears. The same works from the CLI:

```bash
aws logs get-log-events --log-group-name scs-lab-masking --log-stream-name app-1 \
  --unmask --query 'events[].message'
```

4. Now prove that unmasking needs the permission. Create a reader role that can read log events but has no `logs:Unmask`:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam create-role --role-name scs-lab-reader --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::${ACCOUNT}:root\"},\"Action\":\"sts:AssumeRole\"}]}"
aws iam put-role-policy --role-name scs-lab-reader --policy-name read-logs --policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["logs:GetLogEvents","logs:DescribeLogStreams"],"Resource":"*"}]}'
sleep 15
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::${ACCOUNT}:role/scs-lab-reader \
  --role-session-name reader --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo "$CREDS" | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo "$CREDS" | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo "$CREDS" | jq -r .SessionToken)
aws logs get-log-events --log-group-name scs-lab-masking --log-stream-name app-1 --query 'events[].message'
aws logs get-log-events --log-group-name scs-lab-masking --log-stream-name app-1 --unmask --query 'events[].message'
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
```

The reader sees the masked message, and the `--unmask` call is refused with an `AccessDeniedException` that mentions `logs:Unmask`. (If the assume-role call fails at first, wait a few seconds for the new role to be ready and run it again.) In a real account, grant `logs:Unmask` to very few roles, such as an incident responder role.

## Step 5: Read the findings metrics

1. Open **CloudWatch > Metrics > All metrics**, choose the **Logs** namespace, then the metrics by **LogGroupName**.
2. Find the data protection metric for `scs-lab-masking` (named `LogEventsWithFindings` at the time of writing; check the name your console shows) and graph it with the statistic **Sum**. You should see a count of 1 or more for the events you sent.
3. Optionally, open the log group's **Data protection** tab, which also summarises findings.

An alarm on this metric is how a team learns that new sensitive data has started to appear in a log.

## Check your work

- The log event shows the email address masked when you read it normally.
- **Display > Unmask** (and `--unmask`) showed the address for your admin identity, which has `logs:Unmask`.
- The `scs-lab-reader` role, without `logs:Unmask`, saw only the masked value and was refused when it tried to unmask.

## Clean up

Make sure you are back on your admin identity (`aws sts get-caller-identity`), then delete the log group (this deletes its data protection policy) and the reader role:

```bash
aws logs delete-log-group --log-group-name scs-lab-masking
aws iam delete-role-policy --role-name scs-lab-reader --policy-name read-logs
aws iam delete-role --role-name scs-lab-reader
rm -f dp-policy.json
```
