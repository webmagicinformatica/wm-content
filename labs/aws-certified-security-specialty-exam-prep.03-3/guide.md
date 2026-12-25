# Lab: Prevent the confused deputy with an external ID and source conditions

**Goal:** see the **confused deputy** problem and its two standard fixes. First, a role for a third-party vendor that can only be assumed with the right **external ID** (`sts:ExternalId`). Second, a resource policy that lets an AWS service act for **one specific source** only (`aws:SourceArn` and `aws:SourceAccount`), so another customer's resource can't trick the service into using your permissions.

**Where and cost:** your own AWS account, in AWS CloudShell, Region us-east-1. About 20 minutes. IAM and STS are free; an SNS topic, an SQS queue and a few messages cost nothing noticeable.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

In real life, the vendor is in **another** AWS account. Here your own account plays the vendor, because a second account isn't needed to see how the checks work.

## Part 1: The problem

A monitoring vendor asks every customer to create a role that the vendor's account may assume. Each customer types the role ARN into the vendor's web console. What stops customer B from typing **customer A's** role ARN? The vendor's account is trusted by both roles, so the vendor would assume A's role on B's behalf: the vendor is the **deputy**, confused into using authority it was given for someone else.

The fix: the vendor gives each customer a unique, unguessable **external ID** and always passes the ID of the customer making the request. Customer A's role accepts only A's ID.

## Part 2: A vendor role that requires an external ID

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
EXT_ID=$(python3 -c "import uuid; print(uuid.uuid4())")
echo "external ID the vendor gave you: $EXT_ID"
cat > vendor-trust.json <<EOF
{"Version": "2012-10-17", "Statement": [{
  "Effect": "Allow",
  "Principal": {"AWS": "arn:aws:iam::$ACCOUNT_ID:root"},
  "Action": "sts:AssumeRole",
  "Condition": {"StringEquals": {"sts:ExternalId": "$EXT_ID"}}
}]}
EOF
ROLE_ARN=$(aws iam create-role --role-name scs-lab-vendor-monitoring --assume-role-policy-document file://vendor-trust.json \
  --query Role.Arn --output text)
aws iam attach-role-policy --role-name scs-lab-vendor-monitoring --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
sleep 10
```

The principal would normally be the vendor's account ID; here it's yours.

## Part 3: Assume it with and without the external ID

```bash
aws sts assume-role --role-arn $ROLE_ARN --role-session-name no-id --query AssumedRoleUser.Arn --output text
aws sts assume-role --role-arn $ROLE_ARN --role-session-name wrong-id --external-id 1234-guessed \
  --query AssumedRoleUser.Arn --output text
aws sts assume-role --role-arn $ROLE_ARN --role-session-name right-id --external-id $EXT_ID \
  --query AssumedRoleUser.Arn --output text
```

The first two fail with `AccessDenied ... is not authorized to perform: sts:AssumeRole`; the third returns an assumed-role ARN ending in `right-id`. The external ID isn't a secret password (the vendor stores it, and it appears in CloudTrail). It's a **per-customer identifier** that the vendor must send, and that only the right customer's role accepts. The vendor must generate it, not let customers choose it, so that one customer can't reuse another's.

Find the evidence in CloudTrail (it can take a few minutes to appear):

```bash
sleep 120
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRole --start-time $(date -u -d '-30 min' +%FT%TZ) --max-items 50 \
  --query 'Events[].CloudTrailEvent' --output text | tr '\t' '\n' | python3 -c "
import sys, json
for line in sys.stdin:
    if not line.strip(): continue
    e = json.loads(line); p = e.get('requestParameters') or {}
    if 'scs-lab-vendor-monitoring' in p.get('roleArn', ''):
        print(p.get('roleSessionName'), e.get('errorCode', 'success'), 'externalId' in p)"
