# Lab: Deploy and update a CloudFormation stack with a change set

**Goal**: write a small CloudFormation template for a versioned, tagged S3 bucket, create a stack from it, preview an update with a change set, detect drift after a manual change, and delete the stack with its bucket.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 30 minutes. CloudFormation itself is free for AWS resources, and an empty S3 bucket costs nothing. Nothing here is charged by the hour.

**Before you start**

- Pick a Region near you and stay in it.
- You need a plain text editor on your computer (Notepad, TextEdit in plain text mode, or VS Code) to save two template files.

## Write the template

1. Save this as `bucket-v1.yaml`. YAML is sensitive to indentation, so keep the spaces exactly as shown.

```yaml
AWSTemplateFormatVersion: "2010-09-09"
Description: Lab bucket with versioning and tags

Parameters:
  EnvName:
    Type: String
    Default: lab
    AllowedValues:
      - lab
      - dev
      - test
    Description: Environment name used in the bucket's tags

Resources:
  LabBucket:
    Type: AWS::S3::Bucket
    Properties:
      VersioningConfiguration:
        Status: Enabled
      Tags:
        - Key: Environment
          Value: !Ref EnvName
        - Key: Project
          Value: cfn-lab

Outputs:
  BucketName:
    Description: Name of the lab bucket
    Value: !Ref LabBucket
```

The template has no `BucketName` property, so CloudFormation picks a unique name such as `lab-bucket-stack-labbucket-1a2b3c4d5e6f`. `!Ref` on a bucket returns its name.

## Create the stack

2. Open the **CloudFormation** console and choose **Stacks > Create stack > With new resources (standard)**.
3. Prerequisite: **Choose an existing template**. Specify template: **Upload a template file**, choose `bucket-v1.yaml`, then **Next**.
4. Stack name: `lab-bucket-stack`. Parameter **EnvName**: `lab`. Choose **Next**.
5. On **Configure stack options**, leave the defaults and choose **Next**. Review and choose **Submit**.
6. Read the tabs while it runs:
   - **Events**: `CREATE_IN_PROGRESS` for the stack and for `LabBucket`, then `CREATE_COMPLETE`. Newest events are at the top.
   - **Resources**: logical ID `LabBucket`, type `AWS::S3::Bucket`, and its physical ID, the real bucket name.
   - **Outputs**: key `BucketName` with the same name.

CLI fallback in CloudShell (upload the file with **Actions > Upload file** first):

```bash
aws cloudformation create-stack --stack-name lab-bucket-stack --template-body file://bucket-v1.yaml --parameters ParameterKey=EnvName,ParameterValue=lab
aws cloudformation wait stack-create-complete --stack-name lab-bucket-stack
aws cloudformation describe-stacks --stack-name lab-bucket-stack --query "Stacks[0].Outputs" --output table
```

## Preview an update with a change set

7. Copy `bucket-v1.yaml` to `bucket-v2.yaml` and add a lifecycle rule under `Properties`, at the same level as `VersioningConfiguration`:

```yaml
      LifecycleConfiguration:
        Rules:
          - Id: expire-old-versions
            Status: Enabled
            NoncurrentVersionExpiration:
              NoncurrentDays: 30
```

The rule deletes old object versions 30 days after a newer version replaces them.

8. Open `lab-bucket-stack` and choose **Stack actions > Create a change set** (some consoles also offer it under the **Update stack** menu).
9. Choose **Replace existing template**, **Upload a template file**, pick `bucket-v2.yaml` and choose **Next**.
10. On **Specify stack details**, Change set name: `add-lifecycle`, and keep **EnvName** as `lab`. Choose **Next**, leave the stack options as they are and choose **Next**, then on the review page choose **Submit**.
11. When its status is `CREATE_COMPLETE`, read the **Changes** tab: Action **Modify**, Logical ID `LabBucket`, Replacement **False**. Nothing has changed yet. Modify with no replacement means the same bucket is updated in place. **True** would mean a new bucket with a new name, and the old one deleted, which you would want to know before you run it.
12. Choose **Execute change set**, keep the default failure option and choose **Execute change set**. The stack goes to `UPDATE_COMPLETE`. In S3, the bucket's **Management** tab now shows the rule `expire-old-versions`.

CLI fallback:

```bash
aws cloudformation create-change-set --stack-name lab-bucket-stack --change-set-name add-lifecycle --template-body file://bucket-v2.yaml --parameters ParameterKey=EnvName,UsePreviousValue=true
aws cloudformation wait change-set-create-complete --stack-name lab-bucket-stack --change-set-name add-lifecycle
aws cloudformation describe-change-set --stack-name lab-bucket-stack --change-set-name add-lifecycle --query "Changes[].ResourceChange.[Action,LogicalResourceId,Replacement]" --output table
aws cloudformation execute-change-set --stack-name lab-bucket-stack --change-set-name add-lifecycle
```

The table shows `Modify`, `LabBucket`, `False`.

## Detect drift after a manual change

13. In **S3**, open the stack's bucket, then **Properties > Tags > Edit**. Change the value of `Environment` from `lab` to `manual-change` and choose **Save changes**.
14. Back in CloudFormation, open the stack and choose **Stack actions > Detect drift**. It takes a few seconds.
15. Choose **Stack actions > View drift results**. The stack drift status is **DRIFTED**, and `LabBucket` shows **MODIFIED**. Select it and choose **View drift details**: the `Tags` property shows the expected value `lab` and the actual value `manual-change`.

CLI fallback:

```bash
aws cloudformation detect-stack-drift --stack-name lab-bucket-stack
sleep 15
aws cloudformation describe-stack-resource-drifts --stack-name lab-bucket-stack --query "StackResourceDrifts[].[LogicalResourceId,StackResourceDriftStatus]" --output table
```

Drift detection only reports; it fixes nothing. Running another update from the template, or changing the tag back, brings the bucket back in line.

## Check your work

- `lab-bucket-stack` was created and showed `BucketName` in **Outputs**.
- The change set showed **Modify** with Replacement **False**, and you executed it.
- Drift detection reported `LabBucket` as **MODIFIED** because of the tag.

## Clean up

This is the only lab with this stack, so delete everything.

1. If you uploaded any files to the bucket, open it in S3, choose **Empty**, type `permanently delete` and confirm. This removes every version too. A stack cannot delete a bucket that still holds objects.
2. In CloudFormation, select `lab-bucket-stack`, choose **Delete** and confirm. The **Events** tab shows `DELETE_IN_PROGRESS` and then the stack disappears from the list.
3. In **S3 > Buckets**, check that no bucket whose name starts with `lab-bucket-stack` is left.

Or from CloudShell:

```bash
aws cloudformation delete-stack --stack-name lab-bucket-stack
aws cloudformation wait stack-delete-complete --stack-name lab-bucket-stack
aws s3 ls | grep lab-bucket-stack
```

The last command prints nothing when the bucket is gone.
