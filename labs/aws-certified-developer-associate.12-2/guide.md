# Lab: Find a slow dependency with OpenTelemetry, X-Ray traces and Application Signals

**Goal:** turn on **CloudWatch Application Signals** for two Lambda functions, which adds the AWS Lambda layer for OpenTelemetry and traces every AWS SDK call without code changes. Then use the traces to find which downstream call makes some requests slow, search traces with an X-Ray filter expression, and read the service's latency and fault metrics.

**Where and cost:** your own AWS account, in AWS CloudShell, the Lambda console and the CloudWatch console (us-east-1). About 30 minutes. The first 100,000 X-Ray traces recorded each month are free. Application Signals has 3 months of free usage per account, up to set limits; this lab sends a few dozen requests, far inside both. A few dozen Lambda invocations and DynamoDB reads cost a fraction of a cent on your credits.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab. Lab 12.1 turned on basic Lambda active tracing; this lab goes further, into the calls your code makes.

A note on the X-Ray SDK: the AWS X-Ray SDKs and daemon entered maintenance mode on 25 February 2026 (security fixes only). AWS recommends OpenTelemetry for new work, which is what this lab uses. Traces still land in X-Ray.

## 1. A table and two functions

`dva-front` reads a customer from DynamoDB, then calls `dva-pricing`. Pricing is slow for one customer.

```bash
aws dynamodb create-table --table-name dva-customers --billing-mode PAY_PER_REQUEST \
  --attribute-definitions AttributeName=id,AttributeType=S --key-schema AttributeName=id,KeyType=HASH \
  --query TableDescription.TableStatus --output text
aws dynamodb wait table-exists --table-name dva-customers
for c in c1:silver c2:gold c3:silver; do
  aws dynamodb put-item --table-name dva-customers --item "{\"id\":{\"S\":\"${c%%:*}\"},\"tier\":{\"S\":\"${c##*:}\"}}"
done
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-trace-role --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
for p in service-role/AWSLambdaBasicExecutionRole CloudWatchLambdaApplicationSignalsExecutionRolePolicy; do
  aws iam attach-role-policy --role-name dva-trace-role --policy-arn arn:aws:iam::aws:policy/$p
done
aws iam put-role-policy --role-name dva-trace-role --policy-name app --policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[
 {\"Effect\":\"Allow\",\"Action\":\"dynamodb:GetItem\",\"Resource\":\"arn:aws:dynamodb:us-east-1:$ACCOUNT:table/dva-customers\"},
 {\"Effect\":\"Allow\",\"Action\":\"lambda:InvokeFunction\",\"Resource\":\"arn:aws:lambda:us-east-1:$ACCOUNT:function:dva-pricing\"}]}"
mkdir -p pricing front
cat > pricing/app.py <<'EOF'
import time


def lambda_handler(event, context):
    if event["tier"] == "gold":
        time.sleep(1.5)  # the slow path: a "legacy" discount engine
    return {"price": 90 if event["tier"] == "gold" else 100}
EOF
cat > front/app.py <<'EOF'
import json

import boto3

table = boto3.resource("dynamodb").Table("dva-customers")
lam = boto3.client("lambda")


def lambda_handler(event, context):
    customer = table.get_item(Key={"id": event["customer"]})["Item"]
    resp = lam.invoke(FunctionName="dva-pricing", Payload=json.dumps({"tier": customer["tier"]}))
    price = json.loads(resp["Payload"].read())["price"]
    return {"customer": event["customer"], "tier": customer["tier"], "price": price}
EOF
(cd pricing && zip -q ../pricing.zip app.py); (cd front && zip -q ../front.zip app.py)
sleep 10
for f in pricing front; do
  aws lambda create-function --function-name dva-$f --runtime python3.13 --handler app.lambda_handler \
    --role arn:aws:iam::$ACCOUNT:role/dva-trace-role --zip-file fileb://$f.zip --timeout 10 \
    --query FunctionName --output text
done
```

The role carries the managed policy `CloudWatchLambdaApplicationSignalsExecutionRolePolicy`, which lets the OpenTelemetry layer send traces and Application Signals data.

## 2. Turn on Application Signals

First, once per account, let Application Signals discover your services:

1. Open **CloudWatch**. In the left menu, under **Application Signals**, choose **Services**.
2. If you see **Start discovering your Services**, choose it, select the check box, and choose **Start discovering Services**. If the Services page already lists services or offers **Enable Application Signals**, discovery is already on.

Then, for **each** function, `dva-front` and `dva-pricing`:

1. Open **Lambda**, choose the function, then **Configuration**, **Monitoring and operations tools**, and **Edit**.
2. In the **CloudWatch Application Signals and X-Ray** section, select both options: the one that collects application traces and standard application metrics with **Application Signals**, and the one that collects **Lambda service traces** with X-Ray.
3. Choose **Save**.

