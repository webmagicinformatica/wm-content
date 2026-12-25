# Lab: Process an SQS queue with Lambda and report partial batch failures

**Goal:** connect an Amazon SQS queue to an AWS Lambda function with an event source mapping, return **partial batch failures** so that only the failed messages are retried, and watch the poison messages land in a dead-letter queue while the good ones are processed once.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS console (us-east-1). About 25 minutes. A few dozen Lambda invocations and SQS requests fit within the Lambda and SQS always-free allowances; anything beyond is a fraction of a cent, deducted from your credits.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab: later steps use variables set in earlier ones.

## 1. Queues with a dead-letter queue

```bash
DLQ_URL=$(aws sqs create-queue --queue-name dva-jobs-dlq --query QueueUrl --output text)
DLQ_ARN=$(aws sqs get-queue-attributes --queue-url $DLQ_URL --attribute-names QueueArn --query Attributes.QueueArn --output text)
cat > q-attrs.json <<EOF
{"VisibilityTimeout": "30",
 "RedrivePolicy": "{\"deadLetterTargetArn\":\"$DLQ_ARN\",\"maxReceiveCount\":\"2\"}"}
EOF
Q_URL=$(aws sqs create-queue --queue-name dva-jobs --attributes file://q-attrs.json --query QueueUrl --output text)
Q_ARN=$(aws sqs get-queue-attributes --queue-url $Q_URL --attribute-names QueueArn --query Attributes.QueueArn --output text)
echo $Q_URL
```

A message that is received twice without being deleted moves to `dva-jobs-dlq`. The visibility timeout (30 seconds) is longer than the function's timeout (5 seconds), so a message being processed isn't handed to another invocation.

## 2. The function

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
ROLE_ARN=$(aws iam create-role --role-name dva-jobs-role --assume-role-policy-document file://lambda-trust.json \
  --query Role.Arn --output text)
aws iam attach-role-policy --role-name dva-jobs-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaSQSQueueExecutionRole
cat > app.py <<'EOF'
import json


def lambda_handler(event, context):
    failures = []
    for record in event["Records"]:
        body = json.loads(record["body"])
        if body.get("sku") == "BROKEN":
            print(json.dumps({"result": "failed", "job": body["job"],
                              "receive": record["attributes"]["ApproximateReceiveCount"]}))
            failures.append({"itemIdentifier": record["messageId"]})
        else:
            print(json.dumps({"result": "processed", "job": body["job"]}))
    return {"batchItemFailures": failures}
EOF
zip -q fn.zip app.py
sleep 10
aws lambda create-function --function-name dva-jobs --runtime python3.13 --handler app.lambda_handler \
  --role $ROLE_ARN --zip-file fileb://fn.zip --timeout 5 --query State --output text
```

The managed policy `AWSLambdaSQSQueueExecutionRole` lets the function receive and delete messages and write logs. The function returns the `messageId` of each message it couldn't process in `batchItemFailures`; an empty list means the whole batch succeeded.

## 3. Connect the queue with an event source mapping

```bash
aws lambda create-event-source-mapping --function-name dva-jobs --event-source-arn $Q_ARN \
  --batch-size 10 --maximum-batching-window-in-seconds 5 \
  --function-response-types ReportBatchItemFailures --query State --output text
```

Output: `Creating`. Wait until it is `Enabled` before sending messages:

```bash
until [ "$(aws lambda list-event-source-mappings --function-name dva-jobs --query 'EventSourceMappings[0].State' --output text)" = Enabled ]; do sleep 5; done; echo Enabled
```

 Lambda now polls the queue for you, collects up to 10 messages or waits up to 5 seconds, and invokes the function with the batch. `ReportBatchItemFailures` tells Lambda to read `batchItemFailures` from the response.

## 4. Send a batch with two poison messages

```bash
python3 -c '
import json
print(json.dumps([{"Id": str(i), "MessageBody": json.dumps({"job": i, "sku": "BROKEN" if i in (3, 7) else "OK"})}
                  for i in range(1, 11)]))' > batch.json
aws sqs send-message-batch --queue-url $Q_URL --entries file://batch.json --query 'length(Successful)'
```

Output: `10`. The two broken messages need two receives each, 30 seconds apart, so give them time. If the DLQ count in step 5 is still below 2, wait 30 seconds and run the step 5 commands again.

## 5. See what happened

```bash
sleep 120
aws logs filter-log-events --log-group-name /aws/lambda/dva-jobs --filter-pattern '{ $.result = "*" }' \
  --query 'events[].message' --output text | tr '\t' '\n' | sort | uniq -c
aws sqs get-queue-attributes --queue-url $DLQ_URL --attribute-names ApproximateNumberOfMessages \
  --query Attributes.ApproximateNumberOfMessages --output text
```

You see the jobs from 1 to 10, except 3 and 7, marked `processed` **once**; jobs 3 and 7 marked `failed` with receive counts 1 and 2; and the DLQ count `2`.

Without `ReportBatchItemFailures`, a function has to raise an error for a bad message, and then **all ten** messages return to the queue and are processed again, eight of them for nothing. With partial batch responses, only the failed messages are retried. The function must still be **idempotent**: standard queues deliver at least once, so a message can occasionally arrive twice anyway.

## 6. Read the poison messages and the redrive option

1. In the console, open **Amazon SQS**, choose `dva-jobs-dlq`, then **Send and receive messages**, and **Poll for messages**. Open one: its body is `{"job": 3, "sku": "BROKEN"}` (or 7).
2. On the `dva-jobs-dlq` page, read **Start DLQ redrive**: after fixing the bug, you'd move the messages back to the source queue from here. Don't start it now (the function would fail them again).

## Check your work

- The logs show eight jobs `processed` once and jobs 3 and 7 `failed` twice each.
- `dva-jobs-dlq` holds 2 messages.

## Clean up

```bash
UUID=$(aws lambda list-event-source-mappings --function-name dva-jobs --query 'EventSourceMappings[0].UUID' --output text)
aws lambda delete-event-source-mapping --uuid $UUID --query State --output text
aws lambda delete-function --function-name dva-jobs
aws sqs delete-queue --queue-url $Q_URL
aws sqs delete-queue --queue-url $DLQ_URL
aws iam detach-role-policy --role-name dva-jobs-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaSQSQueueExecutionRole
aws iam delete-role --role-name dva-jobs-role
aws logs delete-log-group --log-group-name /aws/lambda/dva-jobs
rm -f q-attrs.json lambda-trust.json app.py fn.zip batch.json
```

## Troubleshooting

- **`InvalidParameterValueException: The role defined for the function cannot be assumed by Lambda`**: the role is a few seconds old; wait 10 seconds and run `create-function` again.
- **`create-event-source-mapping` fails with a visibility timeout error**: the queue's visibility timeout must be at least the function timeout; keep 30 and 5 as in the lab.
- **No log lines yet**: the mapping may still be `Creating`; check with `aws lambda list-event-source-mappings --function-name dva-jobs --query 'EventSourceMappings[0].State'` and wait.
- **Jobs 3 and 7 fail only once and the DLQ stays empty**: `ReportBatchItemFailures` is missing from the mapping, so Lambda ignores `batchItemFailures` and deletes the whole batch; add it with `aws lambda update-event-source-mapping --uuid <uuid> --function-response-types ReportBatchItemFailures`.
- **Variables are empty after CloudShell restarted**: get the queue URLs again with `aws sqs get-queue-url --queue-name dva-jobs` (and `dva-jobs-dlq`).
