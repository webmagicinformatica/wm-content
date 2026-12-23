# Lab: Build, test and deploy a serverless app with AWS SAM

**Goal:** start from a SAM template, add a DynamoDB table with a least-privilege policy, unit-test the handler with a mock, deploy with `sam deploy --guided`, and invoke and read logs from the deployed function with the SAM CLI.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS console (us-east-1). About 35 minutes. The stack is a Lambda function, a REST API and an on-demand DynamoDB table used for a few requests, all within the free tiers. SAM also stores the code package in an S3 bucket it creates for you (a few kilobytes).

**Before you start:**

- Sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- `sam build` needs a local Python that matches the function's runtime. This lab uses `python3.12`. Install it (it lives outside your home directory, so run this again if CloudShell restarts):

```bash
sudo dnf install -y python3.12 python3.12-pip
python3.12 --version
```

Expected: `Python 3.12.x`. This lab doesn't use Docker, so it builds with a local Python instead of `sam build --use-container`.

## 1. Create the project with sam init

```bash
cd ~
sam init --name dva-sam-app --runtime python3.12 --app-template hello-world \
  --package-type Zip --dependency-manager pip --no-tracing --no-application-insights
cd dva-sam-app && ls -R | head -20
```

If `sam init` asks any further question, such as structured logging, answer `N`. You get `template.yaml`, a `hello_world/` folder with `app.py`, and a `tests/` folder.

## 2. Add the table, the policy and the handler

Replace the template:

```bash
cat > template.yaml <<'EOF'
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: dva-sam-app - REST API, Lambda function and DynamoDB table

Globals:
  Function:
    Timeout: 10
    Runtime: python3.12
    Architectures:
      - x86_64

Resources:
  OrdersTable:
    Type: AWS::Serverless::SimpleTable
    Properties:
      PrimaryKey:
        Name: id
        Type: String

  HelloWorldFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: hello_world/
      Handler: app.lambda_handler
      Environment:
        Variables:
          TABLE_NAME: !Ref OrdersTable
      Policies:
        - DynamoDBCrudPolicy:
            TableName: !Ref OrdersTable
      Events:
        CreateOrder:
          Type: Api
          Properties:
            Path: /orders
            Method: post

Outputs:
  OrdersApiUrl:
    Description: POST orders here
    Value: !Sub "https://${ServerlessRestApi}.execute-api.${AWS::Region}.amazonaws.com/Prod/orders"
  OrdersTableName:
    Value: !Ref OrdersTable
EOF
```

`SimpleTable` creates an on-demand table with one key. `DynamoDBCrudPolicy` is a SAM policy template: it expands into an IAM policy for read and write actions on that one table only. `!Ref OrdersTable` returns the generated table name, which reaches the code as `TABLE_NAME`.

Replace the handler and empty the dependency list (the code uses only boto3, which the Lambda runtime includes):

```bash
cat > hello_world/app.py <<'EOF'
import json
import os
import uuid
from decimal import Decimal

import boto3


def get_table():
    return boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def lambda_handler(event, context):
    body = json.loads(event.get("body") or "{}", parse_float=Decimal)
    item = {"id": body.get("id") or str(uuid.uuid4()), **{k: v for k, v in body.items() if k != "id"}}
    get_table().put_item(Item=item)
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"saved": item}, default=str),
    }
EOF
: > hello_world/requirements.txt
```

`parse_float=Decimal` matters: boto3's resource layer rejects Python `float` values.

## 3. Validate and build

```bash
sam validate --lint
sam build
```

Expected: `template.yaml is a valid SAM Template` and `Build Succeeded`. The build output goes to `.aws-sam/build`, and later commands use that copy.

## 4. Write and run a unit test

```bash
cat > tests/unit/test_handler.py <<'EOF'
import json
from unittest import mock

from hello_world import app


def test_handler_saves_order_and_returns_200():
    fake_table = mock.MagicMock()
    event = {"body": json.dumps({"id": "t-1", "customer": "c-1", "total": 9.5})}

    with mock.patch.object(app, "get_table", return_value=fake_table):
        response = app.lambda_handler(event, None)

    assert response["statusCode"] == 200
    fake_table.put_item.assert_called_once()
    assert fake_table.put_item.call_args.kwargs["Item"]["id"] == "t-1"
EOF
python3 -m pip install --user --quiet pytest
python3 -m pytest tests/unit -v
```

