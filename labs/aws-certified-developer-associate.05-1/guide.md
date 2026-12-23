# Lab: Fan out orders with SNS, SQS filter policies, Lambda and a dead-letter queue

**Goal:** fan one stream of order messages out to two SQS queues, let a filter policy send only large orders to one of them, process that queue with Lambda using partial batch responses, and catch a poison message in a dead-letter queue.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 25 minutes. A few dozen SNS, SQS and Lambda requests stay within the free tiers.

**Before you start:**

- Sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- Create the execution role for the worker function. The AWS managed policy `AWSLambdaSQSQueueExecutionRole` lets it read and delete SQS messages and write logs:

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-orders-worker-role \
  --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-orders-worker-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaSQSQueueExecutionRole
```

## 1. Create the topic and two queues

1. Open **Amazon SNS > Topics > Create topic**. Type: **Standard**. Name: `dva-orders`. Choose **Create topic**.
2. Open **Amazon SQS > Create queue**. Type: **Standard**. Name: `dva-all-orders`. Leave the defaults and choose **Create queue**.
3. Repeat for a standard queue named `dva-big-orders`.

## 2. Subscribe the queues, with raw delivery and a filter

1. In SQS, open `dva-all-orders` and choose **Subscribe to Amazon SNS topic**. Select the `dva-orders` topic and choose **Save**. Subscribing from the SQS console also adds a queue access policy that allows the topic to send messages.
2. Do the same for `dva-big-orders`.
3. Open **SNS > Subscriptions**. Select the subscription whose endpoint ends in `dva-all-orders` and choose **Edit**. Turn on **Enable raw message delivery** and choose **Save changes**.
4. Edit the `dva-big-orders` subscription. Turn on **Enable raw message delivery**. Expand **Subscription filter policy**, turn it on, keep the scope **Message attributes**, and enter:

```json
{"total": [{"numeric": [">", 100]}]}
```

5. Choose **Save changes**. Raw delivery puts your message body straight into SQS instead of wrapping it in an SNS JSON envelope. Filter policy changes can take a minute to apply.

## 3. Publish three orders and count

In CloudShell, look up the ARNs and URLs once:

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
TOPIC=arn:aws:sns:us-east-1:${ACCOUNT_ID}:dva-orders
ALL_URL=$(aws sqs get-queue-url --queue-name dva-all-orders --query QueueUrl --output text)
BIG_URL=$(aws sqs get-queue-url --queue-name dva-big-orders --query QueueUrl --output text)
```

Publish three orders, each with a numeric `total` attribute:

```bash
for t in 20 150 300; do
  aws sns publish --topic-arn "$TOPIC" \
    --message "{\"orderId\": \"o-$t\", \"total\": $t}" \
    --message-attributes "{\"total\": {\"DataType\": \"Number\", \"StringValue\": \"$t\"}}" \
    --query MessageId --output text
done
```

Each publish prints a message ID. Wait a few seconds, then count the messages in each queue:

```bash
for q in "$ALL_URL" "$BIG_URL"; do
  aws sqs get-queue-attributes --queue-url "$q" \
    --attribute-names ApproximateNumberOfMessages --query Attributes.ApproximateNumberOfMessages --output text
done
```

Expected: `3` for `dva-all-orders` and `2` for `dva-big-orders` (150 and 300). To read the bodies, run `aws sqs receive-message --queue-url "$BIG_URL" --max-number-of-messages 10 --query 'Messages[].Body'`.

Empty both queues so the worker starts from a clean state:

```bash
aws sqs purge-queue --queue-url "$ALL_URL"
aws sqs purge-queue --queue-url "$BIG_URL"
```

A purge can take up to 60 seconds to finish, so leave at least a minute before you publish again in step 6.

## 4. Add a dead-letter queue

1. In SQS, create a standard queue named `dva-orders-dlq` with default settings.
2. Open `dva-big-orders` and choose **Edit**. Under **Dead-letter queue**, choose **Enabled**, select `dva-orders-dlq`, and set **Maximum receives** to `2`. Choose **Save**.

CLI fallback:

