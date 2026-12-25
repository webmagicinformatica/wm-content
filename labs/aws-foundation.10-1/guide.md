# Lab: Create a CloudWatch alarm with an email alert and find the change in CloudTrail

**Goal**: create a CloudWatch alarm on your account's estimated charges that emails you through an SNS topic, force it into the ALARM state to test the email, find your own API calls in CloudTrail Event history, and run a CloudWatch Logs Insights query.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 30 minutes. One standard alarm, one topic with an email subscription and CloudTrail Event history stay within the free allowances; a Logs Insights query is charged by the data it scans, which is tiny here. Nothing is charged by the hour.

**Before you start**

- Billing metrics exist only in **US East (N. Virginia)** `us-east-1`, and an alarm can only notify a topic in its own Region. Switch the console Region to **US East (N. Virginia)** and do the whole lab there.
- Turning on billing alerts needs the root user or an IAM identity with billing access.

## Turn on billing alerts

1. Open **Billing and Cost Management > Billing preferences**.
2. Under **Alert preferences**, choose **Edit**, tick **Receive CloudWatch billing alerts** and choose **Update**. This cannot be turned off later, and it costs nothing.
3. The `EstimatedCharges` metric can take up to a few hours to appear the first time. If it is not there yet when you reach step 8, use the CLI fallback, which works before any data exists.

## Create the topic and confirm the email

4. Open **Simple Notification Service > Topics > Create topic**. Type **Standard**, Name `lab-alerts`, then **Create topic**.
5. On the topic, choose **Create subscription**. Protocol **Email**, Endpoint your own email address. Choose **Create subscription**.
6. Open the email from AWS Notifications and choose **Confirm subscription**. Back on the topic, the status changes from **Pending confirmation** to **Confirmed** (refresh the page).

## Create the billing alarm

7. Open **CloudWatch > Alarms > All alarms** and choose **Create alarm**, then **Select metric**.
8. Choose **Billing > Total Estimated Charge**, tick the row with currency **USD**, and choose **Select metric**.
9. Set:
   - Statistic: **Maximum**; Period: **6 hours**
   - Threshold type: **Static**; Whenever EstimatedCharges is **Greater** than `5` (USD)
10. Choose **Next**. Under **Notification**, Alarm state trigger **In alarm**, **Select an existing SNS topic**, `lab-alerts`. Choose **Next**.
11. Alarm name: `lab-billing-alarm`. Choose **Next**, then **Create alarm**. The alarm starts in **Insufficient data** or **OK**.

CLI fallback in CloudShell:

```bash
TOPIC=$(aws sns list-topics --region us-east-1 --query "Topics[?ends_with(TopicArn, ':lab-alerts')].TopicArn" --output text)
aws cloudwatch put-metric-alarm --region us-east-1 \
  --alarm-name lab-billing-alarm \
  --namespace AWS/Billing --metric-name EstimatedCharges \
  --dimensions Name=Currency,Value=USD \
  --statistic Maximum --period 21600 --evaluation-periods 1 \
  --threshold 5 --comparison-operator GreaterThanThreshold \
  --alarm-actions "$TOPIC"
```

It prints nothing when it works.

## Force the alarm and get the email

12. Open CloudShell (it starts in `us-east-1` because the console is there) and run:

```bash
aws cloudwatch set-alarm-state --region us-east-1 \
  --alarm-name lab-billing-alarm \
  --state-value ALARM \
  --state-reason "Testing the email alert"
```

13. Within a minute you get an email titled like `ALARM: "lab-billing-alarm" in US East (N. Virginia)`, with the reason you typed. In the console the alarm's **History** tab shows the state change and the action. At its next evaluation the alarm goes back to its real state; that is expected.

## Find your calls in CloudTrail

14. Open **CloudTrail > Event history** (still in `us-east-1`; Event history is per Region). Events can take about five minutes to appear.
15. Under **Lookup attributes**, choose **Event name** and type `SetAlarmState`. Open the event and read:
    - **User name**: the identity that ran the command from CloudShell
    - **Event time**, **Event source** `monitoring.amazonaws.com` and **Source IP address**
    - In the **Event record** JSON: `userIdentity` (the ARN), `userAgent` (it mentions the AWS CLI) and `requestParameters` with your alarm name and state.
16. Change the event name to `PutMetricAlarm`. This is the call that created the alarm, from the console or the CLI. Compare its user agent with the first one.

From CloudShell:

```bash
aws cloudtrail lookup-events --region us-east-1 \
  --lookup-attributes AttributeKey=EventName,AttributeValue=SetAlarmState \
  --max-results 5 --query "Events[].[EventTime,Username,EventName]" --output table
```

## Run a Logs Insights query

17. Logs Insights needs a log group in this Region. If you have none in `us-east-1` (earlier labs deleted theirs), create a small one from CloudShell:

```bash
aws logs create-log-group --log-group-name /lab/insights-demo
aws logs create-log-stream --log-group-name /lab/insights-demo --log-stream-name demo
for i in 1 2 3; do aws logs put-log-events --log-group-name /lab/insights-demo --log-stream-name demo --log-events timestamp=$(date +%s%3N),message="lab line $i"; done
```

Each `put-log-events` prints a short result with no rejected events.

18. Open **CloudWatch > Logs > Logs Insights**. Keep the query language as **Logs Insights QL**, choose your log group in the selector, set the time range to **1h** and enter:

```
fields @timestamp, @message
| sort @timestamp desc
| limit 20
```

19. Choose **Run query**. The results list up to 20 of the newest lines, newest first, with a histogram above them.

## Check your work

- You received the ALARM email from `lab-alerts`.
- CloudTrail Event history shows `SetAlarmState` and `PutMetricAlarm` with your identity, time and source address.
- A Logs Insights query returned the latest lines of a log group.

## Clean up

1. In **CloudWatch > Alarms**, select `lab-billing-alarm` and choose **Actions > Delete**.
2. In **SNS > Subscriptions**, select the email subscription and choose **Delete**.
3. In **SNS > Topics**, select `lab-alerts`, choose **Delete**, type `delete me` and confirm.
4. If you created `/lab/insights-demo`, delete it in **CloudWatch > Log groups** (or run `aws logs delete-log-group --log-group-name /lab/insights-demo`).

Billing alerts stay on, at no charge. Event history is kept by CloudTrail for 90 days at no charge, so there is nothing to delete there.
