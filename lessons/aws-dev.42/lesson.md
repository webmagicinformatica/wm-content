# Logging for developers: structured logs, CloudWatch Logs and Logs Insights queries

A customer says order `o-9182` failed at 14:05. The logs hold thousands of lines like `Processing order...` and `Something went wrong`. Finding the right one takes an hour. With **structured logs** and **CloudWatch Logs Insights**, the same search takes one query and a few seconds.

## Where logs go

- **Log groups** collect logs for one application or function; **log streams** inside them come from one source (a Lambda execution environment, a container, an instance).
- Lambda writes to `/aws/lambda/<function-name>` automatically, if its execution role allows `logs:CreateLogStream` and `logs:PutLogEvents`.
- ECS tasks use the `awslogs` driver; EC2 instances use the **CloudWatch agent**.
- Set a **retention** period on every log group, from one day to ten years. The default is to keep logs forever, and storage adds up.

## Structured logging

Write each log entry as one **JSON** object with consistent fields:

```json
{"level": "ERROR", "message": "payment declined", "requestId": "8f1c...",
 "orderId": "o-9182", "customerTier": "gold", "durationMs": 412, "errorType": "CardDeclined"}
```

- Always include the **level**, a short **message**, the **request ID** and business IDs such as the order ID.
- Lambda can emit its own logs in **JSON format** and filter by **log level** (application and system levels) without code changes.
- **Powertools for AWS Lambda** (Python, TypeScript, Java, .NET) provides a Logger that adds the request ID, cold start flag and function details for you.

## What not to log

Never log **secrets**, passwords, tokens, API keys, full card numbers or unnecessary personal data. Logs are copied, exported and read by many people. If sensitive data might slip in, **CloudWatch Logs data protection** policies can detect and mask it.

## Logs Insights

Logs Insights queries one or more log groups with a short pipeline language. JSON fields are discovered automatically.

```
fields @timestamp, orderId, errorType, durationMs
| filter level = "ERROR"
| stats count(*) as errors by errorType, bin(5m)
| sort errors desc
```

- `fields` picks columns; `filter` keeps matching rows; `stats` counts, averages or finds percentiles, grouped `by` fields or time `bin()`s; `sort` and `limit` order and trim; `parse` extracts fields from plain-text lines.
- Find the slowest calls: `sort durationMs desc | limit 10`. Find one order: `filter orderId = "o-9182"`.
- Results can be drawn as charts and added to dashboards. You can also describe a query in plain language and let CloudWatch **generate** it.

## Turning logs into signals

- A **metric filter** matches a pattern (such as `{ $.level = "ERROR" }`) and increments a CloudWatch metric, which you can alarm on.
- A **subscription filter** streams matching log events in near real time to Lambda, Kinesis Data Streams or Amazon Data Firehose, for processing or archiving.
- **Live Tail** shows log events as they arrive, useful while testing a deployment.

For long-term analysis, logs exported to Amazon S3 can be queried with **Amazon Athena**, and **Amazon OpenSearch Service** offers full-text search and dashboards.

## Worked example

The checkout function switches to JSON logs with Powertools. Next time a customer reports a failure, the developer runs `filter orderId = "o-9182"` and sees the `CardDeclined` error and its request ID in seconds. A metric filter on `level = "ERROR"` now feeds an alarm, so the team hears about spikes before customers do.

## Try it

1. Create a Python function that prints `json.dumps({"level": "INFO", "message": "hello", "orderId": "o-1"})` and invoke it a few times.
2. In Logs Insights, select its log group and run `fields @timestamp, orderId | filter level = "INFO"`.
3. Set the log group retention to 1 day.
4. Clean up: delete the function and its log group.

## Exam tips

- Searching and aggregating logs across groups: **Logs Insights**.
- Alarm on a log pattern: **metric filter**, then an alarm on the metric.
- Stream logs to another service in near real time: **subscription filter**.
- Lambda logs missing: check the execution role's **CloudWatch Logs permissions**.

## Key terms

- **Log group / log stream**: a container for related logs, and one source within it.
- **Structured log**: a log entry written as fields, usually JSON.
- **Metric filter**: turns matching log events into a metric.
- **Subscription filter**: streams log events to another service.
