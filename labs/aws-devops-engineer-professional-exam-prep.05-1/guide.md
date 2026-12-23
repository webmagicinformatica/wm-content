# Lab: Shift Lambda traffic gradually with AWS SAM and CodeDeploy, and roll back on an alarm

**Goal:** Deploy a Lambda function with AWS SAM so that every new version goes out as a canary through AWS CodeDeploy, watch a bad version roll back automatically when a CloudWatch alarm fires, then ship a good version to 100%.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Lambda and CodeDeploy for Lambda stay inside the free tier for this lab; one CloudWatch alarm costs a few cents a month if you forget to delete it.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Open **CloudShell**. It has the SAM CLI installed (`sam --version`).

## Step 1: Create the project

```bash
sam init --name dop-canary --runtime python3.12 --app-template hello-world \
  --package-type Zip --dependency-manager pip --no-tracing --no-application-insights --no-structured-logging
cd dop-canary
```

`sam build` needs a local Python that matches the function runtime. Check with `python3.12 --version`. If it is missing, run `sudo dnf install -y python3.12`. If that package is not available, skip `sam build` below: this function has no dependencies, so `sam deploy` can package the folder directly.

## Step 2: Add the alias, the canary and the alarm

Open `template.yaml` (`nano template.yaml` or **Actions > Open file**). Under `HelloWorldFunction` > `Properties`, add these lines, indented like `Runtime`:

```yaml
      AutoPublishAlias: live
      DeploymentPreference:
        Type: Canary10Percent5Minutes
        Alarms:
          - !Ref ErrorsAlarm
```

Then add this resource under `Resources`, at the same indentation as `HelloWorldFunction`:

```yaml
  ErrorsAlarm:
    Type: AWS::CloudWatch::Alarm
    Properties:
      AlarmName: dop-canary-errors
      Namespace: AWS/Lambda
      MetricName: Errors
      Dimensions:
        - Name: FunctionName
          Value: !Ref HelloWorldFunction
      Statistic: Sum
      Period: 60
      EvaluationPeriods: 1
      Threshold: 1
      ComparisonOperator: GreaterThanOrEqualToThreshold
      TreatMissingData: notBreaching
```

`AutoPublishAlias` publishes a new version on every code change and points the `live` alias at it. `DeploymentPreference` makes SAM create a CodeDeploy application, a deployment group and a service role, so that alias updates go through CodeDeploy: 10% of traffic for 5 minutes, then the rest.

## Step 3: First deployment

```bash
sam build
sam deploy --guided
```

Answers: Stack Name `dop-canary`, Region `us-east-1`, confirm changes `N`, allow SAM CLI IAM role creation `Y`, disable rollback `N`, "HelloWorldFunction has no authentication" `y`, save arguments `Y` (defaults for the rest).

```bash
FN=$(aws cloudformation describe-stack-resource --stack-name dop-canary --logical-resource-id HelloWorldFunction --query StackResourceDetail.PhysicalResourceId --output text)
aws lambda invoke --function-name "$FN:live" out.json && cat out.json
aws lambda get-alias --function-name "$FN" --name live --query FunctionVersion
```

You see the hello world response and `"1"`: version 1 is behind `live`. The first deployment has no old version, so no traffic shifting happens.

## Step 4: Deploy a broken version

In `hello_world/app.py`, add this line at the start of the body of `lambda_handler`, just after its docstring:

```python
    raise Exception("Simulated failure in version 2")
```

```bash
sam build && sam deploy
```

`sam deploy` waits while CloudFormation hands the alias update to CodeDeploy. Open **CodeDeploy > Deployments** and open the running deployment: **Traffic shifting progress** shows 90% on the original version and 10% on the replacement.

## Step 5: Trigger the alarm and watch the rollback

Open a second CloudShell tab (**Actions > New tab**) and run:

```bash
FN=$(aws cloudformation describe-stack-resource --stack-name dop-canary --logical-resource-id HelloWorldFunction --query StackResourceDetail.PhysicalResourceId --output text)
for i in $(seq 1 80); do aws lambda invoke --function-name "$FN:live" /dev/null --query FunctionError --output text; sleep 2; done
```

About one call in ten prints `Unhandled`. Within a few minutes **CloudWatch > Alarms > dop-canary-errors** goes to **In alarm**. CodeDeploy then stops the deployment with a message that the alarm was activated and shifts all traffic back to version 1. In the first tab, `sam deploy` reports that the stack update failed and CloudFormation rolls the stack back.

## Step 6: Deploy a good version

1. Remove the `raise` line and change the message in the `return` block, for example to `"hello version 3"`.
2. Wait until the alarm is back to **OK** (about a minute with no errors). CodeDeploy checks alarms during the deployment, so a deployment started while the alarm is still in ALARM stops at once.
3. Run `sam build && sam deploy`.

After about 5 minutes the deployment shows **Succeeded** with 100% on the new version.

## Check your work

- **CodeDeploy > Deployments** shows one deployment **Stopped** (rolled back by the alarm) and a later one **Succeeded**.
- `aws lambda invoke --function-name "$FN:live" out.json && cat out.json` prints `hello version 3`.
- The stack events in CloudFormation show the failed update and its rollback before the final successful update.

## Clean up

```bash
sam delete --stack-name dop-canary --no-prompts
aws logs delete-log-group --log-group-name "/aws/lambda/$FN"
```

`sam delete` removes the function, alias, alarm, API, CodeDeploy application and roles. SAM also created a stack named `aws-sam-cli-managed-default` with an artifacts bucket; keep it if you use SAM again, or empty its bucket and delete that stack.
