# Lab: A Step Functions workflow with retries, a compensation path and idempotent starts

## Goal

Build a small payment workflow in AWS Step Functions that **retries** a transient error with exponential backoff, sends a permanent error straight to a **compensation** step, and uses unique execution names so the same order cannot be processed twice.

## Where and cost

- Your own AWS account: AWS CloudShell and the Step Functions console in us-east-1.
- About 30 minutes.
- Cost: nothing in practice. A few dozen Standard workflow state transitions and Lambda invocations, far inside the monthly free allowances of both services.

## Before you start

- Watch the lessons "Messaging guarantees: delivery, ordering and idempotency with SQS, SNS, EventBridge and Kinesis" and "Durable workflows: AWS Step Functions and Lambda durable functions".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: A Lambda function that fails on purpose

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
cat > charge.py <<'PY'
class TransientError(Exception):
    pass

class ValidationError(Exception):
    pass

def handler(event, context):
    mode = event.get("mode", "ok")
    if mode == "flaky":
        raise TransientError("card network timed out")
    if mode == "bad":
        raise ValidationError("card number is invalid")
    return {"order": event.get("order"), "charged": True}
PY
zip -q charge.zip charge.py
aws iam create-role --role-name sap-sfn-lambda --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name sap-sfn-lambda \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
sleep 10
FN=$(aws lambda create-function --function-name sap-charge --runtime python3.13 --handler charge.handler \
  --zip-file fileb://charge.zip --role arn:aws:iam::$ACCOUNT:role/sap-sfn-lambda \
  --query FunctionArn --output text)
echo $FN
```

If `create-function` says the role cannot be assumed, wait 10 seconds and run it again.

## Step 2: The workflow definition

```bash
cat > payment.asl.json <<JSON
{"Comment":"Charge a card, retry transient errors, compensate on failure",
 "StartAt":"Charge",
 "States":{
  "Charge":{"Type":"Task","Resource":"arn:aws:states:::lambda:invoke",
    "Parameters":{"FunctionName":"$FN","Payload.$":"$"},
    "OutputPath":"$.Payload",
    "Retry":[{"ErrorEquals":["TransientError"],"IntervalSeconds":2,"BackoffRate":2,"MaxAttempts":2}],
    "Catch":[{"ErrorEquals":["States.ALL"],"ResultPath":"$.error","Next":"Refund"}],
    "Next":"Done"},
  "Refund":{"Type":"Pass","Result":"refund issued","ResultPath":"$.compensation","Next":"PaymentFailed"},
  "PaymentFailed":{"Type":"Fail","Error":"PaymentFailed","Cause":"The charge failed and was compensated"},
  "Done":{"Type":"Succeed"}}}
JSON
```

- **Retry** handles only `TransientError`: two more attempts, after 2 and then 4 seconds.
- **Catch** handles every error left over, including `TransientError` after the retries run out, and records it in `$.error` before the compensation step.
- `ValidationError` is not retried: retrying a permanent error only wastes time and money.

## Step 3: Create the state machine

```bash
aws iam create-role --role-name sap-sfn-role --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"states.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam put-role-policy --role-name sap-sfn-role --policy-name invoke --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"lambda:InvokeFunction\",\"Resource\":[\"$FN\",\"$FN:*\"]}]}"
sleep 10
SM=$(aws stepfunctions create-state-machine --name sap-payment --type STANDARD \
  --definition file://payment.asl.json --role-arn arn:aws:iam::$ACCOUNT:role/sap-sfn-role \
  --query stateMachineArn --output text)
echo $SM
```

## Step 4: Run three orders

```bash
for M in ok flaky bad; do
  aws stepfunctions start-execution --state-machine-arn $SM --name order-$M-1 \
    --input "{\"order\":\"$M-1\",\"mode\":\"$M\"}" --query executionArn --output text
done
sleep 15
for M in ok flaky bad; do
  E=arn:aws:states:us-east-1:$ACCOUNT:execution:sap-payment:order-$M-1
  echo "$M: $(aws stepfunctions describe-execution --execution-arn $E --query status --output text)," \
    "attempts=$(aws stepfunctions get-execution-history --execution-arn $E --query "length(events[?type=='TaskScheduled'])")"
done
```

Expected:

```
ok: SUCCEEDED, attempts=1
flaky: FAILED, attempts=3
bad: FAILED, attempts=1
```

The flaky order was tried three times (the first try and two retries) before it was compensated; the bad order went to compensation at once.

In the console, open **Step Functions > State machines > sap-payment**, choose the `order-flaky-1` execution and look at the **Graph view** and **Events**. The `Charge` state shows the failed attempts, then `Refund` and `PaymentFailed`. Choose `Refund` and read its output: it carries both `error` (with `"Error": "TransientError"`) and `compensation`.

## Step 5: Make starts idempotent with the execution name

Send the `ok` order again with the same name:

```bash
aws stepfunctions start-execution --state-machine-arn $SM --name order-ok-1 \
  --input '{"order":"ok-1","mode":"ok"}'
```

It fails with `ExecutionAlreadyExists`. A Standard workflow execution name must be unique in the state machine for 90 days, so using the order ID as the name turns a duplicate message (for example, a redelivered SQS message) into a rejected start rather than a second charge. While the first execution is still running, the same name **and** the same input return the original execution instead of an error.

## Check your work

- `order-ok-1` succeeded with one attempt.
- `order-flaky-1` made three attempts and then ran the compensation path.
- `order-bad-1` was not retried.
- Starting `order-ok-1` again was refused.

## Clean up

```bash
aws stepfunctions delete-state-machine --state-machine-arn $SM
aws lambda delete-function --function-name sap-charge
aws logs delete-log-group --log-group-name /aws/lambda/sap-charge
aws iam delete-role-policy --role-name sap-sfn-role --policy-name invoke
aws iam delete-role --role-name sap-sfn-role
aws iam detach-role-policy --role-name sap-sfn-lambda --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name sap-sfn-lambda
```

## Troubleshooting

- **All three executions fail with `Lambda.AWSLambdaException` or `AccessDenied`:** the state machine role was not ready; run Step 4 again with new names (for example `order-$M-2`).
- **`flaky` shows `attempts=1`:** the `ErrorEquals` value must match the exception class name exactly, `TransientError`.
- **`ExecutionDoesNotExist` in the status loop:** an execution failed to start; check the output of the first loop.
