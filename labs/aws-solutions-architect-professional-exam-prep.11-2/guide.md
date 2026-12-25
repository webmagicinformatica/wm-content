# Lab: A strangler fig façade with an API Gateway HTTP API

## Goal

Put an **API façade** in front of a "legacy" application, then move one capability to a new service by adding a more specific route, without the callers changing anything. This is the **strangler fig** pattern: the new system grows route by route around the old one until the old one can be switched off.

## Where and cost

- Your own AWS account: AWS CloudShell and the API Gateway console in us-east-1.
- About 30 minutes.
- Cost: nothing in practice. Two Lambda functions and an HTTP API called a few dozen times, inside the monthly free allowances.

## Before you start

- Watch the lesson "Modernizing legacy integration: Amazon MQ, API façades and the strangler fig pattern".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Two functions: the monolith and the new orders service

In real life the monolith would be an application on EC2 or on premises behind an HTTP integration or a VPC link; a Lambda function stands in for it here.

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
mkdir -p fig && cd fig
cat > monolith.py <<'PY'
import json
def handler(event, context):
    return {"statusCode": 200, "body": json.dumps({"served_by": "monolith", "path": event["rawPath"]})}
PY
cat > orders.py <<'PY'
import json
def handler(event, context):
    oid = event["pathParameters"]["id"]
    return {"statusCode": 200, "body": json.dumps({"served_by": "orders-service", "order": oid, "status": "shipped"})}
PY
zip -q monolith.zip monolith.py; zip -q orders.zip orders.py
aws iam create-role --role-name sap-fig-lambda --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name sap-fig-lambda --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
sleep 10
for F in monolith orders; do
  aws lambda create-function --function-name sap-fig-$F --runtime python3.13 --handler $F.handler \
    --zip-file fileb://$F.zip --role arn:aws:iam::$ACCOUNT:role/sap-fig-lambda --query FunctionArn --output text
done
```

Two function ARNs print. If one says the role cannot be assumed, wait 10 seconds and run the loop again.

## Step 2: A façade that sends everything to the monolith

```bash
MONO=arn:aws:lambda:us-east-1:$ACCOUNT:function:sap-fig-monolith
API=$(aws apigatewayv2 create-api --name sap-facade --protocol-type HTTP --target $MONO --query ApiId --output text)
aws lambda add-permission --function-name sap-fig-monolith --statement-id apigw --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com --source-arn "arn:aws:execute-api:us-east-1:$ACCOUNT:$API/*" >/dev/null
URL=https://$API.execute-api.us-east-1.amazonaws.com
sleep 5
curl -s $URL/orders/1001; echo
curl -s $URL/customers/7; echo
```

Both calls answer `"served_by": "monolith"`. `create-api` with `--target` is the quick-create form: it makes a `$default` route (a catch-all) and a `$default` stage with automatic deployment.

## Step 3: Strangle one route

Add a route for `GET /orders/{id}` that points to the new service:

```bash
ORD=arn:aws:lambda:us-east-1:$ACCOUNT:function:sap-fig-orders
INT=$(aws apigatewayv2 create-integration --api-id $API --integration-type AWS_PROXY \
  --integration-uri $ORD --payload-format-version 2.0 --query IntegrationId --output text)
aws apigatewayv2 create-route --api-id $API --route-key 'GET /orders/{id}' --target integrations/$INT --query RouteKey --output text
aws lambda add-permission --function-name sap-fig-orders --statement-id apigw --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com --source-arn "arn:aws:execute-api:us-east-1:$ACCOUNT:$API/*" >/dev/null
sleep 5
curl -s $URL/orders/1001; echo
curl -s -X POST $URL/orders/1001; echo
curl -s $URL/customers/7; echo
```

- `GET /orders/1001` now answers `"served_by": "orders-service"`: the most specific matching route wins over `$default`.
- `POST /orders/1001` still goes to the monolith: only `GET` moved.
- `/customers/7` is unchanged.

The callers kept the same URL throughout. Each new route is a small, reversible cut-over.

## Step 4: Roll back one route

If the new service misbehaves, rolling back is deleting its route:

```bash
ROUTE=$(aws apigatewayv2 get-routes --api-id $API --query "Items[?RouteKey=='GET /orders/{id}'].RouteId" --output text)
aws apigatewayv2 delete-route --api-id $API --route-id $ROUTE
sleep 5; curl -s $URL/orders/1001; echo
```

The answer is from the monolith again. Recreate the route with the `create-route` command from Step 3 to move forward again.

## Step 5: Look at it in the console

Open **API Gateway > APIs > sap-facade > Routes**. You see `$default` and, if you recreated it, `GET /orders/{id}` with its own integration. Think through what else a façade layer gives you during a migration: one place for authorization, throttling and access logs, while the backends behind it change.

## Check your work

- Before the new route, all paths went to the monolith.
- After it, only `GET /orders/{id}` went to the orders service.
- Deleting the route sent traffic back to the monolith with no change for callers.

## Clean up

```bash
aws apigatewayv2 delete-api --api-id $API
for F in monolith orders; do
  aws lambda delete-function --function-name sap-fig-$F
  aws logs delete-log-group --log-group-name /aws/lambda/sap-fig-$F 2>/dev/null
done
aws iam detach-role-policy --role-name sap-fig-lambda --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name sap-fig-lambda
cd .. && rm -rf fig
```

## Troubleshooting

- **`{"message":"Internal Server Error"}`:** the function has no permission for API Gateway to invoke it; run the matching `add-permission` command.
- **`{"message":"Not Found"}`:** check the URL has no stage name; the `$default` stage is served at the root.
- **The new route is ignored:** wait a few seconds for automatic deployment, and check the route key is exactly `GET /orders/{id}`.
