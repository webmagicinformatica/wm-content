# Lab: Roll out a baseline to two Regions with CloudFormation StackSets

## Goal

Deploy the same baseline stack to two Regions from one place with **AWS CloudFormation StackSets**, update it everywhere in one operation, override a parameter for one Region, and detect drift. In an organization the same stack set would target OUs with automatic deployment to new accounts; with one account, you use the **self-managed** permission model.

## Where and cost

- Your own AWS account: AWS CloudShell and the CloudFormation console in us-east-1 (deploying to us-east-1 and us-west-2).
- About 35 minutes.
- Cost: nothing. CloudFormation, SNS topics with no messages and standard SSM parameters have no charge.

## Before you start

- Watch the lessons "CloudFormation StackSets and AWS RAM: deploying and sharing across accounts and Regions" and "Multi-account pipelines: cross-account roles, KMS-encrypted artifacts and deployment accounts".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Create the two StackSets roles

Self-managed stack sets need an **administration role** in the account that owns the stack set and an **execution role** in each target account. Here both are in your one account.

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam create-role --role-name AWSCloudFormationStackSetAdministrationRole --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"cloudformation.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam put-role-policy --role-name AWSCloudFormationStackSetAdministrationRole --policy-name assume-execution \
  --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"sts:AssumeRole","Resource":"arn:aws:iam::*:role/AWSCloudFormationStackSetExecutionRole"}]}'
aws iam create-role --role-name AWSCloudFormationStackSetExecutionRole --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT:root\"},\"Action\":\"sts:AssumeRole\"}]}" >/dev/null
aws iam attach-role-policy --role-name AWSCloudFormationStackSetExecutionRole --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
```

If you already have these roles from earlier work, the `create-role` calls fail with `EntityAlreadyExists`; that is fine. In production, scope the execution role to the services your baseline deploys instead of `AdministratorAccess`.

## Step 2: The baseline template

```bash
cat > baseline.yaml <<'YAML'
AWSTemplateFormatVersion: '2010-09-09'
Description: SAP lab baseline - an alerts topic and an ownership parameter
Parameters:
  Owner:
    Type: String
    Default: platform-team
  RetentionDays:
    Type: String
    Default: '30'
Resources:
  AlertsTopic:
    Type: AWS::SNS::Topic
    Properties:
      TopicName: sap-baseline-alerts
  OwnerParameter:
    Type: AWS::SSM::Parameter
    Properties:
      Name: /sap/baseline/owner
      Type: String
      Value: !Ref Owner
  RetentionParameter:
    Type: AWS::SSM::Parameter
    Properties:
      Name: /sap/baseline/log-retention-days
      Type: String
      Value: !Ref RetentionDays
Outputs:
  TopicArn:
    Value: !Ref AlertsTopic
YAML
```

## Step 3: Create the stack set and its instances

```bash
aws cloudformation create-stack-set --stack-set-name sap-baseline --template-body file://baseline.yaml \
  --permission-model SELF_MANAGED --query StackSetId --output text
OP=$(aws cloudformation create-stack-instances --stack-set-name sap-baseline \
  --accounts $ACCOUNT --regions us-east-1 us-west-2 \
  --operation-preferences RegionConcurrencyType=PARALLEL,FailureToleranceCount=0,MaxConcurrentCount=1 \
  --query OperationId --output text)
until [ "$(aws cloudformation describe-stack-set-operation --stack-set-name sap-baseline --operation-id $OP --query StackSetOperation.Status --output text)" != "RUNNING" ]; do sleep 10; echo running; done
aws cloudformation list-stack-instances --stack-set-name sap-baseline \
  --query 'Summaries[].[Region,StackInstanceStatus.DetailedStatus]' --output text
```

Both Regions show `SUCCEEDED`. Check one deployed value in each Region:

```bash
for R in us-east-1 us-west-2; do echo "$R: $(aws ssm get-parameter --region $R --name /sap/baseline/owner --query Parameter.Value --output text)"; done
```

Both print `platform-team`. The **operation preferences** decide the blast radius of every change: how many Regions and accounts at a time, and how many failures stop the operation.

## Step 4: Update everywhere, then override one Region

Change a parameter for all instances:

```bash
OP=$(aws cloudformation update-stack-set --stack-set-name sap-baseline --use-previous-template \
  --parameters ParameterKey=Owner,ParameterValue=cloud-platform ParameterKey=RetentionDays,UsePreviousValue=true \
  --query OperationId --output text)
