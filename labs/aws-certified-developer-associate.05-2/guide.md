# Lab: Step Functions for developers: Map, Retry, Catch, and Express vs Standard

**Goal:** build a state machine that prices a list of items in parallel with a **Map** state, retries a flaky Lambda function with exponential backoff, catches a failure and returns a fallback instead of failing the whole run, call it synchronously as an **Express** workflow, then run the same definition as a **Standard** workflow and compare what each gives you.

**Where and cost:** your own AWS account, in AWS CloudShell and the Step Functions console (us-east-1). About 30 minutes. A few executions with about 20 state transitions each, a few Lambda invocations and a few KB of logs cost a fraction of a cent on your credits.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab.

## 1. A flaky pricing function

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-price-fn-role --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-price-fn-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
cat > app.py <<'EOF'
import random

PRICES = {"A": 12.5, "B": 99.0, "C": 7.25}


class PriceServiceDown(Exception):
    pass


def lambda_handler(event, context):
    sku = event["sku"]
    if sku == "B":
        raise PriceServiceDown("pricing backend unavailable for B")  # always fails
    if sku == "C" and random.random() < 0.5:
        raise PriceServiceDown("timeout talking to pricing backend")  # fails half the time
    return {"sku": sku, "price": PRICES[sku]}
EOF
zip -q fn.zip app.py
sleep 10
FN_ARN=$(aws lambda create-function --function-name dva-price --runtime python3.13 --handler app.lambda_handler \
  --role arn:aws:iam::$ACCOUNT:role/dva-price-fn-role --zip-file fileb://fn.zip --query FunctionArn --output text)
echo $FN_ARN
```

The function raises a custom exception. Step Functions sees its class name, `PriceServiceDown`, as the **error name**, so the state machine can retry or catch it by name.

## 2. A role for the state machine

```bash
cat > sfn-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "states.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-pricing-sfn-role --assume-role-policy-document file://sfn-trust.json --query Role.Arn --output text
cat > sfn-policy.json <<EOF
{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Action": "lambda:InvokeFunction", "Resource": ["$FN_ARN", "$FN_ARN:*"]},
  {"Effect": "Allow", "Action": ["logs:CreateLogDelivery", "logs:GetLogDelivery", "logs:UpdateLogDelivery",
    "logs:DeleteLogDelivery", "logs:ListLogDeliveries", "logs:PutResourcePolicy",
    "logs:DescribeResourcePolicies", "logs:DescribeLogGroups"], "Resource": "*"}
]}
EOF
aws iam put-role-policy --role-name dva-pricing-sfn-role --policy-name invoke-and-log --policy-document file://sfn-policy.json
```

The role may invoke only this function, and set up log delivery (Express workflows keep their history in CloudWatch Logs).

## 3. The definition

```bash
cat > pricing.asl.json <<EOF
{
  "Comment": "Price every item; retry flaky calls; fall back instead of failing",
  "StartAt": "PriceAll",
  "States": {
    "PriceAll": {
      "Type": "Map",
      "ItemsPath": "$.items",
      "MaxConcurrency": 5,
      "ItemProcessor": {
        "ProcessorConfig": {"Mode": "INLINE"},
        "StartAt": "GetPrice",
        "States": {
          "GetPrice": {
            "Type": "Task",
            "Resource": "arn:aws:states:::lambda:invoke",
            "Parameters": {"FunctionName": "$FN_ARN", "Payload.$": "$"},
            "ResultSelector": {"sku.$": "$.Payload.sku", "price.$": "$.Payload.price"},
            "Retry": [{"ErrorEquals": ["PriceServiceDown"], "IntervalSeconds": 1, "MaxAttempts": 3, "BackoffRate": 2}],
            "Catch": [{"ErrorEquals": ["States.ALL"], "ResultPath": "$.error", "Next": "Fallback"}],
            "End": true
          },
          "Fallback": {
            "Type": "Pass",
            "Parameters": {"sku.$": "$.sku", "price": null, "note": "price unavailable, try later"},
            "End": true
          }
        }
      },
      "End": true
    }
  }
}
EOF
```

What each part does:

- **Map** runs `GetPrice` for every item in `items`, up to 5 at a time.
- **Retry** catches `PriceServiceDown` and tries again after 1, 2 and 4 seconds (`BackoffRate` 2), three retries in all.
- **Catch** runs only when the retries are used up: it keeps the original input, stores the error under `error`, and goes to `Fallback`.
- `$.items` and `$.sku` stay literal because the heredoc only replaces `$FN_ARN`, a shell variable; JSONPath expressions starting `$.` are left alone.

## 4. Run it as a synchronous Express workflow

```bash
aws logs create-log-group --log-group-name /aws/vendedlogs/states/dva-pricing
cat > logging.json <<EOF
{"level": "ALL", "includeExecutionData": true,
 "destinations": [{"cloudWatchLogsLogGroup": {"logGroupArn": "arn:aws:logs:us-east-1:$ACCOUNT:log-group:/aws/vendedlogs/states/dva-pricing:*"}}]}
