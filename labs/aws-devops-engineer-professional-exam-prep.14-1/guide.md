# Lab: Find and fix three failures: a CodeBuild build, a CloudFormation stack and an Auto Scaling launch

**Goal:** Practise reading the evidence each service leaves when something fails: CodeBuild phase details and logs, CloudFormation stack events, Auto Scaling activity history and CloudTrail Event history. You break three things on purpose, diagnose each from its own record and fix it.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 40 minutes. Cents: a few build minutes and a few minutes of one t3.micro.

## Before you start

- Sign in as an administrator, select **US East (N. Virginia)** and open **CloudShell**.
- Keep a notes file open for one line per failure.

## Failure 1: a CodeBuild build

```bash
SFX=ab-4821   # your suffix
aws s3 mb s3://dop-ts-src-$SFX && aws s3 mb s3://dop-ts-out-$SFX
mkdir ts && cd ts
cat > buildspec.yml <<YML
version: 0.2
env:
  variables:
    OUT_BUCKET: dop-ts-out-$SFX
phases:
  build:
    commands:
      - test -f VERSION
      - echo "version \$(cat VERSION)" > build.txt
  post_build:
    commands:
      - aws s3api get-bucket-acl --bucket "\$OUT_BUCKET" > /dev/null
      - aws s3 cp build.txt "s3://\$OUT_BUCKET/build.txt"
YML
zip ../ts.zip buildspec.yml && aws s3 cp ../ts.zip s3://dop-ts-src-$SFX/ && cd ..
```

1. **CodeBuild > Build projects > Create build project**: name `dop-ts`, source **Amazon S3**, bucket `dop-ts-src-<suffix>`, key `ts.zip`, managed **Amazon Linux** standard image, **New service role**, **Use a buildspec file**. Create it and **Start build**.
2. Open the build run, tab **Phase details**. **BUILD** failed: `COMMAND_EXECUTION_ERROR ... test -f VERSION. Reason: exit status 1`. **POST_BUILD** also failed.
3. Tab **Build logs**: near the end, `An error occurred (AccessDenied) when calling the GetBucketAcl operation`. The service role only has access to the source bucket.
4. Fix both:

```bash
cd ts && echo "1.0.0" > VERSION && zip ../ts.zip buildspec.yml VERSION && aws s3 cp ../ts.zip s3://dop-ts-src-$SFX/ && cd ..
aws iam put-role-policy --role-name codebuild-dop-ts-service-role --policy-name dop-ts-out \
  --policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"s3:GetBucketAcl\",\"Resource\":\"arn:aws:s3:::dop-ts-out-$SFX\"},{\"Effect\":\"Allow\",\"Action\":\"s3:PutObject\",\"Resource\":\"arn:aws:s3:::dop-ts-out-$SFX/*\"}]}"
```

5. **Retry build**. It succeeds and `build.txt` is in the output bucket.

## Find the AccessDenied in CloudTrail

1. Open **CloudTrail > Event history**. Lookup attribute **Event name**, value `GetBucketAcl`.
2. Open the event from the failed build. The JSON shows `"errorCode": "AccessDenied"` and `userIdentity.arn` ending in `assumed-role/codebuild-dop-ts-service-role/...`.

Event history only holds management events. Bucket calls such as `GetBucketAcl` are management events; object calls such as the `PutObject` behind `aws s3 cp` are data events, which you only see with a trail that logs S3 data events.

## Failure 2: a CloudFormation stack

```bash
cat > two.yaml <<'YML'
Resources:
  Topic:
    Type: AWS::SNS::Topic
  Queue:
    Type: AWS::SQS::Queue
    DependsOn: Topic
    Properties:
      MessageRetentionPeriod: 30
YML
aws cloudformation create-stack --stack-name dop-ts-stack --template-body file://two.yaml
```

1. Open **CloudFormation > Stacks > dop-ts-stack > Events**. Sort by time and find the **first** `CREATE_FAILED` event: `Queue`, with a reason saying the value for `MessageRetentionPeriod` is invalid (SQS accepts 60 seconds to 14 days). Later events such as `Topic DELETE_COMPLETE` are only the rollback. The console may also offer a root-cause view of the failure.
2. Fix and recreate:

```bash
aws cloudformation delete-stack --stack-name dop-ts-stack
aws cloudformation wait stack-delete-complete --stack-name dop-ts-stack
sed -i 's/MessageRetentionPeriod: 30/MessageRetentionPeriod: 345600/' two.yaml
aws cloudformation create-stack --stack-name dop-ts-stack --template-body file://two.yaml
```

The stack reaches `CREATE_COMPLETE`. A stack in `ROLLBACK_COMPLETE` cannot be updated, which is why you delete and recreate it.

## Failure 3: an Auto Scaling launch

```bash
SUBNETS=$(aws ec2 describe-subnets --filters Name=default-for-az,Values=true --query 'Subnets[0:2].SubnetId' --output text | tr '\t' ',')
aws ec2 create-launch-template --launch-template-name dop-ts-lt --launch-template-data '{"ImageId":"resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64","InstanceType":"t3.micro"}'
aws autoscaling create-auto-scaling-group --auto-scaling-group-name dop-ts-asg --launch-template 'LaunchTemplateName=dop-ts-lt,Version=$Latest' \
  --min-size 0 --max-size 1 --desired-capacity 0 --vpc-zone-identifier "$SUBNETS"
aws ec2 create-launch-template-version --launch-template-name dop-ts-lt --source-version 1 --launch-template-data '{"ImageId":"ami-0123456789abcdef0"}'
aws autoscaling set-desired-capacity --auto-scaling-group-name dop-ts-asg --desired-capacity 1
```

Version 2 of the template points at an AMI ID that does not exist. If a command rejects it at once with a validation error, that message is your diagnosis.

1. Open **EC2 > Auto Scaling groups > dop-ts-asg > Activity**. **Activity history** shows **Failed** launches with a status message that the image ID does not exist.
2. Fix it with a version that uses a valid AMI:

```bash
aws ec2 create-launch-template-version --launch-template-name dop-ts-lt --source-version 1 --launch-template-data '{"InstanceType":"t3.micro"}'
```

The group uses `$Latest`, so its next attempt uses version 3 and the activity shows **Successful**.

## Write your notes

One line each, for example:

- CodeBuild: build failed in BUILD and POST_BUILD; found in Phase details, the log and CloudTrail; added VERSION and an S3 policy for the role.
- CloudFormation: stack rolled back; first CREATE_FAILED event named the invalid retention period; set it to 345600 and recreated.
- Auto Scaling: no instance launched; Activity history said the AMI did not exist; pointed the template at a valid AMI.

Optional: in Regions where it is available, open **CloudWatch > Investigations** (under AI Operations) and start an investigation from the failed build to compare its suggestions with your diagnosis.

## Check your work

All three failures are diagnosed from their own logs or events, fixed, and each has a one-line note.

## Clean up

```bash
aws autoscaling delete-auto-scaling-group --auto-scaling-group-name dop-ts-asg --force-delete
aws ec2 delete-launch-template --launch-template-name dop-ts-lt
aws cloudformation delete-stack --stack-name dop-ts-stack
aws codebuild delete-project --name dop-ts
aws s3 rb s3://dop-ts-src-$SFX --force && aws s3 rb s3://dop-ts-out-$SFX --force
aws logs delete-log-group --log-group-name /aws/codebuild/dop-ts
```

Then delete `codebuild-dop-ts-service-role` in **IAM > Roles** and its policy `CodeBuildBasePolicy-dop-ts-us-east-1` in **IAM > Policies**.
