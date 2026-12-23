# Lab: Create a protected CloudTrail trail and query it with Athena

**Goal:** create a multi-Region trail that encrypts its logs with your own KMS key and signs them with digest files, prove the logs are intact with `validate-logs`, and query recent events with Amazon Athena.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 25 minutes of work, plus waiting time for log delivery. The first copy of management events in a trail has no CloudTrail charge. You pay a small amount for one customer managed KMS key (billed monthly, prorated, until it is deleted), KMS requests, a few kilobytes of S3 storage, and the data Athena scans. Check the current pricing pages; if you clean up the same day, the total is normally a few cents.

**Before you start**

- Sign in as an IAM Identity Center user or IAM user with administrator permissions (not the root user).
- Pick a short suffix to keep bucket names unique, for example your initials and four digits: `<your-initials>-4821`.
- Open CloudShell from the console toolbar and make sure the Region selector shows us-east-1.

## Step 1: Create the trail

1. Open **CloudTrail > Trails > Create trail**.
2. **Trail name:** `scs-lab-trail`.
3. **Storage location:** **Create new S3 bucket**. **Trail log bucket and folder:** `scs-lab-trail-<your-initials>-4821`.
4. **Log file SSE-KMS encryption:** **Enabled**. **Customer managed AWS KMS key:** **New**. **AWS KMS alias:** `scs-lab-trail-key`. The console writes a key policy that lets CloudTrail encrypt with this key.
5. **Additional settings > Log file validation:** **Enabled**.
6. Leave **SNS notification delivery** and **CloudWatch Logs** turned off. Choose **Next**.
7. **Event type:** **Management events** only. **API activity:** **Read** and **Write**. Choose **Next**, review, then **Create trail**.

A trail created in the console is multi-Region by default. Confirm it in CloudShell:

```bash
aws cloudtrail describe-trails --trail-name-list scs-lab-trail \
  --query 'trailList[0].[IsMultiRegionTrail,LogFileValidationEnabled,KmsKeyId,S3BucketName]'
```

Expected output: `true`, `true`, the ARN of your new key, and your bucket name.

## Step 2: Make some activity and find the files

1. In CloudShell, create and delete a bucket so there is something to find:

```bash
aws s3 mb s3://scs-lab-activity-<your-initials>-4821 --region us-east-1
aws s3 rb s3://scs-lab-activity-<your-initials>-4821
```

You should see `make_bucket:` and then `remove_bucket:` with the bucket name.

2. Wait about 15 minutes. CloudTrail usually delivers log files within minutes.
3. Open **S3 > Buckets > scs-lab-trail-<your-initials>-4821** and browse to `AWSLogs/111122223333/CloudTrail/us-east-1/` and the folders for today's date. You should see `.json.gz` log files. In **Properties** of one file, **Server-side encryption** shows **AWS-KMS** with your key.
4. Browse to `AWSLogs/111122223333/CloudTrail-Digest/us-east-1/`. Digest files are delivered **once an hour**, so this folder can be empty for up to an hour after you created the trail. If it is empty, do Step 4 now and come back to Step 3.

(Your own 12-digit account ID replaces `111122223333`.)

## Step 3: Validate the logs

In CloudShell, get the trail ARN and validate everything since you created it. Set the start time to a few minutes before you created the trail, in UTC:

```bash
TRAIL_ARN=$(aws cloudtrail describe-trails --trail-name-list scs-lab-trail \
  --query 'trailList[0].TrailARN' --output text)

aws cloudtrail validate-logs --trail-arn "$TRAIL_ARN" \
  --start-time 2026-12-22T09:00:00Z --verbose
```

Expected output: a line for each file checked, then a summary that reports your digest files as valid and your log files as valid, for example `2/2 digest files valid` and `14/14 log files valid`. If it says no digest files were found, wait until the first hourly digest arrives and run it again.

This proves that no log file was changed or deleted after CloudTrail delivered it. It does not stop anyone from deleting files; bucket policies and Object Lock do that.

## Step 4: Query the trail with Athena

1. Create a bucket for Athena query results:

```bash
aws s3 mb s3://scs-lab-athena-results-<your-initials>-4821 --region us-east-1
```

2. Open **CloudTrail > Event history** and choose **Create Athena table**. **Storage location:** choose `scs-lab-trail-<your-initials>-4821`. Note the table name the dialog shows, for example `cloudtrail_logs_scs_lab_trail_<your_initials>_4821`, and choose **Create table**.
3. Open **Athena > Query editor**. If prompted, choose **Edit settings** (or **Settings > Manage**) and set **Location of query result** to `s3://scs-lab-athena-results-<your-initials>-4821/`, then **Save**.
4. In the editor, choose **Database:** `default`, and run (use your table name):

```sql
SELECT eventtime, eventname, sourceipaddress
FROM cloudtrail_logs_scs_lab_trail_<your_initials>_4821
ORDER BY eventtime DESC
LIMIT 10;
```

Expected result: ten rows of your most recent events, including `CreateBucket` and `DeleteBucket` from Step 2 and the CloudShell IP address. Athena can read the encrypted files because your administrator identity is allowed to use the KMS key through the key policy.

Under the results, note **Data scanned**: this is what Athena bills for.

## Step 5: Note the cost

Write down the three things that cost money in this lab: the **KMS key** (monthly, prorated, until deleted), **S3 storage** for logs and query results, and **Athena data scanned**. On a real trail, data events and long retention add more.

## Check your work

- `validate-logs` reports valid log files and valid digest files for your trail.
- The Athena query returns your recent events, with `eventname` and `sourceipaddress` filled in.

## Clean up

The next lab does not use this trail, so remove everything:

1. **Athena:** run `DROP TABLE cloudtrail_logs_scs_lab_trail_<your_initials>_4821;` in the query editor.
2. **Trail:** **CloudTrail > Trails**, select `scs-lab-trail`, **Delete**. Or in CloudShell: `aws cloudtrail delete-trail --name scs-lab-trail`.
3. **Buckets:** empty and delete both buckets:

```bash
aws s3 rb s3://scs-lab-trail-<your-initials>-4821 --force
aws s3 rb s3://scs-lab-athena-results-<your-initials>-4821 --force
```

4. **KMS key:** schedule it for deletion with the shortest waiting period, 7 days:

```bash
KEY_ID=$(aws kms describe-key --key-id alias/scs-lab-trail-key \
  --query KeyMetadata.KeyId --output text)
aws kms schedule-key-deletion --key-id "$KEY_ID" --pending-window-in-days 7
```

Expected output: the key ID, `"KeyState": "PendingDeletion"` and the deletion date. Or use **KMS > Customer managed keys**, select the key, **Key actions > Schedule key deletion**, waiting period `7`. Delete the alias too if you want: `aws kms delete-alias --alias-name alias/scs-lab-trail-key`.