until [ "$(aws cloudformation describe-stack-set-operation --stack-set-name sap-baseline --operation-id $OP --query StackSetOperation.Status --output text)" != "RUNNING" ]; do sleep 10; echo running; done
```

Then give us-west-2 a longer retention, for example because of a local rule:

```bash
OP=$(aws cloudformation update-stack-instances --stack-set-name sap-baseline --accounts $ACCOUNT --regions us-west-2 \
  --parameter-overrides ParameterKey=RetentionDays,ParameterValue=365 --query OperationId --output text)
until [ "$(aws cloudformation describe-stack-set-operation --stack-set-name sap-baseline --operation-id $OP --query StackSetOperation.Status --output text)" != "RUNNING" ]; do sleep 10; echo running; done
for R in us-east-1 us-west-2; do
  echo "$R: owner=$(aws ssm get-parameter --region $R --name /sap/baseline/owner --query Parameter.Value --output text)" \
    "retention=$(aws ssm get-parameter --region $R --name /sap/baseline/log-retention-days --query Parameter.Value --output text)"
done
```

Expected: both Regions have `owner=cloud-platform`; us-east-1 has `retention=30` and us-west-2 `retention=365`.

## Step 5: Cause and detect drift

Change a deployed resource by hand in us-west-2, outside CloudFormation:

```bash
aws ssm put-parameter --region us-west-2 --name /sap/baseline/owner --value someone-else --overwrite >/dev/null
OP=$(aws cloudformation detect-stack-set-drift --stack-set-name sap-baseline --query OperationId --output text)
until [ "$(aws cloudformation describe-stack-set-operation --stack-set-name sap-baseline --operation-id $OP --query StackSetOperation.Status --output text)" != "RUNNING" ]; do sleep 10; echo running; done
aws cloudformation list-stack-instances --stack-set-name sap-baseline --query 'Summaries[].[Region,DriftStatus]' --output text
```

us-west-2 shows `DRIFTED`, us-east-1 `IN_SYNC`. In the console, **CloudFormation > StackSets > sap-baseline > Stack instances** shows the same; open the us-west-2 stack's **Drifts** to see the changed property. Re-running the stack set update would put the value back.

## Check your work

- One stack set deployed the baseline to two Regions.
- One update changed both; an override changed only us-west-2.
- Drift detection found the manual change in us-west-2 only.

## Clean up

```bash
OP=$(aws cloudformation delete-stack-instances --stack-set-name sap-baseline --accounts $ACCOUNT \
  --regions us-east-1 us-west-2 --no-retain-stacks --query OperationId --output text)
until [ "$(aws cloudformation describe-stack-set-operation --stack-set-name sap-baseline --operation-id $OP --query StackSetOperation.Status --output text)" != "RUNNING" ]; do sleep 10; echo running; done
aws cloudformation delete-stack-set --stack-set-name sap-baseline
aws iam detach-role-policy --role-name AWSCloudFormationStackSetExecutionRole --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
aws iam delete-role --role-name AWSCloudFormationStackSetExecutionRole
aws iam delete-role-policy --role-name AWSCloudFormationStackSetAdministrationRole --policy-name assume-execution
aws iam delete-role --role-name AWSCloudFormationStackSetAdministrationRole
```

Skip the role deletions if the roles existed before this lab and other stack sets use them.

## Troubleshooting

- **Instances fail with `Account ... should have 'AWSCloudFormationStackSetExecutionRole' role`:** the execution role is missing or its trust policy does not name your account; check Step 1 and retry with `create-stack-instances` again.
- **`OperationInProgressException`:** a stack set runs one operation at a time; wait for the current one to finish.
- **Drift status `UNKNOWN` or `NOT_CHECKED`:** the drift operation is still running or failed; run `describe-stack-set-operation` to see its status.