Expected: `test_handler_saves_order_and_returns_200 PASSED` and `1 passed`. The mock replaces the table, so the test needs no AWS credentials and touches no real data.

## 5. Deploy with sam deploy --guided

```bash
sam deploy --guided
```

Answer the prompts:

- Stack Name: `dva-sam-app`
- AWS Region: `us-east-1`
- Confirm changes before deploy: `N`
- Allow SAM CLI IAM role creation: `Y`
- Disable rollback: `N`
- HelloWorldFunction has no authentication. Is this okay?: `y`
- Save arguments to configuration file: `Y`, file `samconfig.toml`, environment `default`

SAM creates a managed S3 bucket (stack `aws-sam-cli-managed-default`) on first use, uploads the code, creates a change set and deploys it. After a few minutes you see `Successfully created/updated stack - dva-sam-app` and an **Outputs** table. Next time, plain `sam deploy` reads `samconfig.toml`.

Call the API:

```bash
URL=$(aws cloudformation describe-stacks --stack-name dva-sam-app \
  --query "Stacks[0].Outputs[?OutputKey=='OrdersApiUrl'].OutputValue" --output text)
TABLE=$(aws cloudformation describe-stacks --stack-name dva-sam-app \
  --query "Stacks[0].Outputs[?OutputKey=='OrdersTableName'].OutputValue" --output text)
curl -s -w '\nHTTP %{http_code}\n' -X POST "$URL" \
  -H 'Content-Type: application/json' -d '{"id": "order-1", "customer": "c-1", "total": 19.99}'
aws dynamodb get-item --table-name "$TABLE" --key '{"id": {"S": "order-1"}}'
```

Expected: `{"saved": {...}}` with `HTTP 200`, then the item from DynamoDB with `customer` and `total`. You can also see it in **DynamoDB > Tables > (your table) > Explore table items**.

## 6. Invoke remotely and read the logs

```bash
sam remote invoke HelloWorldFunction --stack-name dva-sam-app \
  --event '{"body": "{\"id\": \"order-2\", \"customer\": \"c-2\"}"}'
sam logs --stack-name dva-sam-app --name HelloWorldFunction --tail
```

`sam remote invoke` calls the deployed function directly, without API Gateway, and prints its response with `"statusCode": 200`. `sam logs --tail` streams the function's CloudWatch logs; you see the `START`, `END` and `REPORT` lines of your calls. Press **Ctrl+C** to stop.

## Check your work

- `sam validate --lint` passed and `sam build` succeeded.
- `python3 -m pytest tests/unit` showed `1 passed`.
- `curl` to the API returned 200 and `order-1` is in the table.

## Clean up

```bash
cd ~/dva-sam-app
FN=$(aws cloudformation describe-stack-resource --stack-name dva-sam-app \
  --logical-resource-id HelloWorldFunction --query StackResourceDetail.PhysicalResourceId --output text)
sam delete --stack-name dva-sam-app --no-prompts
aws logs delete-log-group --log-group-name "/aws/lambda/$FN"
```

`sam delete` removes the stack (function, API, table and role) and the artifacts it uploaded for this stack. Lambda creates the log group outside the stack, so you delete it yourself.

Keep the `~/dva-sam-app` folder and the `aws-sam-cli-managed-default` stack if you go straight on to canary deployments with SAM, which reuses them. Otherwise remove the managed stack too. Its bucket has versioning turned on, so delete every object version first:

```bash
SAM_BUCKET=$(aws cloudformation describe-stack-resource --stack-name aws-sam-cli-managed-default \
  --logical-resource-id SamCliSourceBucket --query StackResourceDetail.PhysicalResourceId --output text)
python3 -c "import boto3,sys; boto3.resource('s3').Bucket(sys.argv[1]).object_versions.delete()" "$SAM_BUCKET"
aws cloudformation delete-stack --stack-name aws-sam-cli-managed-default
aws cloudformation wait stack-delete-complete --stack-name aws-sam-cli-managed-default
cd ~ && rm -rf ~/dva-sam-app
```
