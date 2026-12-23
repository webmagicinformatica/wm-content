# Lab: Create, change and delete a stack with AWS CloudFormation

**Goal:** write a short CloudFormation template, create a stack from it, change it safely with a change set, read its output from the CLI, and delete everything in one step.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 20 minutes. CloudFormation is free; an empty S3 bucket costs nothing.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`.

## 1. Write the template in CloudShell

1. Open **CloudShell** from the top bar.
2. Create the file with this command (copy all of it):

```bash
cat > bucket.yaml <<'EOF'
AWSTemplateFormatVersion: "2010-09-09"
Description: One versioned S3 bucket for the CloudFormation lab
Resources:
  LabBucket:
    Type: AWS::S3::Bucket
    Properties:
      VersioningConfiguration:
        Status: Enabled
      Tags:
        - Key: project
          Value: clf-lab
Outputs:
  BucketName:
    Description: Name of the lab bucket
    Value: !Ref LabBucket
EOF
```

3. Run `cat bucket.yaml` to check it. You'll see the same YAML.
4. Download it to your computer: choose **Actions**, then **Download file**, and type `/home/cloudshell-user/bucket.yaml`.

The template doesn't name the bucket, so CloudFormation picks a unique name for you.

## 2. Create the stack

1. Open **CloudFormation** and choose **Create stack**, then **With new resources (standard)**.
2. Choose **Choose an existing template**, then **Upload a template file**, choose `bucket.yaml`, and choose **Next**.
3. Stack name: `clf-lab-stack`. Choose **Next**, keep the defaults on **Configure stack options**, choose **Next**, then **Submit**.
4. Open the **Events** tab and refresh until the stack's status is `CREATE_COMPLETE` (under a minute).

## 3. Look at what it built

1. Open the **Resources** tab: one resource, `LabBucket`, of type `AWS::S3::Bucket`. Its **Physical ID** is the real bucket name.
2. Open the **Outputs** tab: `BucketName` shows the same name.
3. Choose the link in the **Resources** tab to open the bucket in Amazon S3. On its **Properties** tab, **Bucket Versioning** says **Enabled**. On **Tags**, you'll see `project` = `clf-lab` (plus tags CloudFormation adds itself).

## 4. Change the stack with a change set

1. In CloudShell, add a second tag:

```bash
sed -i 's/          Value: clf-lab/          Value: clf-lab\n        - Key: owner\n          Value: learner/' bucket.yaml
cat bucket.yaml
```

The `Tags` list now has `project` and `owner`. You can use your first name instead of `learner`.

2. Download the file again (**Actions**, **Download file**, `/home/cloudshell-user/bucket.yaml`).
3. In CloudFormation, select `clf-lab-stack`, choose **Stack actions**, then **Create change set for current stack**.
4. Choose **Replace existing template**, **Upload a template file**, choose the new `bucket.yaml`, and go through **Next** to **Submit**. Name the change set `add-owner-tag`.
5. Open the change set and read the **Changes**: one **Modify** action on `LabBucket`, with **Replacement** `False`. The bucket will be updated in place, not rebuilt.
6. Choose **Execute change set**, keep the defaults, and choose **Execute change set**. Wait for `UPDATE_COMPLETE`.

## 5. Read the output from the CLI

```bash
aws cloudformation describe-stacks --stack-name clf-lab-stack \
  --query "Stacks[0].[StackStatus,Outputs]" --output json
```

The output shows `UPDATE_COMPLETE` and the `BucketName` output with the same bucket name as the console.

## 6. Think about repeatability

Note which steps were one-time console clicks (opening pages, uploading) and which live in the template (the bucket, its versioning, its tags). The template could create the same bucket in another Region or account in a minute, every time, the same way. That's the point of infrastructure as code.

## Check your work

- `clf-lab-stack` shows `UPDATE_COMPLETE`.
- The bucket has versioning enabled and the tags `project` and `owner`.
- `describe-stacks` shows the `BucketName` output.

## Clean up

1. In CloudFormation, select `clf-lab-stack` and choose **Delete**, then **Delete**. Wait until it disappears from the list (or shows `DELETE_COMPLETE` when you filter for deleted stacks).
2. CloudFormation deletes the empty bucket with the stack. If deletion fails because the bucket isn't empty, empty it in Amazon S3 (including all versions) and delete the stack again.
3. Optional: run `rm bucket.yaml` in CloudShell and delete the downloaded copies.
