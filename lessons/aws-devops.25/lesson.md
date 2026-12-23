# Real-time log processing: subscription filters, Kinesis, Firehose, Lambda, OpenSearch and central logging

Your organization has forty accounts, each writing application logs to CloudWatch Logs in its own Region. The security team wants every log in one place within seconds, stored in S3 for years, and an alert whenever a certain error pattern appears in any account. Logging into forty consoles is not an option. CloudWatch Logs can stream log events as they arrive to processing services, in the same account or a central one.

## Subscription filters

A **subscription filter** on a log group matches events with a filter pattern (or an empty pattern for everything) and sends them, as they arrive, to a destination:

- **Amazon Kinesis Data Streams**: for real-time processing by your own consumers.
- **Amazon Data Firehose** (formerly Kinesis Data Firehose): for buffered delivery to storage and analytics.
- **AWS Lambda**: for small, direct processing such as alerting.
- **Amazon OpenSearch Service**: for search and dashboards (the console sets this up through a Lambda function).

A log group can have **up to two** subscription filters. To cover many log groups at once, an **account-level subscription filter policy** applies a filter to all log groups in the account, or to those matching a selection, so new log groups are covered without extra work.

## Permissions

CloudWatch Logs needs an **IAM role** it can assume to write into Kinesis or Firehose. The role's trust policy allows the `logs.amazonaws.com` service principal, and its permissions policy allows `kinesis:PutRecord` or `firehose:PutRecord` (and the batch versions) on the target stream. Lambda destinations instead use a resource-based permission on the function that lets CloudWatch Logs invoke it.

## Cross-account delivery

To send logs from many accounts to one place:

1. In the central account, create a Kinesis data stream or Firehose stream and a role that CloudWatch Logs can use to write to it.
2. Create a **CloudWatch Logs destination** that wraps the stream, with a **destination policy** that allows the source accounts or the whole organization to subscribe.
3. In each source account, create a subscription filter whose destination is the destination's ARN.

```bash
aws logs put-subscription-filter \
  --log-group-name /app/orders \
  --filter-name to-central \
  --filter-pattern "" \
  --destination-arn arn:aws:logs:us-east-1:111122223333:destination:central-logs
```

Newer options can reduce this plumbing. **CloudWatch cross-account observability** lets a monitoring account view and query logs from linked source accounts, and **centralization rules** in CloudWatch copy logs from accounts and Regions in an organization into a central account. Check the current documentation for which fits your needs.

## Kinesis Data Streams or Firehose

| | Kinesis Data Streams | Amazon Data Firehose |
|---|---|---|
| Purpose | Real-time processing with custom consumers | Managed, buffered delivery |
| Scaling | Shards, or on-demand capacity mode | Automatic |
| Retention and replay | Records kept for a retention period you set; consumers can re-read | No replay; delivers and moves on |
| Consumers | Your applications, Lambda, many readers (enhanced fan-out gives each its own throughput) | Destinations: S3, OpenSearch, Splunk, HTTP endpoints and others |
| Transformation | In your consumer code | Optional Lambda transformation |

A common pattern uses both: Kinesis receives the logs, a Lambda consumer alerts on patterns, and Firehose reads the same stream and delivers everything to S3.

## The log data format

Subscription data does not arrive as plain text. Each batch is **gzip-compressed**, and for Lambda it is also **base64-encoded** inside `event["awslogs"]["data"]`. After decoding, the batch is JSON with the owner account, log group, log stream, the subscription filters and a `logEvents` list. Consumers must decode it first; a common bug is a Lambda function that tries to read the raw string.

## Logs written to S3

Some services, such as Elastic Load Balancing access logs and CloudFront standard logs, write log **files** to S3. To process them as they arrive, use **S3 Event Notifications** (or EventBridge) to invoke a Lambda function on each new object, parse the file, and send the results to OpenSearch or CloudWatch Logs.

## A worked example

Every account has an account-level subscription filter policy that sends application logs to a destination in a central logging account. The destination wraps a Kinesis data stream. Firehose reads from the stream and delivers to an S3 bucket, partitioned by date. A Lambda consumer on the same stream decodes each batch and posts an alert when it finds `PaymentDeclined` more than a set number of times.

```python
import base64, gzip, json

def handler(event, context):
    data = base64.b64decode(event["awslogs"]["data"])
    batch = json.loads(gzip.decompress(data))

    for log_event in batch["logEvents"]:
        if "ERROR" in log_event["message"]:
            print(batch["logGroup"], log_event["message"])
```

This handler is for a Lambda subscription. A Lambda that reads from Kinesis receives records whose data is base64-encoded by Kinesis and then gzip-compressed by CloudWatch Logs.

## Try it

1. Create a Lambda function in Python with the handler above.
2. In CloudWatch Logs, open a test log group, choose **Actions > Subscription filters > Create Lambda subscription filter**, and pick the function.
3. Write a log event containing `ERROR` (for example with `aws logs put-log-events`) and check the function's own log group for the printed line.
4. Clean up: delete the subscription filter, the function, and both log groups.

## Exam tips

- Real-time logs from many accounts to one place: a **CloudWatch Logs destination** with a destination policy, wrapping Kinesis or Firehose.
- Deliver logs to S3, OpenSearch or Splunk with no code: **Firehose**; custom real-time consumers or replay: **Kinesis Data Streams**.
- A Lambda subscriber that cannot read the data must **base64-decode and gunzip** it.
- Process ALB or CloudFront log files: **S3 Event Notifications** to Lambda.
- Only two subscription filters per log group; for whole accounts use an **account-level subscription policy**.

## Key terms

- **Subscription filter**: a rule that streams matching log events to a destination.
- **Destination**: a CloudWatch Logs resource that receives logs from other accounts.
- **Shard**: a unit of capacity in a Kinesis data stream.
- **Enhanced fan-out**: dedicated read throughput for each Kinesis consumer.