```bash
DLQ_URL=$(aws sqs create-queue --queue-name dva-orders-dlq --query QueueUrl --output text)
DLQ_ARN=$(aws sqs get-queue-attributes --queue-url "$DLQ_URL" --attribute-names QueueArn --query Attributes.QueueArn --output text)
aws sqs set-queue-attributes --queue-url "$BIG_URL" --attributes \
  "{\"RedrivePolicy\": \"{\\\"deadLetterTargetArn\\\":\\\"$DLQ_ARN\\\",\\\"maxReceiveCount\\\":\\\"2\\\"}\"}"
```

After two receives without a delete, SQS moves the message to the DLQ.

## 5. Attach a Lambda worker with partial batch responses

1. Open **Lambda > Create function > Author from scratch**. Name: `dva-big-orders-worker`. Runtime: the newest **Python 3.x**. **Use an existing role**: `dva-orders-worker-role`. Choose **Create function**.
2. Replace the code and choose **Deploy**:

```python
import json


def process(order):
    if order["total"] > 200:
        raise ValueError(f"total {order['total']} is above the limit")
    print(f"Processed order {order['orderId']} total {order['total']}")


def lambda_handler(event, context):
    failures = []
    for record in event["Records"]:
        try:
            process(json.loads(record["body"]))
        except Exception as err:
            print(f"ERROR message {record['messageId']}: {err}")
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}
```

3. Choose **Add trigger**. Source: **SQS**. SQS queue: `dva-big-orders`. Batch size: `10`. Under the additional settings, select **Report batch item failures**. Choose **Add**.

CLI fallback for the trigger:

```bash
aws lambda create-event-source-mapping --function-name dva-big-orders-worker \
  --event-source-arn arn:aws:sqs:us-east-1:${ACCOUNT_ID}:dva-big-orders \
  --batch-size 10 --function-response-types ReportBatchItemFailures
```

With `ReportBatchItemFailures`, Lambda deletes the messages that succeeded and returns only the failed ones to the queue, instead of retrying the whole batch.

## 6. Send a poison message and watch it reach the DLQ

```bash
for t in 150 250; do
  aws sns publish --topic-arn "$TOPIC" \
    --message "{\"orderId\": \"o-$t\", \"total\": $t}" \
    --message-attributes "{\"total\": {\"DataType\": \"Number\", \"StringValue\": \"$t\"}}" \
    --query MessageId --output text
done
```

The 250 order fails, becomes visible again after the queue's 30-second visibility timeout, fails a second time, and then moves to the DLQ. After about two minutes:

```bash
DLQ_URL=$(aws sqs get-queue-url --queue-name dva-orders-dlq --query QueueUrl --output text)
aws sqs receive-message --queue-url "$DLQ_URL" --wait-time-seconds 10 --query 'Messages[].Body'
```

Expected: one body, `{"orderId": "o-250", "total": 250}`. In the function's **Monitor > View CloudWatch logs**, the latest log stream shows `Processed order o-150 total 150` and two `ERROR message ...: total 250 is above the limit` lines.

## Check your work

- `dva-all-orders` received 3 messages and `dva-big-orders` received 2.
- The 150 order was processed by the worker, and the 250 order ended in `dva-orders-dlq` after two failed attempts.

## Clean up

```bash
UUID=$(aws lambda list-event-source-mappings --function-name dva-big-orders-worker \
  --query 'EventSourceMappings[0].UUID' --output text)
aws lambda delete-event-source-mapping --uuid "$UUID"
aws lambda delete-function --function-name dva-big-orders-worker
aws logs delete-log-group --log-group-name /aws/lambda/dva-big-orders-worker
for q in dva-all-orders dva-big-orders dva-orders-dlq; do
  aws sqs delete-queue --queue-url "$(aws sqs get-queue-url --queue-name $q --query QueueUrl --output text)"
done
aws sns delete-topic --topic-arn "arn:aws:sns:us-east-1:$(aws sts get-caller-identity --query Account --output text):dva-orders"
aws iam detach-role-policy --role-name dva-orders-worker-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaSQSQueueExecutionRole
aws iam delete-role --role-name dva-orders-worker-role
rm -f lambda-trust.json
```

Deleting the topic also deletes its subscriptions. Check that **SNS > Subscriptions** no longer lists them. The next lab doesn't need anything from this one.
