# Lab: Troubleshoot a broken serverless API, one symptom at a time

**Goal:** deploy a small ticket API (API Gateway HTTP API, Lambda and DynamoDB) that has **four planted faults**, and fix them one by one the way you would in real life: read the symptom, find the evidence in logs and configuration, fix the cause, try again. Then see how your quick fixes made the stack **drift** from its template.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS console (us-east-1). About 30 minutes. A few dozen API requests, Lambda invocations and DynamoDB writes cost a fraction of a cent on your credits.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab. Don't read the template for the faults first: the point is to find them from the symptoms.

## 1. Deploy the broken stack

```bash
cat > tickets.yaml <<'EOF'
AWSTemplateFormatVersion: "2010-09-09"
Description: DVA troubleshooting lab - a ticket API with planted faults
Resources:
  Table:
    Type: AWS::DynamoDB::Table
    Properties:
      TableName: dva-tickets
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions: [{AttributeName: id, AttributeType: S}]
      KeySchema: [{AttributeName: id, KeyType: HASH}]
  Role:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement: [{Effect: Allow, Principal: {Service: lambda.amazonaws.com}, Action: sts:AssumeRole}]
      ManagedPolicyArns: [arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole]
      Policies:
        - PolicyName: table-access
          PolicyDocument:
            Version: "2012-10-17"
            Statement: [{Effect: Allow, Action: dynamodb:PutItem, Resource: !Sub "arn:${AWS::Partition}:dynamodb:${AWS::Region}:${AWS::AccountId}:table/dva-*"}]
  Function:
    Type: AWS::Lambda::Function
    Properties:
      FunctionName: dva-tickets-api
      Runtime: python3.13
      Handler: index.handler
      Role: !GetAtt Role.Arn
      Timeout: 3
      Environment:
        Variables: {TABLE_NAME: dva-ticket}
      Code:
        ZipFile: |
          import json, os, time, uuid
          import boto3
          table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
          def handler(event, context):
              if event["routeKey"] == "POST /tickets":
                  time.sleep(4)  # stands in for a slow call to an external spam checker
                  item = {"id": uuid.uuid4().hex[:8], "subject": json.loads(event["body"])["subject"]}
                  table.put_item(Item=item)
                  return {"statusCode": 201, "body": json.dumps(item)}
              item = table.get_item(Key={"id": event["pathParameters"]["id"]}).get("Item")
              return {"statusCode": 200 if item else 404, "body": json.dumps(item or {"error": "not found"})}
  Api:
    Type: AWS::ApiGatewayV2::Api
    Properties:
      Name: dva-tickets
      ProtocolType: HTTP
  Integration:
    Type: AWS::ApiGatewayV2::Integration
    Properties:
      ApiId: !Ref Api
      IntegrationType: AWS_PROXY
      IntegrationUri: !GetAtt Function.Arn
      PayloadFormatVersion: "2.0"
  CreateRoute:
    Type: AWS::ApiGatewayV2::Route
    Properties: {ApiId: !Ref Api, RouteKey: POST /tickets, Target: !Sub "integrations/${Integration}"}
  GetRoute:
    Type: AWS::ApiGatewayV2::Route
    Properties: {ApiId: !Ref Api, RouteKey: "GET /tickets/{id}", Target: !Sub "integrations/${Integration}"}
  Stage:
    Type: AWS::ApiGatewayV2::Stage
    Properties: {ApiId: !Ref Api, StageName: $default, AutoDeploy: true}
Outputs:
  Url:
    Value: !Sub "https://${Api}.execute-api.${AWS::Region}.amazonaws.com"
EOF
aws cloudformation deploy --stack-name dva-tickets --template-file tickets.yaml --capabilities CAPABILITY_IAM
URL=$(aws cloudformation describe-stacks --stack-name dva-tickets --query 'Stacks[0].Outputs[0].OutputValue' --output text)
echo $URL
```

The stack deploys without errors: none of the faults stops CloudFormation. That's typical, since most bugs only show up when the code runs.

A helper to call the API and show the status code:

```bash
create() { curl -s -w "  [HTTP %{http_code}]\n" -X POST -H "content-type: application/json" -d '{"subject":"printer on fire"}' $URL/tickets; }
create
```

## 2. Symptom 1: `Internal Server Error`, and no function logs

The response is `{"message":"Internal Server Error"}  [HTTP 500]`. Look for the function's logs:

```bash
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/dva-tickets-api --query 'logGroups[].logGroupName'
```

Output: `[]`. The function has **never run**, so the problem sits between API Gateway and Lambda. Check who may invoke the function:

```bash
aws lambda get-policy --function-name dva-tickets-api 2>&1 | tail -1
```

`ResourceNotFoundException: The resource you requested does not exist`: the function has **no resource-based policy**, so API Gateway isn't allowed to invoke it. The template forgot an `AWS::Lambda::Permission`. Fix:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
API_ID=$(echo $URL | cut -d/ -f3 | cut -d. -f1)
aws lambda add-permission --function-name dva-tickets-api --statement-id apigw --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com --source-arn "arn:aws:execute-api:us-east-1:$ACCOUNT:$API_ID/*" \
  --query Statement --output text > /dev/null
create
```

## 3. Symptom 2: still a 500, after about 3 seconds

Now the request takes a few seconds and still returns a 500 error (often `Service Unavailable` or `Internal Server Error`). The function ran this time, so read its logs:

```bash
sleep 10
aws logs filter-log-events --log-group-name /aws/lambda/dva-tickets-api --filter-pattern '?ERROR ?Task ?Exception' \
  --query 'events[].message' --output text | tail -5
