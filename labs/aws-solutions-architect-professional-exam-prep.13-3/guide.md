# Lab: Safe Lambda releases: a pre-traffic test hook, linear traffic shifting and an alarm rollback

## Goal

Release a Lambda function the way a professional pipeline does: CodeDeploy first runs a **pre-traffic hook** that tests the new version before any user reaches it, then shifts traffic **linearly** while a CloudWatch alarm watches, and rolls back automatically on either failure. You ship a good version and a broken one and see the broken one stopped before it takes any traffic.

## Where and cost

- Your own AWS account: AWS CloudShell (which includes the AWS SAM CLI) and the CodeDeploy console in us-east-1.
- About 40 minutes.
- Cost: nothing in practice. A few hundred Lambda and API Gateway requests, inside the free allowances; CodeDeploy has no charge for Lambda deployments. SAM's artifact bucket holds a few KB.

## Before you start

- Watch the lessons "AWS CodeDeploy: AppSpec, lifecycle hooks, deployment configurations and rollback" and "Deploying containers safely: Amazon ECS rolling, blue/green, linear and canary deployments, and Amazon EKS".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Check `sam --version` prints a version.

## Step 1: The function, the hook and the template

```bash
mkdir -p ~/sap-release/src ~/sap-release/hook && cd ~/sap-release
cat > src/app.py <<'PY'
import json
def handler(event, context):
    return {"statusCode": 200, "body": json.dumps({"service": "quotes", "build": "v1"})}
PY
cat > hook/hook.py <<'PY'
import json, os, boto3
codedeploy = boto3.client("codedeploy")
lam = boto3.client("lambda")

def handler(event, context):
    status = "Succeeded"
    try:
        r = lam.invoke(FunctionName=os.environ["NEW_VERSION"], Payload=b"{}")
        payload = json.loads(r["Payload"].read())
        if "FunctionError" in r or json.loads(payload["body"]).get("service") != "quotes":
            status = "Failed"
        print("smoke test result:", status, payload)
    except Exception as e:
        print("smoke test error:", e)
        status = "Failed"
    codedeploy.put_lifecycle_event_hook_execution_status(
        deploymentId=event["DeploymentId"],
        lifecycleEventHookExecutionId=event["LifecycleEventHookExecutionId"],
        status=status)
PY
```

The hook calls the **new version** directly (not the alias users call), checks the answer, and reports `Succeeded` or `Failed` back to CodeDeploy.

```bash
cat > template.yaml <<'YAML'
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: sap-release - pre-traffic hook, linear shift and alarm rollback
Resources:
  QuotesFunction:
    Type: AWS::Serverless::Function
    Properties:
      FunctionName: sap-quotes
      CodeUri: src/
      Handler: app.handler
      Runtime: python3.13
      AutoPublishAlias: live
      DeploymentPreference:
        Type: Linear10PercentEvery1Minute
        Alarms:
          - !Ref ErrorsAlarm
        Hooks:
          PreTraffic: !Ref PreTrafficHook
      Events:
        Api:
          Type: HttpApi
          Properties:
            Path: /quote
            Method: get
  PreTrafficHook:
    Type: AWS::Serverless::Function
    Properties:
      FunctionName: CodeDeployHook_sapQuotesPreTraffic
      CodeUri: hook/
      Handler: hook.handler
      Runtime: python3.13
      Timeout: 30
      DeploymentPreference:
        Enabled: false
      Environment:
        Variables:
          NEW_VERSION: !Ref QuotesFunction.Version
      Policies:
        - Version: '2012-10-17'
          Statement:
            - Effect: Allow
              Action: codedeploy:PutLifecycleEventHookExecutionStatus
              Resource: !Sub 'arn:${AWS::Partition}:codedeploy:${AWS::Region}:${AWS::AccountId}:deploymentgroup:${ServerlessDeploymentApplication}/*'
            - Effect: Allow
              Action: lambda:InvokeFunction
              Resource: !Ref QuotesFunction.Version
  ErrorsAlarm:
    Type: AWS::CloudWatch::Alarm
    Properties:
      AlarmName: sap-quotes-errors
      Namespace: AWS/Lambda
      MetricName: Errors
      Dimensions:
        - Name: FunctionName
          Value: !Ref QuotesFunction
      Statistic: Sum
      Period: 60
      EvaluationPeriods: 1
      Threshold: 1
      ComparisonOperator: GreaterThanOrEqualToThreshold
      TreatMissingData: notBreaching
Outputs:
  QuoteUrl:
    Value: !Sub 'https://${ServerlessHttpApi}.execute-api.${AWS::Region}.amazonaws.com/quote'
YAML
```

