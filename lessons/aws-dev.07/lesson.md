# Lambda errors and retries: destinations, dead-letter queues and partial batch failures

One bad message arrives in a batch of ten. Your AWS Lambda function throws, and all ten come back to be processed again, including the nine that worked. Or an event from Amazon S3 fails three times and is simply gone. Neither has to happen. Lambda gives you a failure path for each way it is invoked; your job is to switch the right one on.

## Asynchronous invocations: retries, then somewhere to go

When Amazon S3, Amazon SNS or Amazon EventBridge invoke a function asynchronously, Lambda keeps the event in its own queue and retries on error. Two settings control this:

- **Maximum retry attempts**: 0, 1 or 2 (2 is the default).
- **Maximum event age**: how long an event may wait, from 60 seconds up to 6 hours (the default).

When both run out, the event is **discarded**, unless you have given it somewhere to go.

### Destinations

A **destination** sends a record of the invocation to another service. You can set one **on success** and one **on failure**. Targets are:

- an **Amazon SQS** queue,
- an **Amazon SNS** topic,
- an **Amazon EventBridge** event bus,
- another **AWS Lambda** function,
- an **Amazon S3** bucket (on failure only).

The record includes the **request payload, the response or error, and context** such as the condition (`RetriesExhausted` or `EventAgeExceeded`) and the number of attempts.

### Dead-letter queues

The older option is a **dead-letter queue** (DLQ) on the function: an SQS queue or SNS topic that receives events that failed all attempts. It catches **asynchronous failures only** and carries **the original event payload only**, with the error code in message attributes. Destinations are the newer, richer choice; you can use both, but you rarely need to.

## Amazon SQS sources: the queue does the retrying

With an event source mapping on an SQS queue, Lambda reads a batch and invokes the function synchronously. If the function fails, **the whole batch** becomes visible on the queue again after the **visibility timeout**, and is retried.

- Set a **redrive policy** on the **source queue** with a `maxReceiveCount` and a dead-letter queue. A message that fails that many receives moves there. (Lambda destinations don't apply to SQS sources; the queue's DLQ does this job.)
- Turn on **ReportBatchItemFailures** in the mapping and return only the failed message IDs. Lambda deletes the rest, so good messages aren't processed again.

```python
import json

def handler(event, context):
    failures = []
    for record in event["Records"]:
        try:
            order = json.loads(record["body"])
            if order["total"] < 0:
                raise ValueError("negative total")
            # process the order here
        except Exception:
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}
```

An empty list means the whole batch succeeded. If the function raises instead of returning, the whole batch counts as failed.

## Kinesis and DynamoDB Streams sources: one bad record blocks a shard

Streams are ordered. If a batch from a shard fails, Lambda retries **the same batch** and processing of that shard stops behind it, while new records pile up. By default it keeps retrying until the records expire from the stream. The settings that unblock it are:

- **Bisect batch on function error**: split the failing batch in two and retry each half, narrowing down to the bad record.
- **Maximum retry attempts** and **maximum record age**: give up after a limit.
- An **on-failure destination** (SQS, SNS or S3) that receives details of the records that were skipped.
- **ReportBatchItemFailures** works here too: return the sequence number of the first failed record, and Lambda retries from there.

## Make retries safe: idempotency

Every one of these paths can deliver the same event **more than once**. An **idempotent** handler gives the same result however many times it runs: it records each order ID it has processed (for example with a conditional write to DynamoDB) and skips repeats. **Powertools for AWS Lambda** has an idempotency utility that does this with a DynamoDB table.

## Worked example: an on-failure destination

```python
import boto3
lam = boto3.client("lambda")

lam.put_function_event_invoke_config(
    FunctionName="orders",
    MaximumRetryAttempts=1,
    MaximumEventAgeInSeconds=3600,
    DestinationConfig={"OnFailure": {
        "Destination": "arn:aws:sqs:us-east-1:111122223333:orders-failed"}},
)
```

Failed asynchronous events now get one retry, wait at most an hour, then land in `orders-failed` with the error details. The execution role needs `sqs:SendMessage` on that queue.

## Try it

1. Create an SQS queue `dev-failed` and a Python function `dev-fail` whose handler raises an exception.
2. Give the function's role `sqs:SendMessage` on the queue, then under **Configuration > Asynchronous invocation** set retries to 0 and add `dev-failed` as the on-failure destination.
3. In AWS CloudShell, run `aws lambda invoke --function-name dev-fail --invocation-type Event --cli-binary-format raw-in-base64-out --payload '{"total": -1}' out.json`.
4. Receive the message from `dev-failed` and read `requestContext` and `responsePayload`.
5. Clean up: delete the function, its log group and the queue.

## Exam tips

- Asynchronous: up to 2 retries and up to 6 hours, then a destination or DLQ, else the event is lost.
- Destinations carry request and response details and support success and failure; DLQs carry only the failed payload.
- SQS sources use the queue's redrive policy and ReportBatchItemFailures, not Lambda destinations.
- A failing stream batch blocks its shard: use bisect, retry limits, record age and an on-failure destination.

## Key terms

- **Destination**: where Lambda sends a record of a successful or failed invocation.
- **Dead-letter queue**: a queue or topic that keeps messages that failed every attempt.
- **ReportBatchItemFailures**: returning only the failed items of a batch.
- **Idempotent**: safe to run more than once with the same result.
