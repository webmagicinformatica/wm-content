# Lab: A Lambda-backed custom resource and a stack policy

## Goal

Extend CloudFormation with a **custom resource** backed by Lambda that looks up a value at deploy time, see how it handles create, update and delete, and protect a critical resource in the stack with a **stack policy** so an update cannot replace or delete it by accident.

## Where and cost

- Your own AWS account: AWS CloudShell and the CloudFormation console in us-east-1.
- About 30 minutes.
- Cost: nothing in practice. A few Lambda invocations and an SSM parameter; CloudFormation has no charge for AWS resource types.

## Before you start

- Watch the lessons "AWS CloudFormation for operators: change sets, drift, stack policies, rollback and errors" and "Extending CloudFormation: custom resources, macros, modules, nested stacks and Hooks".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: The template

The custom resource returns the latest Amazon Linux 2023 AMI ID and a build stamp. Its Lambda function uses the `cfnresponse` module, which CloudFormation provides for inline (`ZipFile`) Python code, to report success or failure back to the stack.

```bash
mkdir -p ~/dop-custom && cd ~/dop-custom
cat > stack.yaml <<'YAML'
AWSTemplateFormatVersion: '2010-09-09'
Description: dop custom resource and stack policy lab
Parameters:
  Stamp:
    Type: String
    Default: build-1
Resources:
  LookupRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Effect: Allow
            Principal: {Service: lambda.amazonaws.com}
            Action: sts:AssumeRole
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
      Policies:
        - PolicyName: read-ami-parameter
          PolicyDocument:
            Version: '2012-10-17'
            Statement:
              - Effect: Allow
                Action: ssm:GetParameter
                Resource: !Sub arn:aws:ssm:${AWS::Region}::parameter/aws/service/ami-amazon-linux-latest/*
  LookupFunction:
    Type: AWS::Lambda::Function
    Properties:
      FunctionName: dop-lookup
      Runtime: python3.13
      Handler: index.handler
      Timeout: 30
      Role: !GetAtt LookupRole.Arn
      Code:
        ZipFile: |
          import boto3, cfnresponse
          def handler(event, context):
              print("RequestType:", event["RequestType"])
              try:
                  if event["RequestType"] == "Delete":
                      cfnresponse.send(event, context, cfnresponse.SUCCESS, {})
                      return
                  ami = boto3.client("ssm").get_parameter(
                      Name="/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64")["Parameter"]["Value"]
                  stamp = event["ResourceProperties"]["Stamp"]
                  cfnresponse.send(event, context, cfnresponse.SUCCESS, {"AmiId": ami, "Stamp": stamp},
                                   physicalResourceId="dop-lookup-" + stamp)
              except Exception as e:
                  print(e)
                  cfnresponse.send(event, context, cfnresponse.FAILED, {})
  Lookup:
    Type: Custom::AmiLookup
    Properties:
      ServiceToken: !GetAtt LookupFunction.Arn
      Stamp: !Ref Stamp
  Config:
    Type: AWS::SSM::Parameter
    Properties:
      Name: /dop/app/config
      Type: String
      Value: !Sub '${Lookup.AmiId} ${Lookup.Stamp}'
Outputs:
  AmiId:
    Value: !GetAtt Lookup.AmiId
YAML
```

Always answer the `Delete` request and catch every error: a custom resource that never responds leaves the stack waiting for up to an hour.

## Step 2: Create the stack with a stack policy

The policy allows every update except replacing or deleting the `Config` parameter:

```bash
cat > policy.json <<'JSON'
{"Statement":[
  {"Effect":"Allow","Action":"Update:*","Principal":"*","Resource":"*"},
  {"Effect":"Deny","Action":["Update:Replace","Update:Delete"],"Principal":"*","Resource":"LogicalResourceId/Config"}]}
JSON
aws cloudformation create-stack --stack-name dop-custom --template-body file://stack.yaml \
  --capabilities CAPABILITY_IAM --stack-policy-body file://policy.json
aws cloudformation wait stack-create-complete --stack-name dop-custom
aws ssm get-parameter --name /dop/app/config --query Parameter.Value --output text
```

The parameter holds an AMI ID and `build-1`. In **CloudWatch > Log groups > /aws/lambda/dop-lookup**, the log shows `RequestType: Create`.

## Step 3: Update through the custom resource

```bash
aws cloudformation update-stack --stack-name dop-custom --use-previous-template --capabilities CAPABILITY_IAM \
  --parameters ParameterKey=Stamp,ParameterValue=build-2
aws cloudformation wait stack-update-complete --stack-name dop-custom
aws ssm get-parameter --name /dop/app/config --query Parameter.Value --output text
```

The value now ends `build-2`, and the log shows `RequestType: Update`. Because the function returned a new physical ID (`dop-lookup-build-2`), CloudFormation treats it as a replacement and, at the end of the update, sends a `Delete` for the old ID (`dop-lookup-build-1`): look for that third log line. Updating `Config`'s value is an in-place change, which the stack policy allows.

## Step 4: Try to replace the protected resource

Changing an SSM parameter's `Name` replaces it. Try it:

```bash
sed 's#Name: /dop/app/config#Name: /dop/app/config-v2#' stack.yaml > stack-v2.yaml
aws cloudformation update-stack --stack-name dop-custom --template-body file://stack-v2.yaml \
  --capabilities CAPABILITY_IAM --parameters ParameterKey=Stamp,UsePreviousValue=true
aws cloudformation wait stack-update-complete --stack-name dop-custom
aws cloudformation describe-stack-events --stack-name dop-custom --max-items 15 \
  --query 'StackEvents[?ResourceStatusReason!=`null`].[LogicalResourceId,ResourceStatus,ResourceStatusReason]' --output text | head -5
```

The wait fails, and the events show `Config` with `UPDATE_FAILED` and a reason saying the action is denied by the stack policy, followed by `UPDATE_ROLLBACK_COMPLETE`. Nothing was replaced. To make such a change on purpose, you pass a temporary override policy with `--stack-policy-during-update-body`.

## Check your work

- The custom resource put the AMI ID and stamp into `/dop/app/config`, and its log shows Create, Update and Delete requests.
- The stack policy blocked the replacement of `Config`, and the stack rolled back.

## Clean up

```bash
aws cloudformation delete-stack --stack-name dop-custom
aws cloudformation wait stack-delete-complete --stack-name dop-custom
aws logs delete-log-group --log-group-name /aws/lambda/dop-lookup
cd ~ && rm -rf ~/dop-custom
```

A stack policy does not protect against deleting the whole stack; for that, use termination protection.

## Troubleshooting

- **The stack hangs in `CREATE_IN_PROGRESS` on `Lookup`:** the function did not respond. Read its log; after the custom resource timeout CloudFormation fails and rolls back.
- **`InsufficientCapabilitiesException`:** add `--capabilities CAPABILITY_IAM`.
- **The update in Step 4 succeeds:** the stack policy was not set; check it with `aws cloudformation get-stack-policy --stack-name dop-custom`.
