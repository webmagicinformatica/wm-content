# Lab: Find personal data in a training data bucket with Amazon Macie

**Goal:** Before data is used to train, fine-tune or ground an AI model, find out whether it holds personal or sensitive information. Put a small customer file in an S3 bucket, run an **Amazon Macie** sensitive data discovery job on it, and read the findings: what kind of sensitive data, where, and how much. Then decide what should happen to the file before any model sees it.

**Where and cost:** Your own AWS account, in AWS CloudShell and the Amazon Macie console, in US East (N. Virginia) `us-east-1`. The lab takes about 30 minutes, mostly waiting for the job. New Macie accounts get a **30-day free trial** of bucket monitoring and **automated sensitive data discovery**, which Macie turns on for new accounts and which samples objects in all your buckets. The trial is per account and Region: if you used Macie here before, bucket monitoring costs about US$0.10 per bucket per month, prorated, until you disable it. The one-time job you run is charged per GB inspected (about US$1 per GB at the time of writing); this file is a few KB, so it costs far less than a cent. You **disable Macie** at the end so nothing keeps running after the trial.

## Before you start

- Sign in as your admin user, not the root user.
- Check that the Region selector in the console's top bar shows **US East (N. Virginia)**.
- Open **CloudShell** from the console's top bar.
- Macie isn't available on accounts created with the simplified **Sign up for AWS (new)** flow. If Macie's console says it isn't supported for your account, read through the steps without running them, or use an account created with the standard sign-up.
- If you already use Macie in this account for real work, skip the "disable Macie" step at the end and only delete the lab bucket.
- All the people, numbers and addresses in the file are made up.

## Step 1: A bucket with a customer file

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET=aif-macie-lab-$ACCOUNT_ID
aws s3 mb s3://$BUCKET
cat > customers.csv <<'EOF'
customer_id,full_name,email,phone,credit card number,street address,feedback
1001,Maria Fernandes,maria.fernandes@example.com,+1-206-555-0142,4532015112830366,742 Evergreen Terrace Springfield,The new app is much faster.
1002,Kenji Watanabe,kenji.w@example.com,+1-312-555-0199,4539148803436467,1600 Lakeshore Drive Chicago,Delivery was late twice.
1003,Amara Okafor,amara.o@example.com,+1-415-555-0123,4716108999716531,55 Market Street San Francisco,Great support from the chat team.
EOF
aws s3 cp customers.csv s3://$BUCKET/training/customers.csv
echo $BUCKET
```

Imagine a team wants to fine-tune a model on customer feedback. The `feedback` column is what they need; the other columns are personal data they don't.

## Step 2: Turn on Macie

```bash
aws macie2 enable-macie
aws macie2 get-macie-session --query status --output text
```

Output: `ENABLED`. Macie now builds an inventory of your S3 buckets: it shows each bucket's encryption, public access and sharing settings. In the console, open **Amazon Macie**, then **S3 buckets**: your buckets appear within a few minutes.

## Step 3: Run a sensitive data discovery job

```bash
JOB=$(aws macie2 create-classification-job --job-type ONE_TIME --name aif-training-data-scan \
  --s3-job-definition "{\"bucketDefinitions\": [{\"accountId\": \"$ACCOUNT_ID\", \"buckets\": [\"$BUCKET\"]}]}" \
  --query jobId --output text)
echo $JOB
until s=$(aws macie2 describe-classification-job --job-id $JOB --query jobStatus --output text); \
  [ "$s" = COMPLETE ] || [ "$s" = CANCELLED ] || [ "$s" = USER_PAUSED ] || [ "$s" = PAUSED ] || [ "$s" = IDLE ] || [ -z "$s" ]; do echo "$(date +%T) $s"; sleep 60; done; echo $s
```

The job uses Macie's **recommended** set of **managed data identifiers**: built-in detectors for credit card numbers, bank accounts, credentials, government IDs and more. Detectors for names, street addresses and phone numbers exist too, but aren't in the recommended set; a job includes them only if you choose them (for example with `--managed-data-identifier-selector ALL`). It usually takes 10 to 20 minutes, even for one small file, because Macie starts up resources for each job. The status goes from `RUNNING` to `COMPLETE`.

## Step 4: Read the findings

Wait two or three minutes after the job completes for findings to appear, then:

```bash
IDS=$(aws macie2 list-findings --finding-criteria "{\"criterion\": {\"classificationDetails.jobId\": {\"eq\": [\"$JOB\"]}}}" \
  --query findingIds --output text)
aws macie2 get-findings --finding-ids $IDS \
  --query 'findings[].{type: type, severity: severity.description, object: resourcesAffected.s3Object.key, detections: classificationDetails.result.sensitiveData[].detections[].[type, count]}'
```

You see one finding for `training/customers.csv`, of the type `SensitiveData:S3Object/Financial`, with the severity **High**. The detections list what was found and how many times: `CREDIT_CARD_NUMBER` with count 3. Macie found the card numbers because the column header "credit card number" is a keyword next to them.

In the console, open **Amazon Macie > Findings** and choose the finding. The panel shows the bucket, the object and each type of sensitive data. Choose the number next to a detection type to see **where** in the file it is (for a CSV, the column and row).

## Step 5: Decide what to do with the file

Write down your recommendation. Good answers include:

- **Remove or mask** the personal columns before training: the model needs `feedback`, not names or card numbers. A model trained on personal data can repeat it in its answers, and you may not have consent to use it that way.
- **Restrict access** to the raw bucket with IAM and keep it encrypted; give the training job only the cleaned copy.
- **Repeat the scan** on a schedule, or rely on Macie's automated discovery, so new files are checked too.
- **Keep a record** (data lineage) of which data went into which model, for audits.

Macie finds sensitive data **in S3**. For text passing through an AI application at run time, you'd use Amazon Comprehend's PII detection or a Bedrock guardrail's sensitive information filter instead.

## Check your work

- The Macie job reached `COMPLETE`.
- A finding for `training/customers.csv` lists credit card numbers (count 3) and its severity.
- You wrote down at least two actions to take before the file is used for training.

## Clean up

```bash
aws s3 rb s3://$BUCKET --force
aws macie2 disable-macie
rm -f customers.csv
```

`disable-macie` turns Macie off in this Region and deletes its findings, jobs and settings, so nothing is charged after the free trial. Skip it if you use Macie for real work, and delete only the bucket.

## Troubleshooting

- **`enable-macie` fails with `ConflictException`**: Macie is already on in this account; carry on, and think about whether to disable it at the end.
- **The job stays `RUNNING` for more than 30 minutes**: check it in the console under **Jobs**; small jobs occasionally queue. Wait, or cancel it with `aws macie2 update-classification-job --job-id $JOB --job-status CANCELLED` and create it again.
- **`list-findings` returns nothing**: findings appear a few minutes after the job completes; wait and run it again.
- **`get-findings` fails with a parameter error**: `IDS` is empty; run the `list-findings` command again first.
- **No credit card detections**: Macie needs a keyword such as "credit card" near the number, which is why the column header says so, and it ignores well-known test card numbers.
