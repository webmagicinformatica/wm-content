# Lab: Find a bug with structured logs, Logs Insights, a custom metric and an alarm

**Goal:** make a Lambda function write structured JSON logs and an embedded metric format (EMF) metric, find its failures and slowest calls with CloudWatch Logs Insights, get an email from an alarm, and look at a trace in AWS X-Ray.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 30 minutes. About 100 Lambda invocations are within the free tier. One custom metric and one alarm are billed pro rata, cents for the time you keep them; Logs Insights charges by data scanned, which is tiny here. Check the current Amazon CloudWatch pricing page.

**Before you start:**

- Sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- Create the function's role with permission to write logs and send traces:

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-checkout-role \
  --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-checkout-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam attach-role-policy --role-name dva-checkout-role \
  --policy-arn arn:aws:iam::aws:policy/AWSXRayDaemonWriteAccess
```

## 1. Create a function that logs JSON

1. Open **Lambda > Create function > Author from scratch**. Name: `dva-checkout`. Runtime: the newest **Python 3.x**. **Use an existing role**: `dva-checkout-role`. Choose **Create function**.
2. Replace the code and choose **Deploy**:

```python
import json
import random
import time
import uuid


def lambda_handler(event, context):
    start = time.time()
    order_id = "o-" + uuid.uuid4().hex[:8]
    total = round(random.uniform(5, 500), 2)
    time.sleep(random.uniform(0.01, 0.4))  # pretend to call a payment service
    failed = random.random() < 0.2  # about 1 call in 5 fails

    print(json.dumps({
        "level": "ERROR" if failed else "INFO",
        "orderId": order_id,
        "total": total,
        "durationMs": round((time.time() - start) * 1000, 1),
        "message": "payment declined by stub" if failed else "order processed",
    }))

    # Embedded metric format: CloudWatch turns this log line into a metric.
    print(json.dumps({
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [{
                "Namespace": "DVA/Checkout",
                "Dimensions": [["Stage"]],
                "Metrics": [{"Name": "OrdersProcessed", "Unit": "Count"}],
            }],
        },
        "Stage": "dev",
        "OrdersProcessed": 0 if failed else 1,
    }))

    if failed:
        raise RuntimeError(f"Checkout failed for {order_id}")
    return {"orderId": order_id, "total": total}
```

Each call writes one JSON line you can query, and one EMF line that CloudWatch turns into the metric `OrdersProcessed` without a `PutMetricData` call.

## 2. Invoke it 50 times

```bash
for i in $(seq 1 50); do
  aws lambda invoke --function-name dva-checkout --cli-binary-format raw-in-base64-out \
    --payload '{}' /dev/null --query FunctionError --output text
