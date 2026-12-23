# CloudWatch Logs: log groups, retention, metric filters, subscriptions and Logs Insights

A customer reports failed payments "sometime this afternoon". Somewhere in millions of log lines from a dozen instances and functions is the error that explains it. Amazon CloudWatch Logs is where those lines land, and a few features decide whether you find the answer in a minute or an hour.

## Log groups and log streams

- A **log event** is one line (or record) with a timestamp.
- A **log stream** is a sequence of events from one source, such as one instance or one Lambda execution environment.
- A **log group** holds streams that share settings, such as `/aws/lambda/checkout` or `/app/web`.

Settings live on the log group:

- **Retention**: from one day to ten years, or **never expire**, which is the default. Set it on every group, or logs and storage charges grow forever.
- **Encryption** with an AWS KMS key; the key policy must allow the CloudWatch Logs service principal for the Region.
- **Log class**: Standard, or **Infrequent Access** for logs you rarely query, at a lower ingestion price with fewer features.

## Metric filters: logs into alarms

A **metric filter** searches incoming events for a pattern and publishes a CloudWatch metric each time it matches. You then alarm on that metric like any other.

```bash
aws logs put-metric-filter \
  --log-group-name /app/web \
  --filter-name payment-errors \
  --filter-pattern '"PaymentFailed"' \
  --metric-transformations \
    metricName=PaymentErrors,metricNamespace=MyApp,metricValue=1,defaultValue=0
```

Patterns can match terms (`ERROR`), exclude terms (`ERROR -Retry`) or test JSON fields (`{ $.status = 500 }`). Metric filters only see events that arrive **after** you create them.

## Subscription filters: logs elsewhere in real time

A **subscription filter** streams matching events, as they arrive, to:

- **AWS Lambda**, for custom processing or alerts
- **Amazon Data Firehose**, to deliver to Amazon S3, Amazon OpenSearch Service or partner tools
- **Amazon Kinesis Data Streams**
- A **destination** in another account, for central logging

For archives, you can also run an **export task** to Amazon S3, which is not real time.

## CloudWatch Logs Insights

**Logs Insights** is an interactive query language across one or many log groups:

```
fields @timestamp, @message, @logStream
| filter @message like /PaymentFailed/
| stats count() as failures by bin(5m)
| sort failures desc
```

Common commands: `fields`, `filter`, `stats`, `sort`, `limit` and `parse` (to pull a value out of a text line). Queries are charged by data scanned, so narrow the time range and the log groups. You can save queries and add results to dashboards.

## Other troubleshooting tools

- **Live Tail** streams new events to your screen as they arrive, with filters.
- **Log anomaly detection** learns normal patterns and flags unusual ones.
- **Contributor Insights** ranks the top contributors, such as the IP addresses with the most errors.

## Where logs come from

Lambda, API Gateway, ECS and EKS (with the right settings), VPC Flow Logs, Route 53 query logs, CloudTrail and the CloudWatch agent all write to CloudWatch Logs. Each needs permission to write to its log group.

## Try it

1. In AWS CloudShell, create a log group with 1-day retention: `aws logs create-log-group --log-group-name /lab/app` then `aws logs put-retention-policy --log-group-name /lab/app --retention-in-days 1`.
2. Create a stream and put two events, one containing `ERROR`.
3. Create a metric filter on `ERROR` and put a few more error events.
4. Run a Logs Insights query that counts `ERROR` lines in 5-minute bins.
5. Clean up: delete the metric filter and the log group.

## Exam tips

- Log groups never expire by default: set retention.
- To alarm on text in logs, create a metric filter, then an alarm on its metric.
- Real-time delivery to another service or account is a subscription filter; S3 archives can be export tasks or Firehose.
- Logs Insights is the quick way to search and aggregate across log groups.

## Key terms

- **Log group**: a set of log streams with shared retention, encryption and class.
- **Metric filter**: turns matching log events into a CloudWatch metric.
- **Subscription filter**: streams matching log events to Lambda, Firehose, Kinesis or another account.
- **Logs Insights**: CloudWatch's query language for logs.
