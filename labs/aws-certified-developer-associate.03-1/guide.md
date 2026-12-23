# Lab: Build a Lambda function with test events, an alias and an on-failure destination

**Goal:** build a Python Lambda function with your own memory, timeout and environment settings, test it, send failed asynchronous invocations to an SQS queue, and put a version behind an alias.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 25 minutes. A few dozen Lambda invocations and SQS requests fit well within the Lambda and SQS free tiers.

**Before you start:**

- Sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- Create the execution role the function will use. It trusts the Lambda service and has the AWS managed policy for writing logs:

```bash
cat > lambda-trust.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}
  ]
}
EOF
aws iam create-role --role-name dva-orders-role \
  --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-orders-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
```

The first command prints the role ARN. The second prints nothing when it works.

## 1. Create the function

1. Open **Lambda > Functions > Create function**.
2. Choose **Author from scratch**. Function name: `dva-orders`. Runtime: the newest **Python 3.x** in the list. Architecture: leave the default.
3. Expand **Change default execution role**, choose **Use an existing role** and select `dva-orders-role`. Choose **Create function**.
4. On the **Code** tab, replace `lambda_function.py` with:

```python
import json
import os

STAGE = os.environ.get("STAGE", "unknown")


def lambda_handler(event, context):
    order_id = event.get("orderId")
    total = event.get("total", 0)
    print(json.dumps({"stage": STAGE, "orderId": order_id, "total": total}))
    return {"orderId": order_id, "status": "ACCEPTED", "stage": STAGE}
```

5. Choose **Deploy**.
6. Open **Configuration > General configuration > Edit**. Memory: `256` MB. Timeout: `0` min `10` sec. Choose **Save**.
7. Open **Configuration > Environment variables > Edit > Add environment variable**. Key: `STAGE`, Value: `dev`. Choose **Save**.

`STAGE` is read once, when the execution environment starts, because the line sits outside the handler.

## 2. Test with a console test event

1. Open the **Test** tab. Choose **Create new event**. Event name: `good-order`. Event JSON:

```json
{"orderId": "o-100", "customerId": "c-1", "total": 42.5}
```

2. Choose **Save**, then **Test**.
3. Expand **Details**. The response is `{"orderId": "o-100", "status": "ACCEPTED", "stage": "dev"}`.
4. Read the **Log output**. Your JSON line is there, followed by a `REPORT` line with **Duration**, **Billed Duration**, **Memory Size: 256 MB** and **Max Memory Used**. The first test also shows **Init Duration**, the cold start.

## 3. Fail on a negative total

On the **Code** tab, add these two lines just before `return`, keeping the same indentation:

```python
    if total < 0:
        raise ValueError(f"Order {order_id} has a negative total: {total}")
```

Choose **Deploy**. Run the `good-order` test again to check it still succeeds.

## 4. Add an on-failure destination

1. Create the queue in CloudShell and let the role send to it:

```bash
QURL=$(aws sqs create-queue --queue-name dva-orders-failed --query QueueUrl --output text)
QARN=$(aws sqs get-queue-attributes --queue-url "$QURL" --attribute-names QueueArn --query Attributes.QueueArn --output text)
aws iam put-role-policy --role-name dva-orders-role --policy-name dva-orders-destination \
  --policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"sqs:SendMessage\",\"Resource\":\"$QARN\"}]}"
echo $QARN
```

2. In the Lambda console, in the **Function overview**, choose **Add destination**.
3. Source: **Asynchronous invocation**. Condition: **On failure**. Destination type: **SQS queue**. Destination: `dva-orders-failed`. Choose **Save**.
4. Open **Configuration > Asynchronous invocation > Edit**. Retry attempts: `0`. Choose **Save**.

CLI fallback for steps 2 to 4:

```bash
aws lambda put-function-event-invoke-config --function-name dva-orders \
  --maximum-retry-attempts 0 \
  --destination-config "{\"OnFailure\":{\"Destination\":\"$QARN\"}}"
```

With zero retries, a failed event goes to the destination at once instead of after up to two retries.

## 5. Invoke asynchronously and read the failure record

```bash
aws lambda invoke --function-name dva-orders --invocation-type Event \
  --cli-binary-format raw-in-base64-out \
  --payload '{"orderId": "o-bad", "total": -5}' response.json
```

Expected: `"StatusCode": 202`. Lambda queued the event and returned before the function ran, so `response.json` is empty. Now read the queue (wait up to 20 seconds for the message):

```bash
aws sqs receive-message --queue-url "$QURL" --wait-time-seconds 20 \
  --query 'Messages[0].Body' --output text | python3 -m json.tool
```

The record has four parts:

- `requestContext`: the `requestId`, the `functionArn`, `"condition": "RetriesExhausted"` and `approximateInvokeCount: 1`.
- `requestPayload`: your original event.
- `responseContext`: `"functionError": "Unhandled"` and the executed version.
- `responsePayload`: `errorType` `ValueError` and your `errorMessage`.

## 6. Publish version 1 and create the live alias

1. Choose **Actions > Publish new version**. Version description: `v1`. Choose **Publish**.
2. Open the **Aliases** tab and choose **Create alias**. Name: `live`. Version: `1`. Choose **Save**.
3. Invoke the alias from CloudShell:

```bash
aws lambda invoke --function-name dva-orders:live \
  --cli-binary-format raw-in-base64-out \
  --payload '{"orderId": "o-101", "total": 10}' live.json
cat live.json; echo
```

Expected: `"ExecutedVersion": "1"` in the invoke output, and `live.json` holds the `ACCEPTED` response. `dva-orders:live` is the short form of the alias ARN; the full ARN ends in `:function:dva-orders:live` and works the same way.

CLI fallback: `aws lambda publish-version --function-name dva-orders --description v1`, then `aws lambda create-alias --function-name dva-orders --name live --function-version 1`.

## Check your work

- The `good-order` test succeeded and showed the `REPORT` line.
- The asynchronous invoke with a negative total left a message in `dva-orders-failed` with `requestContext` and `responsePayload`.
- Invoking `dva-orders:live` reported `ExecutedVersion` 1.

## Clean up

```bash
aws lambda delete-function --function-name dva-orders
aws logs delete-log-group --log-group-name /aws/lambda/dva-orders
aws sqs delete-queue --queue-url "$(aws sqs get-queue-url --queue-name dva-orders-failed --query QueueUrl --output text)"
aws iam delete-role-policy --role-name dva-orders-role --policy-name dva-orders-destination
aws iam detach-role-policy --role-name dva-orders-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-orders-role
rm -f lambda-trust.json response.json live.json
```

Each command prints nothing when it works. Deleting the function also deletes its versions, alias and asynchronous settings. The next lab doesn't need anything from this one.