done | sort | uniq -c
```

Expected after about a minute: two counts, for example `41 None` and `9 Unhandled`. `None` means success; `Unhandled` means the function raised an error.

## 3. Query the logs with Logs Insights

Open **CloudWatch > Logs > Logs Insights**. Select the log group `/aws/lambda/dva-checkout`, set the time range to **1h**, paste each query and choose **Run query**. Logs Insights discovers the fields of JSON log lines automatically.

Failed orders:

```
fields @timestamp, orderId, total, message
| filter level = "ERROR"
| sort @timestamp desc
```

Errors per 5 minutes:

```
filter level = "ERROR"
| stats count(*) as errors by bin(5m)
```

The five slowest calls:

```
filter ispresent(durationMs)
| fields @timestamp, orderId, durationMs, level
| sort durationMs desc
| limit 5
```

Expected: the first lists the same number of errors as `Unhandled` above, the second shows that count in one or two time bins, and the third lists five calls of a few hundred milliseconds. If a query returns nothing, wait a minute: logs can take a short time to arrive.

## 4. Find the metric and create the alarm

1. Open **CloudWatch > Metrics > All metrics**. Under **Custom namespaces**, choose **DVA/Checkout > Stage**, and select `OrdersProcessed` for `dev`. On the **Graphed metrics** tab, set the statistic to **Sum**. The graph shows the successful orders.
2. Open **CloudWatch > Alarms > All alarms > Create alarm > Select metric**. Choose **Lambda > By Function Name**, select **dva-checkout Errors** and choose **Select metric**.
3. Statistic: **Sum**. Period: **5 minutes**. Threshold type: **Static**, **Greater/Equal** than `3`. Choose **Next**.
4. Notification: **In alarm**. Choose **Create new topic**. Topic name: `dva-checkout-alarms`. Email endpoint: your email address. Choose **Create topic**, then **Next**.
5. Alarm name: `dva-checkout-errors`. Choose **Next**, then **Create alarm**.
6. Open the email from AWS Notifications and choose **Confirm subscription**. The alarm can't email you until you do.
7. Look at the alarm's state. An alarm emails you only when it changes into **In alarm**. If it is already **In alarm** because of the errors from step 2, wait until it shows **OK** or **Insufficient data** (about five minutes after the last error) before you go on.

CLI fallback (replace the email address):

```bash
TOPIC_ARN=$(aws sns create-topic --name dva-checkout-alarms --query TopicArn --output text)
aws sns subscribe --topic-arn "$TOPIC_ARN" --protocol email --notification-endpoint you@example.com
aws cloudwatch put-metric-alarm --alarm-name dva-checkout-errors \
  --namespace AWS/Lambda --metric-name Errors --dimensions Name=FunctionName,Value=dva-checkout \
  --statistic Sum --period 300 --evaluation-periods 1 --threshold 3 \
  --comparison-operator GreaterThanOrEqualToThreshold --treat-missing-data notBreaching \
  --alarm-actions "$TOPIC_ARN"
```

## 5. Trigger the alarm and turn on tracing

1. In the Lambda console, open **Configuration > Monitoring and operations tools > Edit**. Under **AWS X-Ray**, turn on **Active tracing** and choose **Save**. The role already allows sending traces.
2. Invoke 50 more times:

```bash
for i in $(seq 1 50); do
  aws lambda invoke --function-name dva-checkout --cli-binary-format raw-in-base64-out \
    --payload '{}' /dev/null --query FunctionError --output text
done | sort | uniq -c
```

3. Within about five minutes the alarm goes to **In alarm** and you get an email titled `ALARM: "dva-checkout-errors" in US East (N. Virginia)`.
4. In the CloudWatch left menu, open **X-Ray traces > Trace map** (in some console versions it sits under **Application Signals**). You see a client node and the `dva-checkout` function. Open **X-Ray traces > Traces**, pick one trace, and read its timeline: the Lambda service segment, the function's initialization when it was a cold start, and the invocation. Traces with a fault mark the failed calls.

## Check your work

- Logs Insights listed the `ERROR` lines, the errors per 5 minutes and the five slowest calls by `durationMs`.
- `OrdersProcessed` appears under the `DVA/Checkout` namespace.
- The `dva-checkout-errors` alarm email arrived.

## Clean up

```bash
aws lambda delete-function --function-name dva-checkout
aws logs delete-log-group --log-group-name /aws/lambda/dva-checkout
aws cloudwatch delete-alarms --alarm-names dva-checkout-errors
aws sns delete-topic --topic-arn "arn:aws:sns:us-east-1:$(aws sts get-caller-identity --query Account --output text):dva-checkout-alarms"
aws iam detach-role-policy --role-name dva-checkout-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam detach-role-policy --role-name dva-checkout-role \
  --policy-arn arn:aws:iam::aws:policy/AWSXRayDaemonWriteAccess
aws iam delete-role --role-name dva-checkout-role
rm -f lambda-trust.json
```

Deleting the topic also removes the email subscription. You can't delete a custom metric: `DVA/Checkout` stops being billed once no new data arrives, and CloudWatch expires the old data points on its own. X-Ray traces also expire on their own. Nothing else from this lab remains.
