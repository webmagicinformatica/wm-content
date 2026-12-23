# Custom metrics and alarms: CloudWatch metrics, embedded metric format and notifications

AWS gives you CPU, errors and duration for free. But the business wants to know: how many orders per minute, and how many payments declined? When orders drop to zero at 2 a.m., someone should hear about it. **Custom metrics** measure what matters to your application, and **alarms** tell you when it goes wrong.

## Metrics basics

- A **namespace** groups metrics (`AWS/Lambda` for AWS's own; `MyApp/Checkout` for yours).
- A **metric** has a name (`OrdersProcessed`) and up to 30 **dimensions**, name and value pairs such as `Stage=prod` or `Service=checkout`. Each unique combination of dimensions is a separate metric, so avoid dimensions with many values like a user ID.
- **Resolution**: standard metrics store one-minute data points; **high-resolution** metrics can store one-second data points.

## Two ways to publish

**PutMetricData** is an API call from your code:

```python
cloudwatch.put_metric_data(Namespace="MyApp/Checkout", MetricData=[{
    "MetricName": "OrdersProcessed", "Value": 1, "Unit": "Count",
    "Dimensions": [{"Name": "Stage", "Value": "prod"}]}])
```

It adds latency to every request and can be throttled, so batch values if you use it.

The **embedded metric format (EMF)** writes the metric inside a structured log line. CloudWatch Logs extracts it **asynchronously**, with no API call from your code:

```json
{"_aws": {"Timestamp": 1766491200000, "CloudWatchMetrics": [{"Namespace": "MyApp/Checkout",
  "Dimensions": [["Stage"]], "Metrics": [{"Name": "OrdersProcessed", "Unit": "Count"}]}]},
 "Stage": "prod", "OrdersProcessed": 1, "orderId": "o-9182"}
```

The same line stays searchable in Logs Insights. **Powertools for AWS Lambda Metrics** writes EMF for you. EMF is the usual choice for Lambda and containers.

## Alarms

An alarm watches one metric (or a metric math expression):

- **statistic** (Sum, Average, p99) over a **period** (e.g. 60 seconds);
- **threshold** and comparison;
- **evaluation periods** and **datapoints to alarm** ("3 out of 5" smooths out single spikes);
- **missing data** treatment: missing, notBreaching, breaching or ignore. For "orders dropped to zero", treat missing data as **breaching**, because no orders means no data points.

States: `OK`, `ALARM`, `INSUFFICIENT_DATA`. **Composite alarms** combine alarms with AND/OR to cut noise. **Anomaly detection** builds a band of expected values from history; **metric math** combines metrics, such as errors divided by requests.

## Actions

Alarm actions can notify an **Amazon SNS** topic (email, SMS, chat, Lambda), scale an **Auto Scaling** group, stop or reboot an **EC2** instance, or invoke a **Lambda** function. CodeDeploy and AppConfig can also watch alarms to roll back.

## Events that aren't metrics

Some things are **events**, not numbers: a CodeDeploy deployment succeeded, a pipeline failed, an ECS task stopped, an AWS Health notice. Use **Amazon EventBridge** rules that match those events and send them to SNS, chat or a Lambda function.

## Quota monitoring

Many **Service Quotas** publish usage metrics in CloudWatch (for example Lambda concurrent executions against the account limit). Alarm at 80% so you can request an increase **before** you hit throttling.

## Worked example

The checkout service emits `OrdersProcessed` and `PaymentsDeclined` with EMF. Alarm 1: `Sum(OrdersProcessed) < 1` for 3 of 3 five-minute periods, with missing data as breaching, notifies the on-call SNS topic. Alarm 2 uses metric math, declines divided by orders above 20%. An EventBridge rule posts every failed CodePipeline execution to the team chat.

## Try it

1. In CloudShell run `aws cloudwatch put-metric-data --namespace DVA/Try --metric-name Orders --value 5 --dimensions Stage=dev` a few times.
2. Find the metric in CloudWatch > Metrics, and create an alarm: Sum < 1 over 5 minutes, missing data as breaching, with an SNS email.
3. Wait and watch it move to ALARM, and confirm the email.
4. Clean up: delete the alarm and the SNS topic. The custom metric expires on its own after it stops receiving data.

## Exam tips

- Custom metrics from Lambda without API calls or latency: **embedded metric format**.
- One-second data: **high-resolution** metrics.
- Alarm on "nothing happened": treat **missing data as breaching**.
- Notify before hitting a limit: alarm on **Service Quotas usage metrics**.
- Deployment or pipeline state changes: **EventBridge** rules, not metrics.

## Key terms

- **Dimension**: a name/value pair that identifies a metric.
- **EMF**: logs that CloudWatch turns into metrics.
- **Datapoints to alarm**: how many breaching points in the evaluation window trigger an alarm.
- **Composite alarm**: an alarm built from other alarms.
