# Invoking Lambda: synchronous, asynchronous and event source mappings

An order fails inside your AWS Lambda function. If the order came through an API, the customer sees an error at once. If it came from an Amazon S3 upload, Lambda quietly tries again. If it came from an Amazon SQS queue, the message comes back later. Same code, same bug, three different outcomes. The difference is **how the function was invoked**, and that decides who waits, who retries and which permissions you need.

## Three ways in

| Model | Who calls | Who waits | Who retries |
|---|---|---|---|
| **Synchronous** (`RequestResponse`) | Amazon API Gateway, the SDK, the CLI, function URLs | the caller | the caller |
| **Asynchronous** (`Event`) | Amazon S3, Amazon SNS, Amazon EventBridge | nobody | Lambda |
| **Event source mapping** | Lambda itself, polling a queue or stream | nobody | Lambda, by the source's rules |

## Synchronous invocation

The caller sends the event and **waits** for the response. Lambda runs the function and returns the result, or an error, to the caller. Lambda does **not** retry for you: if the function fails, the caller gets the error and decides whether to try again. API Gateway, for example, returns an error to its client.

Use it when the caller needs the answer now: an API request, a validation step, a test.

## Asynchronous invocation

The caller hands the event to Lambda and gets an immediate acknowledgement (HTTP 202). Lambda puts the event in an **internal queue** and a separate process invokes your function.

- If the function fails, Lambda **retries twice by default** (you can set 0, 1 or 2).
- Events can wait in the queue for up to **6 hours** (the maximum event age; you can set it lower).
- After that, the event is discarded unless you configure a destination or a dead-letter queue, which we cover when we look at Lambda errors and retries.

Amazon S3 event notifications, Amazon SNS and Amazon EventBridge all invoke functions this way.

## Event source mappings

For some sources, nothing pushes events to Lambda. Instead, an **event source mapping** is a Lambda resource that **polls** the source, reads records in **batches** and invokes your function synchronously with each batch. It works with:

- **Amazon SQS** queues;
- **Amazon Kinesis** data streams and **DynamoDB Streams**;
- **Amazon MSK** and self-managed Apache Kafka;
- **Amazon MQ**.

Two settings shape each invocation:

- **Batch size**: the most records per invocation.
- **Batching window** (`MaximumBatchingWindowInSeconds`): how long to wait to fill a batch, trading a little latency for fewer, larger invocations.

## Who needs which permission

This is a classic trap.

- **Push sources** (S3, SNS, EventBridge, API Gateway) call Lambda, so the **function's resource-based policy** must allow that service to invoke it. The console adds this for you; from the CLI you run `aws lambda add-permission`.
- **Poll-based sources** are read by Lambda, so the **execution role** needs permission to read the source, for example `sqs:ReceiveMessage`, `sqs:DeleteMessage` and `sqs:GetQueueAttributes`. The managed policy `AWSLambdaSQSQueueExecutionRole` covers SQS.

## Invoking from the CLI and the SDK

```bash
aws lambda invoke --function-name orders \
  --invocation-type RequestResponse \
  --cli-binary-format raw-in-base64-out \
  --payload '{"orderId": "o-1001", "total": 42}' \
  response.json
```

Change `--invocation-type` to `Event` for an asynchronous call (status 202, no result in the file), or `DryRun` to check permissions only. `--cli-binary-format raw-in-base64-out` lets AWS CLI version 2 accept raw JSON.

## Function URLs

A **function URL** gives one function its own HTTPS endpoint, with no API Gateway in front. Its auth type is `AWS_IAM` (callers sign with SigV4) or `NONE` (public; your code must do its own checks). It suits webhooks and simple endpoints. Use API Gateway when you need validation, usage plans, custom authorizers or caching.

## Worked example

```python
import json
import boto3

lam = boto3.client("lambda")
order = json.dumps({"orderId": "o-1001", "total": 42})

r = lam.invoke(FunctionName="orders", InvocationType="RequestResponse", Payload=order)
print(r["StatusCode"], json.loads(r["Payload"].read()))   # 200 and the result

r = lam.invoke(FunctionName="orders", InvocationType="Event", Payload=order)
print(r["StatusCode"])                                     # 202, nothing to read
```

The first call waits for the result. The second returns as soon as Lambda has queued the event. If the function raised an error on the synchronous call, the response would carry a `FunctionError` field and the error details in the payload.

## Try it

1. Create a Python function `dev-invoke` whose handler prints the event and returns `{"ok": True}`.
2. In AWS CloudShell, run the `aws lambda invoke` command above against `dev-invoke` and read `response.json`.
3. Run it again with `--invocation-type Event` and see the 202 status; find the event in the function's log group.
4. Clean up: delete the function and its log group.

## Exam tips

- Synchronous: the caller retries. Asynchronous: Lambda retries twice by default and keeps events up to 6 hours.
- S3, SNS and EventBridge invoke asynchronously; SQS, Kinesis and DynamoDB Streams use event source mappings.
- Push sources need the function's resource-based policy; event source mappings need the execution role to read the source.
- Batch size and batching window trade latency for fewer invocations.

## Key terms

- **Invocation type**: `RequestResponse`, `Event` or `DryRun`.
- **Event source mapping**: a Lambda resource that polls a queue or stream and invokes with batches.
- **Resource-based policy**: the function's own policy saying who may invoke it.
- **Function URL**: a built-in HTTPS endpoint for one function.
