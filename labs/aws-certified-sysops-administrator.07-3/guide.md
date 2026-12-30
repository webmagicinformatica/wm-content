# Lab: Deploy one template to two Regions with CloudFormation StackSets

**Goal:** use **CloudFormation StackSets** to deploy the same baseline stack to two Regions from one place. You set up the administration and execution roles for **self-managed** permissions, roll out a change to every stack instance with operation preferences, and detect **drift** when someone changes one Region by hand. With AWS Organizations, the same approach reaches every account in an OU.

**Where and cost:** your own AWS account, in AWS CloudShell and the CloudFormation console, Regions us-east-1 and us-west-2. About 25 minutes. CloudFormation and StackSets are free for AWS resource types, and the template only creates Systems Manager Parameter Store standard parameters, which are free. The lab costs nothing.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

## Part 1: The two roles for self-managed StackSets

StackSets with **self-managed** permissions need two roles with these exact names. The **administration role**, in the account that owns the stack set, may assume the **execution role**. The execution role lives in each target account (here, the same account) and does the actual deployment.

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws iam create-role --role-name AWSCloudFormationStackSetAdministrationRole --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"cloudformation.amazonaws.com"},"Action":"sts:AssumeRole"}]}' \
  --query Role.Arn --output text
aws iam put-role-policy --role-name AWSCloudFormationStackSetAdministrationRole --policy-name assume-execution --policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"sts:AssumeRole","Resource":"arn:aws:iam::*:role/AWSCloudFormationStackSetExecutionRole"}]}'
aws iam create-role --role-name AWSCloudFormationStackSetExecutionRole --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT_ID:role/AWSCloudFormationStackSetAdministrationRole\"},\"Action\":\"sts:AssumeRole\"}]}" \
  --query Role.Arn --output text
aws iam put-role-policy --role-name AWSCloudFormationStackSetExecutionRole --policy-name deploy-baseline --policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["cloudformation:*","ssm:*"],"Resource":"*"}]}'
```

The execution role is limited to CloudFormation and Systems Manager, which is all this template needs. AWS's sample execution role uses `AdministratorAccess`; in production, give it what your templates need and no more.

With **service-managed** permissions (AWS Organizations), StackSets creates these roles for you and can deploy automatically to new accounts added to an OU.

## Part 2: The template and the stack set

```bash
cat > baseline.yaml <<'EOF'
AWSTemplateFormatVersion: "2010-09-09"
Description: SOA lab - a baseline every Region should have
Parameters:
  Version:
    Type: String
Resources:
  BaselineParameter:
    Type: AWS::SSM::Parameter
    Properties:
      Name: /soa-lab/baseline
      Type: String
      Value: !Sub "baseline ${Version} in ${AWS::Region}"
      Description: Managed by the soa-lab-baseline stack set
Outputs:
  Value:
    Value: !GetAtt BaselineParameter.Value
EOF
sleep 10
aws cloudformation create-stack-set --stack-set-name soa-lab-baseline --template-body file://baseline.yaml \
  --parameters ParameterKey=Version,ParameterValue=v1 --query StackSetId --output text
```

The stack set is only the **definition**: the template, the parameters and the permission model. Nothing is deployed yet.

## Part 3: Deploy stack instances to two Regions

```bash
waitop() {
  until s=$(aws cloudformation describe-stack-set-operation --stack-set-name soa-lab-baseline --operation-id $1 \
    --query StackSetOperation.Status --output text); [ "$s" = SUCCEEDED ] || [ "$s" = FAILED ] || [ "$s" = STOPPED ]; do
    echo "$(date +%T) $s"; sleep 15; done; echo $s
}
OP=$(aws cloudformation create-stack-instances --stack-set-name soa-lab-baseline --accounts $ACCOUNT_ID \
  --regions us-east-1 us-west-2 \
  --operation-preferences RegionConcurrencyType=SEQUENTIAL,MaxConcurrentCount=1,FailureToleranceCount=0 \
  --query OperationId --output text)
waitop $OP
for r in us-east-1 us-west-2; do
  echo "$r: $(aws ssm get-parameter --name /soa-lab/baseline --region $r --query Parameter.Value --output text)"