```

You see `Task timed out after 3.00 seconds`. The function's timeout (3 s) is shorter than the slow external call (4 s). Raise the timeout. In real code you'd also set a timeout on the external call itself, so that one slow service can't use up the function's whole time:

```bash
aws lambda update-function-configuration --function-name dva-tickets-api --timeout 10 --query Timeout --output text
aws lambda wait function-updated-v2 --function-name dva-tickets-api
create
```

## 4. Symptom 3: a 500 after 4 seconds, with an exception

```bash
sleep 10
aws logs filter-log-events --log-group-name /aws/lambda/dva-tickets-api --filter-pattern '?ERROR ?Exception' \
  --query 'events[-3:].message' --output text
```

The newest error ends with `ResourceNotFoundException ... Requested resource not found`. DynamoDB can't find the table. Compare the name the function uses with the real one:

```bash
aws lambda get-function-configuration --function-name dva-tickets-api --query Environment.Variables.TABLE_NAME --output text
aws dynamodb list-tables --query 'TableNames[?starts_with(@, `dva-`)]' --output text
```

`dva-ticket` against `dva-tickets`: a typo in an environment variable. Fix it. `--environment` **replaces all** the variables, so in a real function you'd include the others too:

```bash
aws lambda update-function-configuration --function-name dva-tickets-api \
  --environment 'Variables={TABLE_NAME=dva-tickets}' --query Environment.Variables --output text
aws lambda wait function-updated-v2 --function-name dva-tickets-api
ID=$(curl -s -X POST -H "content-type: application/json" -d '{"subject":"printer on fire"}' $URL/tickets \
  | python3 -c 'import sys, json; print(json.load(sys.stdin)["id"])')
echo $ID
```

The POST works now (HTTP 201), and `echo` prints the new ticket's ID, for example `3f9a1c2e`.

## 5. Symptom 4: reading the ticket back fails

```bash
curl -s -w "  [HTTP %{http_code}]\n" $URL/tickets/$ID
sleep 10
aws logs filter-log-events --log-group-name /aws/lambda/dva-tickets-api --filter-pattern 'AccessDeniedException' \
  --query 'events[-1:].message' --output text
```

`Internal Server Error [HTTP 500]`, and the log says `AccessDeniedException ... is not authorized to perform: dynamodb:GetItem on resource: ...table/dva-tickets because no identity-based policy allows the dynamodb:GetItem action`. The message names the role, the action and the resource. The role allows only `PutItem`, and on every table whose name starts with `dva-`, which is too broad. Replace the policy with both actions on this one table:

```bash
ROLE=$(aws lambda get-function-configuration --function-name dva-tickets-api --query Role --output text | cut -d/ -f2)
aws iam put-role-policy --role-name $ROLE --policy-name table-access --policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"dynamodb:GetItem\",\"dynamodb:PutItem\"],\"Resource\":\"arn:aws:dynamodb:us-east-1:$ACCOUNT:table/dva-tickets\"}]}"
sleep 10
curl -s -w "  [HTTP %{http_code}]\n" $URL/tickets/$ID
curl -s -w "  [HTTP %{http_code}]\n" $URL/tickets/nope
```

`200` with the ticket, then `404` for an unknown ID.

| Symptom | Where the evidence was | Cause |
|---|---|---|
| 500, no log group | `get-policy`: no resource policy | API Gateway not allowed to invoke Lambda |
| 500 after 3 s | `Task timed out` in the logs | function timeout shorter than a slow call |
| 500, `ResourceNotFoundException` | environment variable against `list-tables` | wrong table name |
| GET returns 500, `AccessDeniedException` | the error names role, action and resource | execution role missing `GetItem` |

## 6. Your fixes caused drift

You fixed everything by hand, but the template still has all four faults. The next `deploy` would put them back. Ask CloudFormation:

```bash
DRIFT=$(aws cloudformation detect-stack-drift --stack-name dva-tickets --query StackDriftDetectionId --output text)
sleep 20
aws cloudformation describe-stack-drift-detection-status --stack-drift-detection-id $DRIFT --query StackDriftStatus --output text
aws cloudformation describe-stack-resource-drifts --stack-name dva-tickets \
  --stack-resource-drift-status-filters MODIFIED --query 'StackResourceDrifts[].LogicalResourceId' --output text
```

Output: `DRIFTED`, and the modified resources `Function` and `Role`. The Lambda permission isn't listed: it isn't in the template at all, and drift detection only checks resources the stack manages. The real fix is to put all four changes in the template (an `AWS::Lambda::Permission`, the timeout, the table name taken from the table resource itself with `Ref`, and both DynamoDB actions on that one table) and deploy it again. Try it now if you like.

## Check your work

- `POST /tickets` returns 201 and `GET /tickets/$ID` returns 200.
- You can name the evidence for each of the four faults.
- Drift detection shows `Function` and `Role` as `MODIFIED`.

## Clean up

```bash
aws cloudformation delete-stack --stack-name dva-tickets
aws cloudformation wait stack-delete-complete --stack-name dva-tickets
aws logs delete-log-group --log-group-name /aws/lambda/dva-tickets-api
rm -f tickets.yaml
```

Deleting the stack removes the table, role, function (with the permission you added), and API.

## Troubleshooting

- **`deploy` fails with `Requires capabilities : [CAPABILITY_IAM]`**: include `--capabilities CAPABILITY_IAM`.
- **`filter-log-events` shows nothing new**: logs take a few seconds to arrive; wait and run it again. Each `create` call adds new lines.
- **Still `AccessDeniedException` right after the policy change**: IAM changes take a few seconds to apply; wait 10 seconds and call again.
- **The drift status is `DETECTION_IN_PROGRESS`**: wait 10 seconds and check the status again.
- **`curl` shows `[HTTP 000]`**: `URL` is empty; set it again with the `describe-stacks` command from step 1.
