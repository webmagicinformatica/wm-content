# Lab: Find sensitive data in S3 with Amazon Macie and route findings with EventBridge

## Goal

Turn on **Amazon Macie**, run a one-time **sensitive data discovery job** on a bucket that holds sample personal data, read the findings, and send them to email automatically with an **EventBridge** rule, the way a security team automates data protection controls.

## Where and cost

- Your own AWS account: the Macie console and AWS CloudShell in us-east-1.
- About 35 minutes.
- Cost: a few cents at most. New Macie accounts get a 30-day free trial for bucket monitoring and automated discovery; the discovery job is charged per GB inspected, and this lab inspects a few KB. **Turn Macie off at the end** (Step 6), or bucket inventory charges start after the trial.

## Before you start

- Watch the lessons "Amazon Macie: discovering sensitive data in S3" and "AWS Security Hub: security standards, findings and automation".
- Sign in as your admin identity in **us-east-1** and open CloudShell.
- The data below is made up. Never upload real personal data to a lab.

## Step 1: A bucket with sample data

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
B=dop-macie-$ACCOUNT
aws s3 mb s3://$B
cat > customers.csv <<'CSV'
name,email,phone,card_number,card_expiry
Asha Rao,asha.rao@example.com,+44 20 7946 0958,4111111111111111,12/29
Ben Ortiz,ben.ortiz@example.com,+1 202 555 0143,5555555555554444,03/28
Chen Wei,chen.wei@example.com,+1 415 555 0199,378282246310005,07/27
CSV
echo "Release notes: nothing sensitive in here." > notes.txt
aws s3 cp customers.csv s3://$B/exports/customers.csv
aws s3 cp notes.txt s3://$B/docs/notes.txt
```

The card numbers are standard test numbers, which pass the checksum Macie uses.

## Step 2: Turn on Macie and an email route for findings

```bash
aws macie2 enable-macie
TOPIC=$(aws sns create-topic --name dop-macie-findings --query TopicArn --output text)
aws sns subscribe --topic-arn $TOPIC --protocol email --notification-endpoint you@example.com
aws sns set-topic-attributes --topic-arn $TOPIC --attribute-name Policy --attribute-value \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"events.amazonaws.com\"},\"Action\":\"sns:Publish\",\"Resource\":\"$TOPIC\"}]}"
aws events put-rule --name dop-macie-high --event-pattern \
  '{"source":["aws.macie"],"detail-type":["Macie Finding"],"detail":{"severity":{"description":["High"]}}}' --query RuleArn --output text
aws events put-targets --rule dop-macie-high --targets "Id=email,Arn=$TOPIC" --query FailedEntryCount
```

Replace `you@example.com` with your email address and confirm the subscription. If `enable-macie` says Macie is already enabled, continue. Macie publishes every finding to EventBridge on the default bus; the rule forwards only high-severity ones. `set-topic-attributes` replaces the topic's default access policy with one that only lets EventBridge publish; that is enough for this lab, but in real work add the EventBridge statement next to the existing owner statements.

## Step 3: Run a one-time discovery job

```bash
JOB=$(aws macie2 create-classification-job --job-type ONE_TIME --name dop-scan-$(date +%s) \
  --s3-job-definition "{\"bucketDefinitions\":[{\"accountId\":\"$ACCOUNT\",\"buckets\":[\"$B\"]}]}" \
  --query jobId --output text)
for i in $(seq 1 60); do S=$(aws macie2 describe-classification-job --job-id $JOB --query jobStatus --output text); echo $S; case $S in RUNNING|IDLE) sleep 30;; *) break;; esac; done
```

The job takes 10 to 20 minutes, even for a few files: Macie queues it, inventories the bucket and then inspects each object. While it runs, open the **Macie** console and look at **Summary** and **S3 buckets**: Macie already reports the bucket's encryption, public access and sharing.

## Step 4: Read the findings

```bash
IDS=$(aws macie2 list-findings --query 'findingIds' --output text)
aws macie2 get-findings --finding-ids $IDS \
  --query 'findings[].[type,severity.description,resourcesAffected.s3Object.key]' --output table
```

You see a finding such as `SensitiveData:S3Object/Multiple` or `SensitiveData:S3Object/Financial`, severity **High**, for `exports/customers.csv`, and nothing for `docs/notes.txt`. In the console, **Findings** shows the details: the types and counts of sensitive data found (credit card numbers, email addresses, phone numbers) and where in the file. Within a few minutes you also receive the EventBridge email with the finding as JSON.

## Step 5: Decide the response

A finding is the start of a response, not the end. For this bucket, the typical automated actions are: tag the object and restrict access to it, move it to a quarantine bucket, or open a ticket for the data owner. Each can hang off the same EventBridge rule with a Lambda function or a Step Functions workflow as the target. Write down which one you would use for an export of customer card data and why.

## Check your work

- The job completed and found sensitive data in `customers.csv` only.
- The finding is High severity and lists credit card numbers among the data types.
- You received the finding by email through EventBridge.

## Clean up

```bash
aws events remove-targets --rule dop-macie-high --ids email
aws events delete-rule --name dop-macie-high
aws sns delete-topic --topic-arn $TOPIC
aws s3 rb s3://$B --force
rm customers.csv notes.txt
aws macie2 disable-macie
```

`disable-macie` turns Macie off in this Region and deletes its findings and job history, which ends all Macie charges. If you want to keep Macie for later labs, keep it on only during the free trial.

## Troubleshooting

- **The job stays `RUNNING` for a long time:** it can take up to about 20 minutes; check `describe-classification-job` for `statistics`.
- **No findings:** the job finished before the upload, or the file was skipped; run a new job.
- **No email:** confirm the subscription, and check that the rule pattern matches the finding's severity (`aws events test-event-pattern` can check it).
- **`AccessDeniedException` on `enable-macie`:** your identity needs `macie2:EnableMacie` and permission to create the Macie service-linked role.
