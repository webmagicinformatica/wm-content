# Lab: Shift Lambda traffic safely with SAM, CodeDeploy and an alarm rollback

**Goal:** deploy a Lambda function through an alias with a canary deployment, ship a broken version, and watch a CloudWatch alarm make AWS CodeDeploy stop the deployment and move all traffic back to the working version.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS console (us-east-1). About 35 minutes. Lambda, API Gateway and CodeDeploy for Lambda stay within the free tiers for a few hundred calls; one CloudWatch alarm is billed pro rata, cents for the hour. SAM's managed S3 bucket holds a few kilobytes.

**Before you start:**

- Sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- You don't need `sam build` here: the function has no dependencies, so `sam deploy` can package the source folder directly. If you still have `~/dva-sam-app` from an earlier SAM lab you can leave it; this lab uses a fresh folder.

## 1. Write the app with an alias and a canary preference

```bash
mkdir -p ~/dva-canary-app/src && cd ~/dva-canary-app
cat > src/app.py <<'EOF'
import json


def lambda_handler(event, context):
    return {"statusCode": 200, "body": json.dumps({"message": "hello", "build": "v1"})}
EOF
```

Now the template. `AutoPublishAlias: live` makes SAM publish a new version whenever the code changes and point the alias `live` at it. `DeploymentPreference` hands that alias move to CodeDeploy instead of doing it at once:

```bash
cat > template.yaml <<'EOF'
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: dva-canary-app - canary deployment with an alarm rollback

Resources:
  HelloFunction:
    Type: AWS::Serverless::Function
    Properties:
      FunctionName: dva-canary-hello
      CodeUri: src/
      Handler: app.lambda_handler
      Runtime: python3.12
      Timeout: 5
      AutoPublishAlias: live
      DeploymentPreference:
        Type: Canary10Percent5Minutes
        Alarms:
          - !Ref ErrorsAlarm
      Events:
        Hello:
          Type: Api
          Properties:
            Path: /hello
            Method: get

  ErrorsAlarm:
    Type: AWS::CloudWatch::Alarm
    Properties:
      AlarmName: dva-canary-errors
      AlarmDescription: Any Lambda error during a deployment
      Namespace: AWS/Lambda
      MetricName: Errors
      Dimensions:
        - Name: FunctionName
          Value: !Ref HelloFunction
      Statistic: Sum
      Period: 60
      EvaluationPeriods: 1
      Threshold: 1
      ComparisonOperator: GreaterThanOrEqualToThreshold
      TreatMissingData: notBreaching

Outputs:
  HelloUrl:
    Value: !Sub "https://${ServerlessRestApi}.execute-api.${AWS::Region}.amazonaws.com/Prod/hello"
EOF
```

The alarm fires when the function reports one or more errors in a one-minute period. `TreatMissingData: notBreaching` keeps it out of ALARM when there is no traffic.

## 2. Validate and deploy the first version

```bash
sam validate --lint
sam deploy --stack-name dva-canary-app --resolve-s3 \
  --capabilities CAPABILITY_IAM --no-confirm-changeset
```

`--resolve-s3` uses (or creates) SAM's managed bucket. `CAPABILITY_IAM` is needed because SAM creates the function role and a CodeDeploy service role. After a few minutes you see `Successfully created/updated stack - dva-canary-app`.

```bash
URL=$(aws cloudformation describe-stacks --stack-name dva-canary-app \
  --query "Stacks[0].Outputs[?OutputKey=='HelloUrl'].OutputValue" --output text)
curl -s "$URL"; echo
aws lambda get-alias --function-name dva-canary-hello --name live --query FunctionVersion --output text
```

Expected: `{"message": "hello", "build": "v1"}` and version `1`.

## 3. Look at CodeDeploy

1. Open **CodeDeploy > Applications**. SAM created an application whose name starts with `dva-canary-app-ServerlessDeploymentApplication`.
2. Open it. Under **Deployment groups** there is one group for `HelloFunction`. Open it: the deployment configuration is `CodeDeployDefault.LambdaCanary10Percent5Minutes`, and under **Alarms** you see `dva-canary-errors`.
3. Open **CodeDeploy > Deployments**. It is empty for now: the first version went live directly. CodeDeploy only shifts traffic when the alias moves from one version to another.