Check what the console added to `dva-front`:

```bash
aws lambda get-function-configuration --function-name dva-front \
  --query '[TracingConfig.Mode, Environment.Variables.AWS_LAMBDA_EXEC_WRAPPER, Layers[0].Arn]' --output text
```

Output: `Active`, `/opt/otel-instrument`, and an ARN for the AWS Lambda layer for OpenTelemetry (for Python, `AWSOpenTelemetryDistroPython`). The wrapper script starts OpenTelemetry before your handler and instruments the AWS SDK calls. You didn't change any code.

## 3. Send traffic

```bash
for i in $(seq 1 10); do
  for c in c1 c2 c3; do
    aws lambda invoke --function-name dva-front --payload "{\"customer\":\"$c\"}" \
      --cli-binary-format raw-in-base64-out out.json > /dev/null && cat out.json && echo
  done
done
```

Thirty requests. The calls for `c2` (the gold customer) are visibly slower. Wait about 3 minutes for traces and metrics to arrive.

## 4. Find the slow call in a trace

1. In **CloudWatch**, open **X-Ray traces**, then **Traces** (or **Trace map**).
2. In the query box, enter this filter expression and run it for the last 15 minutes:

   ```
   responsetime > 1
   ```

   Only the slow traces are listed: the `c2` requests, and possibly the very first request, which included the cold starts of both functions.
3. Open one. The timeline shows the `dva-front` invocation and, inside it, a span for the DynamoDB `GetItem` call (a few milliseconds) and a span for the Lambda `Invoke` call to `dva-pricing` (about 1.5 seconds). The **Invoke** span is where the time goes.
4. Open a fast trace (`responsetime < 1`) and compare: the same two calls, with a short `Invoke`.

Without tracing, the logs would only tell you that `dva-front` is sometimes slow. The trace shows **which dependency** is slow and for which requests. Other useful filter expressions: `fault` (5xx errors), `error` (4xx), `service("dva-front")`, and `annotation[key] = "value"` for annotations your code adds.

## 5. Read the service in Application Signals

1. In **CloudWatch**, open **Application Signals**, **Services**. `dva-front` and `dva-pricing` are listed (it can take a few minutes).
2. Choose `dva-front`. The **Service operations** tab shows latency (p99, p90, p50), volume, faults and errors.
3. Open the **Dependencies** tab: `dva-front` calls DynamoDB and `dva-pricing`, and the dependency latency shows the pricing call as the slow one.
4. Open **Application Map** (or **Trace map**) to see the three nodes and the edges between them.

From a service you could create a **service level objective (SLO)**, for example "p99 latency under 1 second, 99% of the time"; don't create one in this lab.

## Check your work

- `dva-front` has active tracing, the `/opt/otel-instrument` wrapper and the OpenTelemetry layer.
- The filter `responsetime > 1` lists only the slow traces, and their timeline shows the Lambda `Invoke` span taking about 1.5 seconds.
- Application Signals lists `dva-front` with its dependencies.

## Clean up

```bash
for f in front pricing; do
  aws lambda delete-function --function-name dva-$f
  aws logs delete-log-group --log-group-name /aws/lambda/dva-$f
done
aws dynamodb delete-table --table-name dva-customers --query TableDescription.TableStatus --output text
aws iam delete-role-policy --role-name dva-trace-role --policy-name app
for p in service-role/AWSLambdaBasicExecutionRole CloudWatchLambdaApplicationSignalsExecutionRolePolicy; do
  aws iam detach-role-policy --role-name dva-trace-role --policy-arn arn:aws:iam::aws:policy/$p
done
aws iam delete-role --role-name dva-trace-role
rm -rf pricing front pricing.zip front.zip lambda-trust.json out.json
```

Traces and Application Signals metrics expire on their own. Service discovery stays on; it has no charge without telemetry.

## Troubleshooting

- **The Edit page has no Application Signals section**: check you are in a Region that supports it (us-east-1 does) and that the runtime is Python 3.13.
- **No traces after 5 minutes**: check the output of the step 2 command; if the wrapper or layer is missing, save the setting again. Make sure the role still has `CloudWatchLambdaApplicationSignalsExecutionRolePolicy`.
- **The trace shows the function but no `GetItem` or `Invoke` spans**: the layer instruments the AWS SDK by default; check `AWS_LAMBDA_EXEC_WRAPPER` is set on `dva-front`, then send traffic again.
- **The pricing call shows as a separate trace**: open `dva-pricing`'s trace to see the 1.5-second sleep in its own invocation; the `Invoke` span in `dva-front` still shows the wait.
- **`AccessDeniedException` calling `dva-pricing`**: check the inline policy names your account ID.
