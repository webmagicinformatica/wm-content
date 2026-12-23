# CloudWatch at scale: metric streams, anomaly detection and Contributor Insights

Your request-rate alarm fires every night at two o'clock, when traffic is naturally low, and stays quiet during a real drop at lunchtime, because lunchtime traffic is normally much higher. Your partner monitoring tool shows metrics ten minutes late because it polls the CloudWatch API. And when errors spike, nobody can say which client is causing them. Amazon CloudWatch has three features built for exactly these problems at scale.

## Metric streams

A **metric stream** sends CloudWatch metrics continuously, in near real time, to an **Amazon Data Firehose** delivery stream (formerly Kinesis Data Firehose). From Firehose the metrics can go to an Amazon S3 bucket or to a partner observability tool through an HTTP endpoint.

- **Output format**: JSON, or OpenTelemetry format for tools that read it.
- **Filters**: include or exclude namespaces, and metric names within them, so you only stream (and pay for) what you need.
- **Cross-account**: a monitoring account that uses CloudWatch cross-account observability can stream metrics from its linked source accounts in one stream.

### Three ways to get metrics out

| Approach | How it works | Best for |
|---|---|---|
| Metric streams | CloudWatch pushes continuously through Firehose | Feeding a data lake or third-party tool with low delay |
| `GetMetricData` polling | A tool calls the API on a schedule | Small numbers of metrics, occasional reads |
| Cross-account observability | Source accounts share metrics, logs and traces with a monitoring account | Viewing and alarming across accounts inside CloudWatch |

Polling adds delay and API calls that grow with the number of metrics. Cross-account observability does not move data out of CloudWatch; it lets one account see the others.

## Anomaly detection

A static threshold is a fixed line, such as "alarm if requests per minute drop below 500". That fails for traffic that changes by time of day or day of week. **Anomaly detection** trains a model on up to two weeks of a metric's history, learns its daily and weekly patterns and its trend, and draws an expected **band** around the metric.

- An **anomaly detection alarm** fires when the metric goes above the band, below it, or outside it on either side.
- The **band width** is a number you choose: a wider band means fewer, more certain alarms.
- You can **exclude periods**, such as a past outage or a one-off sale, so the model does not learn them as normal.
- A new model needs some history before the band is useful.

Use anomaly detection when "normal" changes with time. Use a static threshold when the limit is absolute, such as disk space or an error rate that must never pass a fixed value.

## Contributor Insights

**Contributor Insights** answers "who is causing this?" A rule reads structured log events (JSON or common log format) from one or more log groups, picks one or more **keys** (for example client ID, source IP address or host), optionally filters events, and shows the **top-N contributors** as a ranked table and a time series.

- Typical rules: clients with the most 5xx errors, the noisiest IP addresses, hosts producing the most exceptions.
- AWS provides built-in and sample rules for some sources, such as the most accessed and most throttled keys in Amazon DynamoDB, and the top talkers in VPC Flow Logs.
- Rule metrics can drive CloudWatch alarms.

## Fleet-wide views: metric math and Metrics Insights

- **Metric math** combines metrics into new time series, such as errors divided by requests times 100 for an error rate. You can **alarm on a metric math expression**, so the alarm watches the rate rather than raw counts.
- **CloudWatch Metrics Insights** queries many metrics at once with a SQL-like language, for example the ten instances with the highest CPU:

```sql
SELECT AVG(CPUUtilization)
FROM SCHEMA("AWS/EC2", InstanceId)
GROUP BY InstanceId
ORDER BY AVG() DESC
LIMIT 10
```

## High-resolution metrics

Custom metrics can be published at **high resolution**, down to one-second granularity, and alarms can evaluate them over periods shorter than a minute. They help for fast-moving signals but cost more, because you publish and alarm more often. Check the current CloudWatch pricing page before using them widely.

## A worked example

An API team replaces its static "requests below 500" alarm with an anomaly detection alarm on request count, outside the band, excluding last month's outage window. They add a Contributor Insights rule on the API's JSON logs:

```json
{
  "Schema": { "Name": "CloudWatchLogRule", "Version": 1 },
  "LogGroupNames": ["/app/api"],
  "LogFormat": "JSON",
  "Contribution": {
    "Keys": ["$.clientId"],
    "Filters": [{ "Match": "$.status", "GreaterThan": 499 }]
  },
  "AggregateOn": "Count"
}
```

The next time errors spike, the rule shows that one client causes most of them.

## Try it

1. In the CloudWatch console, open **All metrics** and graph a metric with at least a few days of history, such as an EC2 instance's `CPUUtilization`.
2. On the **Graphed metrics** tab, choose the anomaly detection icon to add a band.
3. Change the band width and watch how the band changes.
4. Clean up: nothing was created unless you saved the graph or created an alarm; delete those if you did.

## Exam tips

- Send metrics to a third-party tool or S3 in near real time: **metric streams** with Amazon Data Firehose.
- Alarms that misfire because traffic varies by time of day: **anomaly detection** alarms.
- "Which client, IP address or key is causing the errors?": **Contributor Insights**.
- Alarm on an error rate from two metrics: an alarm on a **metric math** expression.

## Key terms

- **Metric stream**: continuous delivery of CloudWatch metrics through Firehose.
- **Anomaly detection band**: the expected range a model predicts for a metric.
- **Contributor Insights rule**: a rule that ranks top contributors in log data.
- **Metrics Insights**: a SQL-like query engine for CloudWatch metrics.