## 4. Ship a broken version and send traffic

1. Break the handler:

```bash
cat > src/app.py <<'EOF'
def lambda_handler(event, context):
    raise RuntimeError("broken build v2")
EOF
```

2. Deploy it. This command keeps running while CodeDeploy works, because CloudFormation waits for the traffic shift:

```bash
sam deploy --stack-name dva-canary-app --resolve-s3 \
  --capabilities CAPABILITY_IAM --no-confirm-changeset
```

3. When the output shows the `live` alias being updated, open a second CloudShell tab (**Actions > New tab**, or the **+** next to the tab name) and call the API for about three minutes:

```bash
URL=$(aws cloudformation describe-stacks --stack-name dva-canary-app \
  --query "Stacks[0].Outputs[?OutputKey=='HelloUrl'].OutputValue" --output text)
for i in $(seq 1 360); do
  printf '%s ' "$(curl -s -o /dev/null -w '%{http_code}' "$URL")"
  sleep 0.5
done; echo
```

You see mostly `200` and roughly one call in ten returning `502`. During the canary, the alias still points to version 1 but sends 10% of calls to version 2 through a weighted routing configuration.

## 5. Watch the alarm and the rollback

1. Open **CloudWatch > Alarms > All alarms**. Within a few minutes `dva-canary-errors` changes to **In alarm**.
2. Open **CodeDeploy > Deployments** and select the deployment. Its status becomes **Stopped** (or **Failed**). The deployment details say it was stopped because the alarm `dva-canary-errors` was in the ALARM state, and that it rolled back.
3. Back in the first tab, `sam deploy` ends with an error saying the stack update failed, and CloudFormation rolls the stack back.
4. Check the alias:

```bash
aws lambda get-alias --function-name dva-canary-hello --name live \
  --query '{version: FunctionVersion, routing: RoutingConfig}'
```

Expected: `"version": "1"` and `"routing": null`. All traffic is back on version 1, and the curl loop in the second tab shows only `200` again.

## 6. Read the events

1. In **CodeDeploy > Deployments > (the deployment)**, read the **Deployment lifecycle events** and the error message.
2. Open **CloudFormation > Stacks > dva-canary-app > Events**. Read upwards: the alias update `UPDATE_IN_PROGRESS`, then `UPDATE_FAILED` with a reason that names the CodeDeploy deployment, then `UPDATE_ROLLBACK_IN_PROGRESS` and finally `UPDATE_ROLLBACK_COMPLETE`.

Your code and template still contain the broken version, so a real team would fix the code and deploy again. The stack itself is back to the last good state.

## Check your work

- The second deployment stopped with `dva-canary-errors` as the reason.
- CodeDeploy reported a rollback and the stack is in `UPDATE_ROLLBACK_COMPLETE`.
- The `live` alias points to version 1 with no routing configuration.

## Clean up

Stop the loop in the second tab with **Ctrl+C** if it is still running, then in either tab:

```bash
cd ~/dva-canary-app
sam delete --stack-name dva-canary-app --no-prompts
aws logs delete-log-group --log-group-name /aws/lambda/dva-canary-hello
```

`sam delete` removes the function, its versions and alias, the API, the alarm, the CodeDeploy application and the roles. Now remove SAM's managed stack. Its bucket has versioning turned on, so delete every object version first:

```bash
SAM_BUCKET=$(aws cloudformation describe-stack-resource --stack-name aws-sam-cli-managed-default \
  --logical-resource-id SamCliSourceBucket --query StackResourceDetail.PhysicalResourceId --output text)
python3 -c "import boto3,sys; boto3.resource('s3').Bucket(sys.argv[1]).object_versions.delete()" "$SAM_BUCKET"
aws cloudformation delete-stack --stack-name aws-sam-cli-managed-default
aws cloudformation wait stack-delete-complete --stack-name aws-sam-cli-managed-default
cd ~ && rm -rf ~/dva-canary-app ~/dva-sam-app
```

The wait command returns when the stack is gone. **CloudFormation > Stacks** should no longer list `dva-canary-app` or `aws-sam-cli-managed-default`. The next lab doesn't need anything from this one.
