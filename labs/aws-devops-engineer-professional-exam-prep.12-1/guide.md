# Lab: Turn log events into a metric, alarm on an anomaly band and stream errors to Lambda

**Goal:** Send structured JSON logs to CloudWatch Logs, turn them into custom metrics with metric filters, alarm on latency with an anomaly detection band, stream only ERROR events to a Lambda function with a subscription filter, and query the logs with Logs Insights.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Cents: two custom metrics and one anomaly detection alarm are billed monthly, pro rata, so delete them at the end. Check the current CloudWatch pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**. Open **CloudShell**.

## Step 1: Create the log group and send events

```bash
aws logs create-log-group --log-group-name /dop/app
aws logs put-retention-policy --log-group-name /dop/app --retention-in-days 7
aws logs create-log-stream --log-group-name /dop/app --log-stream-name cloudshell
emit() {  # emit LEVEL LATENCY_MS
  msg=$(jq -cn --arg l "$1" --argjson ms "$2" '{level:$l, latencyMs:$ms, path:"/orders"}')
  aws logs put-log-events --log-group-name /dop/app --log-stream-name cloudshell \
    --log-events "$(jq -cn --arg m "$msg" --argjson t "$(date +%s%3N)" '[{timestamp:$t, message:$m}]')" > /dev/null
}
for i in $(seq 1 60); do
  lvl=INFO; [ $((RANDOM % 8)) -eq 0 ] && lvl=ERROR
  emit $lvl $((80 + RANDOM % 40)); sleep 5
done &
```

The loop runs in the background for five minutes and sends one JSON line every five seconds, such as `{"level":"INFO","latencyMs":97,"path":"/orders"}`.

## Step 2: Create the metric filters

```bash
aws logs put-metric-filter --log-group-name /dop/app --filter-name dop-errors \
  --filter-pattern '{ $.level = "ERROR" }' \
  --metric-transformations metricName=ErrorCount,metricNamespace=DOP/App,metricValue=1,defaultValue=0
aws logs put-metric-filter --log-group-name /dop/app --filter-name dop-latency \
  --filter-pattern '{ $.latencyMs >= 0 }' \
  --metric-transformations 'metricName=Latency,metricNamespace=DOP/App,metricValue=$.latencyMs,unit=Milliseconds'
```

In the console the same is **CloudWatch > Log groups > /dop/app > Metric filters > Create metric filter**. Metric filters only see events that arrive after they exist. Within a few minutes, **CloudWatch > Metrics > All metrics > DOP/App** shows `ErrorCount` and `Latency`.

## Step 3: Alarm on an anomaly band

1. Open **CloudWatch > Alarms > Create alarm > Select metric**, then **DOP/App > Metrics with no dimensions > Latency**. **Select metric**.
2. Statistic **Average**, Period **1 minute**.
3. Conditions: Threshold type **Anomaly detection**, **Greater than the band**, Anomaly detection threshold `2`. **Next**.
4. Notification: **In alarm**, **Create new topic**, name `dop-alerts`, your email. **Create topic**, **Next**.
5. Alarm name `dop-latency-anomaly`. **Create alarm**. Confirm the subscription email.

The band is the range the model expects; the threshold `2` sets its width in standard deviations. The model needs data to learn from, so the band may look wide or appear only after a while. The alarm may stay in **Insufficient data** at first.

## Step 4: Create the Lambda function and the subscription

1. Open **Lambda > Create function**, **Author from scratch**, name `dop-log-reader`, runtime the latest **Python 3** version. **Create function**.
2. Replace the code with this and choose **Deploy**:

```python
import base64
import gzip
import json


def lambda_handler(event, context):
    data = json.loads(gzip.decompress(base64.b64decode(event["awslogs"]["data"])))
    for log_event in data["logEvents"]:
        print(f"ERROR from {data['logGroup']}: {log_event['message']}")
    return {"count": len(data["logEvents"])}
```

Subscription batches arrive base64-encoded and gzip-compressed; the function undoes both.

3. Back in **CloudWatch > Log groups > /dop/app**, tab **Subscription filters > Create > Create Lambda subscription filter**.
4. Function `dop-log-reader`, Log format **JSON**, Subscription filter pattern `{ $.level = "ERROR" }`, name `dop-errors-to-lambda`. **Start streaming**. The console adds the permission that lets CloudWatch Logs invoke the function.

## Step 5: Send more events and a latency burst

When the first loop has finished, run:

```bash
for i in $(seq 1 30); do lvl=INFO; [ $((i % 5)) -eq 0 ] && lvl=ERROR; emit $lvl $((80 + RANDOM % 40)); sleep 4; done
for i in $(seq 1 20); do emit INFO $((900 + RANDOM % 300)); sleep 3; done
```

1. Open **Lambda > dop-log-reader > Monitor > View CloudWatch logs**. The newest stream shows lines like `ERROR from /dop/app: {"level":"ERROR",...}`, and no INFO lines.
2. Open the alarm `dop-latency-anomaly`. The graph shows the grey band and the latency burst above it. If the model has learnt enough, the alarm goes to **In alarm** and you get an email.

## Step 6: Query with Logs Insights

Open **CloudWatch > Logs Insights**, select `/dop/app`, a time range of the last hour, and run each query:

```
filter level = "ERROR"
| stats count(*) as errors by bin(1m)
```

```
stats pct(latencyMs, 95) as p95LatencyMs, count(*) as events by bin(1m)
```

Logs Insights discovers the JSON fields automatically. The first query gives errors per minute; the second shows the p95 jump during the burst.

## Check your work

- `DOP/App` contains `ErrorCount` and `Latency` metrics.
- The Lambda function's log shows decoded ERROR events only.
- Logs Insights returned error counts per minute and p95 latency.

## Clean up

```bash
aws logs delete-subscription-filter --log-group-name /dop/app --filter-name dop-errors-to-lambda
aws lambda delete-function --function-name dop-log-reader
aws cloudwatch delete-alarms --alarm-names dop-latency-anomaly
aws logs delete-metric-filter --log-group-name /dop/app --filter-name dop-errors
aws logs delete-metric-filter --log-group-name /dop/app --filter-name dop-latency
aws logs delete-log-group --log-group-name /dop/app
aws logs delete-log-group --log-group-name /aws/lambda/dop-log-reader
TOPIC=$(aws sns list-topics --query "Topics[?ends_with(TopicArn, ':dop-alerts')].TopicArn" --output text)
aws sns delete-topic --topic-arn "$TOPIC"
aws cloudwatch delete-anomaly-detector --single-metric-anomaly-detector Namespace=DOP/App,MetricName=Latency,Stat=Average
```

Deleting the topic also removes its subscription. Delete the role the Lambda console created (`dop-log-reader-role-...`) in IAM. The custom metrics stop receiving data and expire on their own.