EOF
sleep 10
EXPRESS=$(aws stepfunctions create-state-machine --name dva-pricing-express --type EXPRESS \
  --definition file://pricing.asl.json --role-arn arn:aws:iam::$ACCOUNT:role/dva-pricing-sfn-role \
  --logging-configuration file://logging.json --query stateMachineArn --output text)
aws stepfunctions start-sync-execution --state-machine-arn $EXPRESS \
  --input '{"items": [{"sku": "A"}, {"sku": "B"}, {"sku": "C"}]}' \
  --query '[status, output, billingDetails.billedDurationInMilliseconds]' --output text
```

The call waits for the result and prints `SUCCEEDED`, the output and the billed duration. The output has three entries:

- `A` with price 12.5,
- `B` with `"price": null` and the fallback note (it failed on every try, so `Catch` took over),
- `C` with price 7.25 (its random failures were retried; very rarely it fails four times in a row and also gets the fallback).

The run took a few seconds because of the retries on `B`: 1 + 2 + 4 seconds of backoff. Run the command two or three more times and see that the result stays the same shape.

An Express workflow called with `start-sync-execution` is a good fit behind an API: it returns the answer in the same request, and it is billed by number of requests and duration.

## 5. Read the Express history in CloudWatch Logs

```bash
aws logs filter-log-events --log-group-name /aws/vendedlogs/states/dva-pricing \
  --filter-pattern '"TaskFailed"' --query 'length(events)'
```

The number counts the failed task attempts across your runs: at least four per run: four for `B` (the first try and three retries), plus any random failures of `C`. Express workflows have no execution history in the console list beyond what you log, so logging is how you debug them.

## 6. Run the same definition as a Standard workflow

```bash
STANDARD=$(aws stepfunctions create-state-machine --name dva-pricing-standard --type STANDARD \
  --definition file://pricing.asl.json --role-arn arn:aws:iam::$ACCOUNT:role/dva-pricing-sfn-role \
  --query stateMachineArn --output text)
EXEC=$(aws stepfunctions start-execution --state-machine-arn $STANDARD \
  --input '{"items": [{"sku": "A"}, {"sku": "B"}, {"sku": "C"}]}' --query executionArn --output text)
sleep 15
aws stepfunctions describe-execution --execution-arn $EXEC --query status --output text
aws stepfunctions get-execution-history --execution-arn $EXEC --query 'length(events)'
```

`start-execution` returns at once (asynchronous); 15 seconds later the status is `SUCCEEDED`, and the execution history has several dozen events, kept by Step Functions for 90 days.

Open **Step Functions**, **State machines**, `dva-pricing-standard`, and choose the execution. In **Graph view**, choose the Map state, then pick the iteration for `B` in the iteration selector: you see each retry and the jump to `Fallback`, with inputs and outputs at every step.

| | Standard | Express |
|---|---|---|
| Longest run | 1 year | 5 minutes |
| Execution semantics | exactly once | at least once (async), at most once (sync) |
| History | in Step Functions, 90 days | in CloudWatch Logs, if enabled |
| Priced by | state transitions | requests and duration |
| Good for | long business processes, human approval | high-volume, short event processing and APIs |

## Check your work

- The Express run returned `SUCCEEDED` with prices for `A` and `C` and the fallback for `B`.
- CloudWatch Logs shows the failed attempts for `B`.
- The Standard execution's graph shows the retries and the `Fallback` state.

## Clean up

```bash
aws stepfunctions delete-state-machine --state-machine-arn $EXPRESS
aws stepfunctions delete-state-machine --state-machine-arn $STANDARD
aws lambda delete-function --function-name dva-price
aws iam delete-role-policy --role-name dva-pricing-sfn-role --policy-name invoke-and-log
aws iam delete-role --role-name dva-pricing-sfn-role
aws iam detach-role-policy --role-name dva-price-fn-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-price-fn-role
aws logs delete-log-group --log-group-name /aws/vendedlogs/states/dva-pricing
aws logs delete-log-group --log-group-name /aws/lambda/dva-price
rm -f lambda-trust.json sfn-trust.json sfn-policy.json app.py fn.zip pricing.asl.json logging.json
```

## Troubleshooting

- **`AccessDeniedException` when creating the Express state machine**: the role's log delivery permissions haven't spread yet; wait 10 seconds and try again.
- **`InvalidDefinition`**: check that `FunctionName` in `pricing.asl.json` holds your function ARN (`grep FunctionName pricing.asl.json`); if it is empty, set `FN_ARN` and recreate the file.
- **The whole run fails instead of falling back**: the `Catch` block is missing or its `Next` doesn't match the state name `Fallback`.
- **`C` always gets the fallback**: it fails at random; run again. Four failures in a row happen about one time in sixteen.
