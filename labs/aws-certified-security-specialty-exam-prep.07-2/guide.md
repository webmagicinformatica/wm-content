# Lab: Alarm on root user sign-in with a metric filter

**Goal**: send CloudTrail events to CloudWatch Logs, turn root user activity into a metric with a metric filter, and raise an alarm that emails you when the root user signs in.

**Where and cost**: your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 15 minutes, plus a short wait for delivery. The first copy of management events in each Region is free in CloudTrail, but a second trail (for example if your organization already has one) is charged. CloudWatch Logs ingestion, one custom metric and one alarm cost very little and may fall in the free tier; check the current pricing pages.

**Before you start**

- Continue with the `scs-lab-alerts` topic and confirmed email from the GuardDuty lab. If you deleted it, create it again (SNS, **Topics**, **Create topic**, Standard, name `scs-lab-alerts`, then an Email subscription you confirm).
- You need the root user's email, password and MFA device for step 4. If your account's root credentials are managed centrally by your organization, you can't sign in as root; use the test in step 2 instead and note it in your results.
- Sign in as an IAM user or role with administrator access, Region **US East (N. Virginia)**.

## Step 1: Send a trail to CloudWatch Logs

If a trail from the logging lab still sends events to a log group, reuse it and skip to step 2. Otherwise:

1. Open the **CloudTrail** console, choose **Trails**, then **Create trail**.
2. **Trail name**: `scs-lab-trail`. **Storage location**: Create new S3 bucket (accept the suggested name).
3. **Log file SSE-KMS encryption**: clear the check box for this lab, to avoid creating a KMS key. (In production, keep it on.)
4. **CloudWatch Logs**: select **Enabled**. **Log group**: New, name `aws-cloudtrail-logs-scs-lab`. **IAM role**: New, role name `CloudTrailRoleForCloudWatchLogs_scs-lab`. Choose **Next**.
5. **Event type**: Management events only, **Read** and **Write**. Choose **Next**, then **Create trail**.

A trail created in the console logs all Regions by default. That matters, because root sign-in events are not always recorded in the Region you are looking at.

CloudShell check:

```bash
aws cloudtrail get-trail-status --name scs-lab-trail \
  --query '{logging:IsLogging,cwError:LatestCloudWatchLogsDeliveryError}'
```

Expected output: `"logging": true` and `"cwError": null`.

## Step 2: Create the metric filter

1. Open the **CloudWatch** console, choose **Logs**, **Log groups**, and select `aws-cloudtrail-logs-scs-lab`.
2. Choose the **Metric filters** tab, then **Create metric filter**.
3. **Filter pattern**:

   ```text
   { $.userIdentity.type = "Root" && $.userIdentity.invokedBy NOT EXISTS && $.eventType != "AwsServiceEvent" }
   ```

   This matches activity by the root user, but not actions an AWS service performs on its behalf, and not internal service events. Choose **Next**.
4. **Filter name**: `RootActivity`. **Metric namespace**: `SCSLab`. **Metric name**: `RootActivityCount`. **Metric value**: `1`. **Default value**: `0`. Leave **Dimensions** empty. Choose **Next**, then **Create metric filter**.

Test the pattern from CloudShell before you trust it:

```bash
aws logs test-metric-filter \
  --filter-pattern '{ $.userIdentity.type = "Root" && $.userIdentity.invokedBy NOT EXISTS && $.eventType != "AwsServiceEvent" }' \
  --log-event-messages '{"userIdentity":{"type":"Root"},"eventName":"ConsoleLogin","eventType":"AwsConsoleSignIn"}'
```

Expected output: a `matches` list with one entry. An empty list means the pattern is wrong.

## Step 3: Create the alarm

1. On the **Metric filters** tab, select the `RootActivity` filter and choose **Create alarm**.
2. **Statistic**: Sum. **Period**: 5 minutes.
3. **Threshold type**: Static. **Whenever RootActivityCount is**: Greater/Equal, **than**: `1`.
4. Expand **Additional configuration**. **Datapoints to alarm**: 1 out of 1. **Missing data treatment**: Treat missing data as good (not breaching). Choose **Next**.
5. **Alarm state trigger**: In alarm. **Send a notification to**: Select an existing SNS topic, `scs-lab-alerts`. Choose **Next**.
6. **Alarm name**: `root-activity-alarm`. Choose **Next**, then **Create alarm**.

The alarm shows **Insufficient data** for a few minutes, then **OK**.

CLI equivalent (replace `111122223333` with your account ID):

```bash
aws cloudwatch put-metric-alarm --alarm-name root-activity-alarm \
  --namespace SCSLab --metric-name RootActivityCount \
  --statistic Sum --period 300 --evaluation-periods 1 \
  --threshold 1 --comparison-operator GreaterThanOrEqualToThreshold \
  --treat-missing-data notBreaching \
  --alarm-actions arn:aws:sns:us-east-1:111122223333:scs-lab-alerts
```

## Step 4: Sign in as root and wait for the email

1. In a private browser window, sign in as the root user with its email, password and MFA. Look at the console home page only; don't change anything.
2. Sign out and close the window.
3. Wait. CloudTrail usually delivers events within about 15 minutes. When the event reaches the log group, the metric goes to 1, the alarm changes to **In alarm**, and you receive an email titled *ALARM: "root-activity-alarm" in US East (N. Virginia)*.

## Step 5: Read the alarm history

1. In CloudWatch, choose **Alarms**, `root-activity-alarm`, and the **History** tab. You see the state changes (Insufficient data to OK, OK to In alarm) and the action that published to SNS.
2. From CloudShell:

   ```bash
   aws cloudwatch describe-alarm-history --alarm-name root-activity-alarm \
     --history-item-type StateUpdate --query 'AlarmHistoryItems[].HistorySummary'
   ```

   Expected output: lines such as *Alarm updated from OK to ALARM*.

If no alarm fires, walk the chain: trail status, then events in the log group (search for `Root`), then the metric in the `SCSLab` namespace, then the alarm's dimensions and the topic subscription.

## Check your work

- The alarm went to **In alarm** after the root sign-in, and its history shows the change.
- The alarm email arrived from the `scs-lab-alerts` topic.

## Clean up

1. CloudWatch: delete the alarm `root-activity-alarm` (**Alarms**, select, **Actions**, **Delete**).
2. On the log group's **Metric filters** tab, delete `RootActivity`.
3. Delete the log group `aws-cloudtrail-logs-scs-lab`.
4. CloudTrail: delete `scs-lab-trail`, or if you reused an existing trail, edit it and turn off CloudWatch Logs delivery. Then empty and delete the trail's S3 bucket, and delete the IAM role `CloudTrailRoleForCloudWatchLogs_scs-lab` in the IAM console.
5. Delete the SNS topic `scs-lab-alerts` if you created it for these labs:

   ```bash
   aws sns delete-topic --topic-arn arn:aws:sns:us-east-1:111122223333:scs-lab-alerts
   ```