done
```

The operation goes `RUNNING`, then `SUCCEEDED`, in a minute or two. Each Region now has a **stack instance**: a normal stack named `StackSet-soa-lab-baseline-...`. The parameter reads `baseline v1 in us-east-1` and `baseline v1 in us-west-2`.

The operation preferences control the rollout:

- **`RegionConcurrencyType=SEQUENTIAL`**: one Region at a time, in the order given (`PARALLEL` deploys to all Regions at once).
- **`MaxConcurrentCount=1`**: in each Region, deploy to one account at a time.
- **`FailureToleranceCount=0`**: stop as soon as one account fails in a Region, so a bad change doesn't spread.

The counts are per Region and count **accounts**, so with one account they matter little here. For many accounts you'd use percentages instead, such as `MaxConcurrentPercentage` and `FailureTolerancePercentage`.

## Part 4: Roll out a change everywhere

```bash
OP=$(aws cloudformation update-stack-set --stack-set-name soa-lab-baseline --use-previous-template \
  --parameters ParameterKey=Version,ParameterValue=v2 \
  --operation-preferences RegionConcurrencyType=SEQUENTIAL,MaxConcurrentCount=1,FailureToleranceCount=0 \
  --query OperationId --output text)
waitop $OP
for r in us-east-1 us-west-2; do
  echo "$r: $(aws ssm get-parameter --name /soa-lab/baseline --region $r --query Parameter.Value --output text)"
done
```

Both Regions now say `v2`. One update, every stack instance updated, in a controlled order.

## Part 5: Detect drift

Someone "fixes" something by hand in Oregon:

```bash
aws ssm put-parameter --name /soa-lab/baseline --region us-west-2 --type String \
  --value "hand-edited in us-west-2" --overwrite --query Version --output text
OP=$(aws cloudformation detect-stack-set-drift --stack-set-name soa-lab-baseline --query OperationId --output text)
waitop $OP
aws cloudformation list-stack-instances --stack-set-name soa-lab-baseline \
  --query 'Summaries[].[Region, DriftStatus, Status]' --output text
```

Output: `us-east-1 IN_SYNC CURRENT` and `us-west-2 DRIFTED CURRENT`. Drift detection compared each stack instance with its template and found the hand edit. Running the same update again would **not** fix it: CloudFormation compares the new template and parameters with its own record, not with the live resource, so it sees nothing to change. Fix drift by putting the value back by hand and detecting drift again, or by deploying a real change through the stack set, such as `v3`. Then tell your team to change the stack set rather than the Regions.

Try the second way:

```bash
OP=$(aws cloudformation update-stack-set --stack-set-name soa-lab-baseline --use-previous-template \
  --parameters ParameterKey=Version,ParameterValue=v3 --query OperationId --output text)
waitop $OP
aws ssm get-parameter --name /soa-lab/baseline --region us-west-2 --query Parameter.Value --output text
```

Output: `baseline v3 in us-west-2`. The update set the value again, replacing the hand edit.

In the console, open **CloudFormation**, **StackSets**, `soa-lab-baseline`:

- **Stack instances** shows both Regions and their drift status.
- **Operations** lists the create, update and drift detection operations.
- **Parameters** shows `v3`, the last value you set.

## Check your work

- `/soa-lab/baseline` existed in both Regions, first as `v1`, then as `v2` after one update.
- After the hand edit, drift detection marked us-west-2 as `DRIFTED` and us-east-1 as `IN_SYNC`.

## Clean up

```bash
OP=$(aws cloudformation delete-stack-instances --stack-set-name soa-lab-baseline --accounts $ACCOUNT_ID \
  --regions us-east-1 us-west-2 --no-retain-stacks --query OperationId --output text)
waitop $OP
aws cloudformation delete-stack-set --stack-set-name soa-lab-baseline
aws iam delete-role-policy --role-name AWSCloudFormationStackSetExecutionRole --policy-name deploy-baseline
aws iam delete-role --role-name AWSCloudFormationStackSetExecutionRole
aws iam delete-role-policy --role-name AWSCloudFormationStackSetAdministrationRole --policy-name assume-execution
aws iam delete-role --role-name AWSCloudFormationStackSetAdministrationRole
rm -f baseline.yaml
```

A stack set can only be deleted once it has no stack instances. `--no-retain-stacks` deletes the stacks, and with them the parameters.

## Troubleshooting

- **The operation fails with `Account ... should have 'AWSCloudFormationStackSetExecutionRole' role with trust relationship to Role 'AWSCloudFormationStackSetAdministrationRole'`**: the roles are new; wait 30 seconds and create the stack instances again. Check both role names are exact.
- **`OperationInProgressException`**: only one operation runs at a time on a stack set; wait for the current one with `waitop`.
- **A stack instance shows `OUTDATED`**: its last operation failed; read the reason with `aws cloudformation list-stack-instances --stack-set-name soa-lab-baseline --query 'Summaries[].[Region, StatusReason]'`.
- **`waitop: command not found`**: the function is lost when CloudShell restarts; paste its definition from Part 3 again.