```

You see three lines, newest first:

```text
right-id success True
wrong-id AccessDenied True
no-id AccessDenied False
```

 CloudTrail records the failed attempts too, and whether an external ID was sent, even on a denied call.

## Part 4: The same problem with AWS services

AWS services act as deputies too. An SNS topic delivering to your SQS queue is the service `sns.amazonaws.com` calling `sqs:SendMessage`. A queue policy that trusts the **service** alone would accept messages from **any** customer's SNS topic. Make the queue accept only your topic:

```bash
TOPIC_ARN=$(aws sns create-topic --name scs-lab-alerts --query TopicArn --output text)
Q_URL=$(aws sqs create-queue --queue-name scs-lab-alerts-inbox --query QueueUrl --output text)
Q_ARN=arn:aws:sqs:us-east-1:$ACCOUNT_ID:scs-lab-alerts-inbox
cat > qpolicy.json <<EOF
{"Policy": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"sns.amazonaws.com\"},\"Action\":\"sqs:SendMessage\",\"Resource\":\"$Q_ARN\",\"Condition\":{\"ArnEquals\":{\"aws:SourceArn\":\"$TOPIC_ARN\"},\"StringEquals\":{\"aws:SourceAccount\":\"$ACCOUNT_ID\"}}}]}"}
EOF
aws sqs set-queue-attributes --queue-url $Q_URL --attributes file://qpolicy.json
sleep 60  # a new queue policy can take up to a minute to apply
aws sns subscribe --topic-arn $TOPIC_ARN --protocol sqs --notification-endpoint $Q_ARN --query SubscriptionArn --output text
aws sns publish --topic-arn $TOPIC_ARN --message "from the right topic" --query MessageId --output text
sleep 5
python3 - "$Q_URL" <<'PY'
import json, sys
import boto3
sqs, url = boto3.client("sqs", region_name="us-east-1"), sys.argv[1]
for m in sqs.receive_message(QueueUrl=url, WaitTimeSeconds=5).get("Messages", []):
    print(json.loads(m["Body"])["Message"])
    sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])  # so it isn't counted again below
PY
```

Output: `from the right topic`. The script deletes the message after reading it. Now a second topic, standing in for someone else's, tries to deliver:

```bash
OTHER_ARN=$(aws sns create-topic --name scs-lab-someone-else --query TopicArn --output text)
aws sns subscribe --topic-arn $OTHER_ARN --protocol sqs --notification-endpoint $Q_ARN --query SubscriptionArn --output text
aws sns publish --topic-arn $OTHER_ARN --message "from another topic" --query MessageId --output text
sleep 10
aws sqs receive-message --queue-url $Q_URL --wait-time-seconds 5 --query 'length(Messages || `[]`)'
```

Output: `0`. SNS accepted the publish, but SQS refused the delivery, because `aws:SourceArn` didn't match. The service could not be used as a deputy.

Rules of thumb:

- When a resource policy trusts a **service principal**, add `aws:SourceArn` (most specific) or `aws:SourceAccount`.
- When a role is assumed by a **third party** for many customers, require `sts:ExternalId`.
- For roles that **services** assume, AWS recommends `aws:SourceArn` and `aws:SourceAccount` in the trust policy too.

## Check your work

- `assume-role` failed without the external ID and with a wrong one, and worked with the right one.
- The queue received the message from `scs-lab-alerts` and nothing from `scs-lab-someone-else`.

## Clean up

```bash
aws sns delete-topic --topic-arn $TOPIC_ARN
aws sns delete-topic --topic-arn $OTHER_ARN
aws sqs delete-queue --queue-url $Q_URL
aws iam detach-role-policy --role-name scs-lab-vendor-monitoring --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
aws iam delete-role --role-name scs-lab-vendor-monitoring
rm -f vendor-trust.json qpolicy.json
```

Deleting a topic also deletes its subscriptions.

## Troubleshooting

- **The third `assume-role` also fails**: the role is a few seconds old; wait 10 seconds and try again. Check `$EXT_ID` is still set with `echo $EXT_ID`.
- **The CloudTrail script prints nothing**: events can take up to 15 minutes to appear in `lookup-events`; try again later. AWS services that assume roles in your account also create `AssumeRole` events; if there are many, raise `--max-items`.
- **The first message doesn't arrive**: SNS doesn't retry a delivery that SQS refused, so if the policy wasn't active yet the message is lost. Wait a minute and publish again. Also check the queue policy names the topic ARN exactly: `aws sqs get-queue-attributes --queue-url $Q_URL --attribute-names Policy`.
- **The script prints nothing**: the message hadn't arrived yet; wait a few seconds and run it again.
