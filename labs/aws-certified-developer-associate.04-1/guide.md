# Lab: Put a REST API in front of Lambda with validation, stages and a usage plan

**Goal:** publish a REST API in Amazon API Gateway that calls Lambda through proxy integration, rejects bad request bodies before Lambda runs, serves a mock health check and requires an API key under a usage plan.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 30 minutes. A few dozen API calls and Lambda invocations fit within the API Gateway and Lambda free tiers (check the current pricing pages if your account is older than 12 months).

**Before you start:**

- Sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- Create the function's execution role:

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-api-role \
  --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-api-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
```

## 1. Create the Lambda function

1. Open **Lambda > Functions > Create function > Author from scratch**. Function name: `dva-api-hello`. Runtime: the newest **Python 3.x**. Under **Change default execution role**, choose **Use an existing role**: `dva-api-role`. Choose **Create function**.
2. Replace `lambda_function.py` with the code below and choose **Deploy**:

```python
import json


def lambda_handler(event, context):
    body = json.loads(event.get("body") or "{}")
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"received": body, "path": event.get("path")}),
    }
```

With proxy integration, API Gateway passes the whole HTTP request as `event` and expects exactly this shape back: `statusCode`, optional `headers`, and `body` as a string.

## 2. Create the REST API and POST /orders

1. Open **API Gateway > APIs > Create API**. Under **REST API**, choose **Build**.
2. Choose **New API**. API name: `dva-api`. API endpoint type: **Regional**. Choose **Create API**.
3. With `/` selected, choose **Create resource**. Resource name: `orders`. Choose **Create resource**.
4. With `/orders` selected, choose **Create method**. Method type: **POST**. Integration type: **Lambda function**. Turn on **Lambda proxy integration**. Lambda function: `us-east-1` and `dva-api-hello`. Choose **Create method**.

The console also adds a resource-based policy to the function so that API Gateway may invoke it.

## 3. Add a model and a request validator

1. In the left menu, choose **Models > Create model**. Name: `OrderModel`. Content type: `application/json`. Model schema:

```json
{
  "$schema": "http://json-schema.org/draft-04/schema#",
  "title": "Order",
  "type": "object",
  "required": ["customerId", "total"],
  "properties": {
    "customerId": {"type": "string"},
    "total": {"type": "number"}
  }
}
```

2. Choose **Create**.
3. Go back to **Resources**, select **POST** under `/orders`, open the **Method request** tab and choose **Edit**.
4. Request validator: **Validate body**. Expand **Request body**, choose **Add model**. Content type: `application/json`. Model: `OrderModel`. Choose **Save**.

## 4. Deploy to dev and call it

1. Choose **Deploy API**. Stage: **New stage**. Stage name: `dev`. Choose **Deploy**.
2. In CloudShell, build the stage URL:

```bash
API_ID=$(aws apigateway get-rest-apis --query "items[?name=='dva-api'].id" --output text)
URL="https://${API_ID}.execute-api.us-east-1.amazonaws.com/dev"
echo $URL
```

3. Send a valid order, then one without `total`:

```bash
curl -s -w '\nHTTP %{http_code}\n' -X POST "$URL/orders" \
  -H 'Content-Type: application/json' -d '{"customerId": "c-1", "total": 25.5}'
curl -s -w '\nHTTP %{http_code}\n' -X POST "$URL/orders" \
  -H 'Content-Type: application/json' -d '{"customerId": "c-1"}'
```

Expected: the first returns your order inside `received` and `HTTP 200`. The second returns `{"message": "Invalid request body"}` and `HTTP 400`. Lambda never ran for the second call, so you pay nothing for it in Lambda.

## 5. Add a mock GET /health

1. Select `/` and choose **Create resource**. Resource name: `health`. Choose **Create resource**.
2. With `/health` selected, choose **Create method**. Method type: **GET**. Integration type: **Mock**. Choose **Create method**.
3. Open the **Integration request** tab. Under **Mapping templates** there should be `application/json` with the body `{"statusCode": 200}`. If it is missing, choose **Edit**, add it and save. This template tells the mock which status to return.
4. Open the **Integration response** tab and choose **Edit** on the default response. Under **Mapping templates**, add content type `application/json` with the template body `{"status": "ok"}`. Choose **Save**.
5. Choose **Deploy API**, stage `dev`, **Deploy**.
6. Call it:

```bash
curl -s -w '\nHTTP %{http_code}\n' "$URL/health"
```

Expected: `{"status": "ok"}` and `HTTP 200`, with no backend at all.

## 6. Require an API key under a usage plan

1. In the left menu, choose **API keys > Create API key**. Name: `dva-api-key`. API key: **Auto generate**. Choose **Save**.
2. Choose **Usage plans > Create usage plan**. Name: `dva-plan`. Leave **Throttling** on with a small rate, for example Rate `10` and Burst `5`. Turn on **Quota**: `100` requests per **Day**. Choose **Create usage plan**.
3. Open `dva-plan`. On the **Associated stages** tab, choose **Add API stage**: API `dva-api`, Stage `dev`. Choose **Add to usage plan**.
4. On the **Associated API keys** tab, choose **Add API key**, select `dva-api-key` and choose **Add API key**.
5. Go to **APIs > dva-api > Resources**, select **POST** under `/orders`, open **Method request > Edit**, turn on **API key required** and choose **Save**.
6. Choose **Deploy API** to stage `dev` again. Method settings only take effect after a deployment.
7. Get the key value and call with and without it (allow up to a minute for the change to reach the stage):

```bash
KEY=$(aws apigateway get-api-keys --name-query dva-api-key --include-values --query 'items[0].value' --output text)
curl -s -w '\nHTTP %{http_code}\n' -X POST "$URL/orders" \
  -H 'Content-Type: application/json' -d '{"customerId": "c-2", "total": 9}'
curl -s -w '\nHTTP %{http_code}\n' -X POST "$URL/orders" -H "x-api-key: $KEY" \
  -H 'Content-Type: application/json' -d '{"customerId": "c-2", "total": 9}'
```

Expected: `{"message":"Forbidden"}` with `HTTP 403`, then the echoed order with `HTTP 200`. API keys identify a client for usage plans; they are not a strong way to authenticate users.

## Check your work

- POST `/orders` returned 200 for a valid order and 400 for a body without `total`.
- GET `/health` returned 200 and `{"status": "ok"}` from the mock.
- POST `/orders` returned 403 without the `x-api-key` header and 200 with it.

## Clean up

Remove the stage from the plan before deleting the plan, then delete the key, the API, the function, its log group and the role:

```bash
PLAN_ID=$(aws apigateway get-usage-plans --query "items[?name=='dva-plan'].id" --output text)
KEY_ID=$(aws apigateway get-api-keys --name-query dva-api-key --query 'items[0].id' --output text)
aws apigateway update-usage-plan --usage-plan-id "$PLAN_ID" \
  --patch-operations op=remove,path=/apiStages,value="${API_ID}:dev"
aws apigateway delete-usage-plan --usage-plan-id "$PLAN_ID"
aws apigateway delete-api-key --api-key "$KEY_ID"
aws apigateway delete-rest-api --rest-api-id "$API_ID"
aws lambda delete-function --function-name dva-api-hello
aws logs delete-log-group --log-group-name /aws/lambda/dva-api-hello
aws iam detach-role-policy --role-name dva-api-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-api-role
rm -f lambda-trust.json
```

If `API_ID` is empty because CloudShell restarted, set it again with the command from step 4 before the clean-up. Check **API Gateway > APIs** no longer lists `dva-api`. The next lab doesn't need anything from this one.
