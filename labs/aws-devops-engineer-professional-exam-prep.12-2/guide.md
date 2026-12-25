# Lab: Fewer, better alerts: a metric math error-rate alarm and a composite alarm

## Goal

Replace noisy threshold alarms with one that pages only when it matters: an alarm on an **error rate** computed with **metric math**, a latency alarm, and a **composite alarm** that notifies only when both are in alarm. You publish your own metrics to drive each case.

## Where and cost

- Your own AWS account: AWS CloudShell and the CloudWatch console in us-east-1.
- About 35 minutes.
- Cost: a few cents. Three custom metrics, two metric alarms and one composite alarm, all charged by the hour for the time they exist, plus one SNS email. Delete them at the end.

## Before you start

- Watch the lessons "Amazon CloudWatch metrics: namespaces, dimensions, resolution, custom metrics and metric math" and "CloudWatch alarms: states, evaluation, missing data, composite alarms and actions".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A topic for notifications

```bash
TOPIC=$(aws sns create-topic --name dop-alerts --query TopicArn --output text)
aws sns subscribe --topic-arn $TOPIC --protocol email --notification-endpoint you@example.com
```

Replace `you@example.com` with your email address and confirm the subscription from the email AWS sends.

## Step 2: A metric publisher

The script sends one minute of traffic: request count, error count and latency.

```bash
pub() {  # pub <requests> <errors> <latency-ms>
  aws cloudwatch put-metric-data --namespace DOP/Checkout --metric-data \
    "MetricName=Requests,Value=$1,Unit=Count" "MetricName=Errors,Value=$2,Unit=Count" \
    "MetricName=LatencyMs,Value=$3,Unit=Milliseconds"
}
pub 1000 5 120; echo sent
```

## Step 3: An error-rate alarm with metric math

A raw error count is noisy: 20 errors is fine at 10,000 requests and terrible at 40. Alarm on the rate instead:

```bash
cat > rate.json <<'JSON'
[{"Id":"e","MetricStat":{"Metric":{"Namespace":"DOP/Checkout","MetricName":"Errors"},"Period":60,"Stat":"Sum"},"ReturnData":false},
 {"Id":"r","MetricStat":{"Metric":{"Namespace":"DOP/Checkout","MetricName":"Requests"},"Period":60,"Stat":"Sum"},"ReturnData":false},
 {"Id":"rate","Expression":"100 * e / r","Label":"Error rate %","ReturnData":true}]
JSON
aws cloudwatch put-metric-alarm --alarm-name dop-error-rate --metrics file://rate.json \
  --comparison-operator GreaterThanThreshold --threshold 5 --evaluation-periods 2 --datapoints-to-alarm 2 \
  --treat-missing-data notBreaching
aws cloudwatch put-metric-alarm --alarm-name dop-latency --namespace DOP/Checkout --metric-name LatencyMs \
  --statistic Average --period 60 --evaluation-periods 2 --datapoints-to-alarm 2 --threshold 800 \
  --comparison-operator GreaterThanThreshold --treat-missing-data notBreaching
```

Both alarms need two breaching minutes in a row ("2 out of 2"), which filters out single spikes. Neither has an action: they are inputs.

## Step 4: A composite alarm that notifies

```bash
aws cloudwatch put-composite-alarm --alarm-name dop-checkout-degraded \
  --alarm-rule 'ALARM("dop-error-rate") AND ALARM("dop-latency")' --alarm-actions $TOPIC
```

The composite alarm goes into ALARM only when both conditions hold: users see errors **and** slowness, the sign of a real incident rather than one noisy signal.

## Step 5: Drive three scenarios

Each scenario sends three minutes of data. After each one, wait two more minutes and read the states:

```bash
states() { aws cloudwatch describe-alarms --alarm-names dop-error-rate dop-latency --query 'MetricAlarms[].[AlarmName,StateValue]' --output text;
  aws cloudwatch describe-alarms --alarm-types CompositeAlarm --alarm-names dop-checkout-degraded --query 'CompositeAlarms[].[AlarmName,StateValue]' --output text; }
# A: only errors are high
for i in 1 2 3; do pub 1000 90 150; sleep 60; done; sleep 120; states
```

- **A:** `dop-error-rate` is `ALARM`, `dop-latency` is `OK`, the composite stays `OK`: no email.

```bash
# B: errors and latency are both high
for i in 1 2 3; do pub 1000 90 1500; sleep 60; done; sleep 120; states
```

- **B:** both are `ALARM`, the composite is `ALARM` and you receive one email.

```bash
# C: recovery
for i in 1 2 3; do pub 1000 2 120; sleep 60; done; sleep 120; states
```

- **C:** all three return to `OK`.

In the console, open **CloudWatch > Alarms**, choose `dop-checkout-degraded` and look at its history and the **Alarm rule**. Open `dop-error-rate` to see the error-rate line drawn from the math expression.

## Check your work

- The error-rate alarm used metric math, not a raw count.
- Errors alone did not notify; errors and latency together sent exactly one email.
- Everything returned to `OK` after recovery.

## Clean up

```bash
aws cloudwatch delete-alarms --alarm-names dop-checkout-degraded
aws cloudwatch delete-alarms --alarm-names dop-error-rate dop-latency
aws sns delete-topic --topic-arn $TOPIC
```

Delete the composite alarm first: an alarm used in a composite rule cannot be deleted while the composite exists. The custom metrics stop costing money when no new data arrives and expire on their own.

## Troubleshooting

- **The alarms stay `INSUFFICIENT_DATA`:** metrics take a minute or two to appear; send data for a few more minutes.
- **`ValidationError` on the composite alarm:** the alarm names in the rule must match exactly and the alarms must exist.
- **No email in scenario B:** the subscription was not confirmed; check **SNS > Subscriptions**.
