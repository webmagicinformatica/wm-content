# Lab: CloudFormation change sets, drift detection and stack events

**Goal:** operate a CloudFormation stack the way an operator does: preview an update with a change set, find a manual change with drift detection, and read a failure in the stack events.

**Where and cost:** your own AWS account, us-east-1, in AWS CloudShell and the CloudFormation console. About 25 minutes. An empty S3 bucket and an SNS topic cost nothing at this scale. Delete the stacks at the end.

**Before you start:** sign in as your admin identity, check the Region is **US East (N. Virginia)**, and open **AWS CloudShell**.

## 1. Write a small template

```bash
mkdir -p ~/cfn-lab && cd ~/cfn-lab
NAME=lab-cfn-$RANDOM$RANDOM
echo $NAME
cat > stack.yaml <<YAML
AWSTemplateFormatVersion: "2010-09-09"
Description: CloudOps lab stack
Resources:
  LabBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: $NAME
      VersioningConfiguration:
        Status: Enabled
      Tags:
        - Key: team
          Value: ops
  LabTopic:
    Type: AWS::SNS::Topic
    Properties:
      TopicName: lab-cfn-alerts
YAML
cat stack.yaml
```

The bucket has an explicit name on purpose: you'll use it to cause a failure later. Keep the CloudShell tab open: `NAME` is used below.

## 2. Create the stack

```bash
aws cloudformation deploy --stack-name lab-cfn --template-file stack.yaml
```

Open the **CloudFormation console**, choose `lab-cfn`, and look at the **Events** tab (oldest at the bottom) and the **Resources** tab, which maps each logical ID to the physical resource.

## 3. Preview an update with a change set

1. Edit the template: change the tag value from `ops` to `platform`, and add an output at the end:

```bash
sed -i 's/Value: ops/Value: platform/' stack.yaml
cat >> stack.yaml <<'YAML'
Outputs:
  BucketArn:
    Value: !GetAtt LabBucket.Arn
YAML
```

2. Create a change set without running it:

```bash
aws cloudformation create-change-set --stack-name lab-cfn --change-set-name tag-and-output \
  --template-body file://stack.yaml
aws cloudformation wait change-set-create-complete --stack-name lab-cfn --change-set-name tag-and-output
aws cloudformation describe-change-set --stack-name lab-cfn --change-set-name tag-and-output \
  --query 'Changes[].ResourceChange.[Action,LogicalResourceId,Replacement]' --output table
```

The bucket shows **Modify** with **Replacement False**: changing a tag is an in-place update. (Changing `BucketName` would show **True**, which would mean a new bucket.)

3. Run it, then check the output:

```bash
aws cloudformation execute-change-set --stack-name lab-cfn --change-set-name tag-and-output
aws cloudformation wait stack-update-complete --stack-name lab-cfn
aws cloudformation describe-stacks --stack-name lab-cfn --query 'Stacks[0].Outputs'
```

## 4. Make a manual change and detect drift

1. In the **S3 console**, open your `lab-cfn-...` bucket, go to **Properties > Bucket Versioning > Edit**, choose **Suspend**, and save.
2. In the CloudFormation console, select `lab-cfn` and choose **Stack actions > Detect drift**. When it finishes, choose **Stack actions > View drift results**.
3. `LabBucket` shows **MODIFIED**. Select it and choose **View drift details**: the expected `VersioningConfiguration.Status` is `Enabled`, the actual is `Suspended`.

To fix drift you'd either put the setting back by hand or change the template to match. Turn versioning back on in the S3 console now.

## 5. Cause a failure and read the events

Create a second stack from the same template. The bucket name is already taken by the first stack:

```bash
aws cloudformation create-stack --stack-name lab-cfn-copy --template-body file://stack.yaml
aws cloudformation wait stack-create-complete --stack-name lab-cfn-copy || echo "create failed, as expected"
aws cloudformation describe-stack-events --stack-name lab-cfn-copy \
  --query 'StackEvents[?ResourceStatus==`CREATE_FAILED`].[LogicalResourceId,ResourceStatusReason]' --output table
```

The first failure is `LabBucket` with a reason saying the bucket **already exists**. `LabTopic` may also fail, with a reason saying it was **cancelled** or that the topic name already exists: always read the oldest failure first. The stack rolls back to **ROLLBACK_COMPLETE**. A stack in that state can only be deleted.

The fix in a real template is to remove the explicit `BucketName` and let CloudFormation generate a unique name.

## Check your work

- The change set showed the bucket as **Modify** with **Replacement False**, and the stack now has a `BucketArn` output.
- Drift detection marked `LabBucket` **MODIFIED** while versioning was suspended.
- `lab-cfn-copy` events show the **already exists** error.

## Clean up

```bash
aws cloudformation delete-stack --stack-name lab-cfn-copy
aws cloudformation delete-stack --stack-name lab-cfn
aws cloudformation wait stack-delete-complete --stack-name lab-cfn
rm -rf ~/cfn-lab
```

If deleting `lab-cfn` fails because the bucket isn't empty, empty it in the S3 console (all versions) and delete the stack again.