The hook function's name starts with `CodeDeployHook_` because the CodeDeploy role that SAM creates may only invoke functions with that prefix.

## Step 2: Deploy version 1

```bash
sam validate --lint
sam deploy --stack-name sap-release --resolve-s3 --capabilities CAPABILITY_IAM --no-confirm-changeset
URL=$(aws cloudformation describe-stacks --stack-name sap-release \
  --query "Stacks[0].Outputs[?OutputKey=='QuoteUrl'].OutputValue" --output text)
curl -s $URL; echo
```

After a few minutes the stack is created and `curl` prints `{"service": "quotes", "build": "v1"}`. The first version goes live directly; CodeDeploy only runs when the alias moves from one version to another.

## Step 3: Ship a good version 2 and watch the shift

```bash
sed -i 's/"v1"/"v2"/' src/app.py
sam deploy --stack-name sap-release --resolve-s3 --capabilities CAPABILITY_IAM --no-confirm-changeset
```

While it runs (about ten minutes), open **CodeDeploy > Deployments** and the running deployment. You see the **BeforeAllowTraffic** hook succeed first, then the traffic shift in 10% steps every minute. In a second CloudShell tab (**Actions > New tab**), you can watch the mix: `for i in $(seq 1 20); do curl -s $URL; echo; sleep 3; done` shows `v1` and more and more `v2`. When `sam deploy` finishes, every call returns `v2`.

## Step 4: Ship a broken version 3

```bash
cat > src/app.py <<'PY'
def handler(event, context):
    raise RuntimeError("broken build v3")
PY
sam deploy --stack-name sap-release --resolve-s3 --capabilities CAPABILITY_IAM --no-confirm-changeset
```

This time the deployment fails within a minute or two, and `sam deploy` ends with an error while CloudFormation rolls the stack back. In **CodeDeploy > Deployments**, the deployment is **Failed** at **BeforeAllowTraffic**. In **CloudWatch > Log groups > /aws/lambda/CodeDeployHook_sapQuotesPreTraffic**, the latest stream shows `smoke test result: Failed` with the error.

Check that users never saw version 3:

```bash
aws lambda get-alias --function-name sap-quotes --name live --query '{version: FunctionVersion, routing: RoutingConfig}'
curl -s $URL; echo
```

The alias still points to the version 2 number with `routing: null`, and `curl` returns `v2`. The broken build never received a single user request. The alarm is the second line of defence: it catches errors that only show under real traffic during the linear shift.

## Check your work

- Version 2 passed the hook and shifted linearly to 100%.
- Version 3 failed the pre-traffic hook, the deployment stopped, and the stack rolled back.
- The `live` alias stayed on version 2 with no weighted routing.

## Clean up

```bash
cd ~/sap-release
sam delete --stack-name sap-release --no-prompts
for F in sap-quotes CodeDeployHook_sapQuotesPreTraffic; do aws logs delete-log-group --log-group-name /aws/lambda/$F 2>/dev/null; done
cd ~ && rm -rf ~/sap-release
```

If no other SAM project in this Region uses it, also delete SAM's managed stack `aws-sam-cli-managed-default`: empty its bucket (including object versions) in the S3 console, then delete the stack in CloudFormation.

## Troubleshooting

- **The good version fails at BeforeAllowTraffic:** read the hook's log. `AccessDenied` on `PutLifecycleEventHookExecutionStatus` means the policy's deployment group ARN does not match; check the template text. A timeout means the hook never reported a status.
- **CodeDeploy says it cannot invoke the hook:** the hook function name must start with `CodeDeployHook_`.
- **`sam deploy` waits a long time:** that is the linear shift (ten steps of one minute); it is expected.
