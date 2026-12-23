# Lab: Build a V2 pipeline with an S3 source, a CodeBuild stage and a manual approval

**Goal:** Build an AWS CodePipeline V2 pipeline that picks up a zip from Amazon S3, builds it with AWS CodeBuild, waits for a human approval and then copies the result to a second bucket. You will also see the QUEUED execution mode and a pipeline variable in action.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Expect a few cents: CodeBuild bills per build minute and V2 pipelines bill per action-execution minute after a monthly free allowance. Check the current pricing pages.

## Before you start

- Sign in as an administrator (not the root user) and select **US East (N. Virginia)**.
- Choose a suffix such as your initials and four digits, for example `ab-4821`. Bucket names below use it.

## Step 1: Create the buckets and the source zip

Open **CloudShell** from the console toolbar and run:

```bash
SFX=ab-4821   # your suffix
aws s3 mb s3://dop-src-$SFX && aws s3 mb s3://dop-out-$SFX
aws s3api put-bucket-versioning --bucket dop-src-$SFX --versioning-configuration Status=Enabled
mkdir app && cd app
cat > test.sh <<'SH'
#!/bin/bash
set -e
echo "Running tests"
[ "$((2 + 2))" -eq 4 ]
echo "All tests passed"
SH
cat > buildspec.yml <<'YML'
version: 0.2
env:
  exported-variables:
    - BUILD_ID
phases:
  build:
    commands:
      - bash test.sh
      - export BUILD_ID=$CODEBUILD_BUILD_NUMBER
      - echo "Build $BUILD_ID at $(date -u)" > build.txt
artifacts:
  files:
    - build.txt
YML
zip ../app.zip test.sh buildspec.yml && cd ..
aws s3 cp app.zip s3://dop-src-$SFX/app.zip
```

The source bucket must be versioned: CodePipeline tracks the object version of `app.zip`. In buildspec version 0.2 all commands share one shell, so `BUILD_ID` set in the build phase is exported when the build ends.

## Step 2: Create an SNS topic for approvals

1. Open **Amazon SNS > Topics > Create topic**. Type: **Standard**, Name: `dop-approvals`. Choose **Create topic**.
2. **Create subscription**: Protocol **Email**, Endpoint your email address. Confirm the email you receive.

## Step 3: Create the pipeline

1. Open **CodePipeline > Pipelines > Create pipeline** and choose **Build custom pipeline**.
2. Name: `dop-pipeline`. Execution mode: **Queued**. Service role: **New service role**. Pipeline type V2 is the default.
3. **Source**: Source provider **Amazon S3**, Bucket `dop-src-<suffix>`, S3 object key `app.zip`, Change detection **Amazon EventBridge (recommended)**.
4. **Build**: Provider **AWS CodeBuild**, then **Create project**. In the window that opens: Project name `dop-build`, Environment image **Managed image**, Operating system **Amazon Linux**, Runtime **Standard**, the latest image, Service role **New service role**, Buildspec **Use a buildspec file**. Choose **Continue to CodePipeline**.
5. The wizard gives the build action the variable namespace `BuildVariables` by default. You can check it later under **Edit stage > Edit action > Variable namespace**.
6. **Deploy**: Provider **Amazon S3**, Bucket `dop-out-<suffix>`, tick **Extract file before deploy**. Create the pipeline.
7. Choose **Edit**, then **+ Add stage** between Build and Deploy. Name it `Approve`, add an action: Name `Approval`, Provider **Manual approval**, SNS topic `dop-approvals`, Comments `Build #{BuildVariables.BUILD_ID} is ready for review`. Choose **Done**, then **Save**.

Creating the pipeline starts a first run. When it reaches **Approve**, choose **Review > Reject** so you start clean.

## Step 4: Queue two runs

```bash
cd app && echo "# v2" >> test.sh && zip ../app.zip test.sh buildspec.yml && cd ..
aws s3 cp app.zip s3://dop-src-$SFX/app.zip
sleep 10
cd app && echo "# v3" >> test.sh && zip ../app.zip test.sh buildspec.yml && cd ..
aws s3 cp app.zip s3://dop-src-$SFX/app.zip
```

Open **dop-pipeline > Execution history**. You see two runs. The first waits at **Approve** while the second waits behind it, because QUEUED mode lets only one run occupy a stage at a time and processes runs in order.

## Step 5: Approve one run, reject the other

1. On the pipeline view, choose **Review** on the **Approve** stage. The comment shows the real build number, for example `Build 3 is ready for review`: the variable was resolved. The same text arrives in your approval email.
2. Choose **Approve**. The run continues to **Deploy**.
3. When the second run reaches **Approve**, choose **Review > Reject**.
4. In **Execution history**, open each run and its **Variables** tab to see the `BuildVariables.BUILD_ID` it used.

## Check your work

- Execution history shows the two runs started in upload order, one **Succeeded** and one **Failed** (rejected).
- The approval comment showed the exported `BUILD_ID`.
- `aws s3 ls s3://dop-out-$SFX/` lists `build.txt` from the approved run.

## Clean up

1. Delete the pipeline: `aws codepipeline delete-pipeline --name dop-pipeline`.
2. Delete the build project: `aws codebuild delete-project --name dop-build`.
3. Delete the topic in **SNS > Topics**.
4. Empty and delete both buckets, and the artifact bucket the wizard created (its name starts with `codepipeline-us-east-1-`). In the S3 console choose the bucket, **Empty**, then **Delete**; Empty removes all object versions too.
5. In **EventBridge > Rules**, delete the rule the wizard created for the S3 source (its name starts with `codepipeline-`). If the wizard also created a CloudTrail trail for the source, delete it.
6. Delete the two service roles the wizard created in **IAM > Roles** (names start with `AWSCodePipelineServiceRole-` and `codebuild-dop-build-`), then the customer managed policies it created for them in **IAM > Policies** (names start with `AWSCodePipelineServiceRole-` and `CodeBuildBasePolicy-dop-build-`).
7. In **CloudWatch > Log groups**, delete `/aws/codebuild/dop-build`.
