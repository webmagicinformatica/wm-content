# Lab: Detect and auto-remediate a non-compliant S3 bucket with AWS Config

**Goal**: turn on AWS Config for S3 buckets, let the managed rule `s3-bucket-versioning-enabled` find a bucket without versioning, and have Config fix it automatically with a Systems Manager Automation document. You finish by reading the bucket's configuration timeline.

**Where and cost**: your own AWS account, in the AWS console and AWS CloudShell in your browser, Region **us-east-1** (N. Virginia). About 20 minutes. AWS Config charges per configuration item recorded and per rule evaluation. Recording S3 buckets only, for one short lab, should cost cents; check the current AWS Config pricing page. Stop recording at the end, or charges continue.

**Before you start**

- Sign in as an IAM user or role with administrator access in a lab account.
- Select **US East (N. Virginia) us-east-1**.
- If AWS Config is already set up in this Region (for example by Control Tower), don't change the existing recorder. Skip step 1 and don't delete the recorder in Clean up; only add and remove the rule, the remediation, the test bucket and the role.
- To avoid touching your other buckets, you'll scope the rule to buckets with the tag `scs-lab` = `true`. Without that scope, automatic remediation would turn on versioning for every bucket in the Region.
- Choose a short suffix for unique bucket names, for example `<your-initials>-1234`.

## Step 1: Turn on recording for S3 buckets only

1. Open the **AWS Config** console. If this Region has never used Config, choose **Get started** (if you see **1-click setup**, choose the manual **Get started** option instead, so you can limit recording).
2. **Recording strategy**: choose **Specific resource types**. Resource type: **AWS S3 Bucket**. Frequency: **Continuous**.
3. **Data governance**: choose **Use an existing AWS Config service-linked role** (AWS creates `AWSServiceRoleForConfig` if needed).
4. **Delivery method**: choose **Create a bucket**. Keep the suggested name (it starts with `config-bucket-` followed by your account ID).
5. Choose **Next**. On the **Rules** page, don't add rules yet; choose **Next**, then **Confirm**.
6. Open **Settings** in the left navigation. **Recorder** should show **Recording is on**, for the S3 bucket resource type.

## Step 2: Add the managed rule, scoped by tag

1. Choose **Rules > Add rule**.
2. Rule type: **Add AWS managed rule**. Search for `s3-bucket-versioning-enabled`, select it, choose **Next**.
3. Name: keep `s3-bucket-versioning-enabled`.
4. **Scope of changes**: choose **Tags**. Tag key: `scs-lab`. Tag value: `true`.
5. Leave the parameters empty, choose **Next**, then **Add rule**.

CLI fallback (CloudShell):

```bash
aws configservice put-config-rule --config-rule '{
  "ConfigRuleName": "s3-bucket-versioning-enabled",
  "Source": {"Owner": "AWS", "SourceIdentifier": "S3_BUCKET_VERSIONING_ENABLED"},
  "Scope": {"TagKey": "scs-lab", "TagValue": "true"}
}'
```

Expected output: none. The rule appears in **Rules** with no results yet.

## Step 3: Create a bucket without versioning

In CloudShell, create a test bucket and tag it (replace the suffix):

```bash
BUCKET=scs-lab-noversion-<your-initials>-1234
aws s3api create-bucket --bucket $BUCKET
aws s3api put-bucket-tagging --bucket $BUCKET --tagging 'TagSet=[{Key=scs-lab,Value=true}]'
aws s3api get-bucket-versioning --bucket $BUCKET
```

Expected output: `create-bucket` returns a `Location`, and `get-bucket-versioning` prints nothing (or `{}`), because versioning has never been turned on.

Wait a few minutes. In **Rules > s3-bucket-versioning-enabled**, under **Resources in scope**, your bucket appears as **Noncompliant**. If it doesn't appear after about 10 minutes, choose **Actions > Re-evaluate**.

CLI check:

```bash
aws configservice get-compliance-details-by-config-rule --config-rule-name s3-bucket-versioning-enabled --query 'EvaluationResults[].[EvaluationResultIdentifier.EvaluationResultQualifier.ResourceId,ComplianceType]' --output table
```

Expected output: a row with your bucket name and `NON_COMPLIANT`.

## Step 4: Create the automation role

The remediation runs as a role that Systems Manager assumes and that can only change bucket versioning:

```bash
cat > trust.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Principal": {"Service": "ssm.amazonaws.com"}, "Action": "sts:AssumeRole"}
  ]
}
EOF

cat > perm.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": ["s3:PutBucketVersioning", "s3:GetBucketVersioning"], "Resource": "arn:aws:s3:::*"}
  ]
}
EOF

aws iam create-role --role-name scs-lab-config-remediation --assume-role-policy-document file://trust.json --query 'Role.Arn' --output text
aws iam put-role-policy --role-name scs-lab-config-remediation --policy-name put-bucket-versioning --policy-document file://perm.json
```

Expected output: the role ARN, such as `arn:aws:iam::111122223333:role/scs-lab-config-remediation`. Copy it.

## Step 5: Add automatic remediation

1. In **Rules**, open **s3-bucket-versioning-enabled** and choose **Actions > Manage remediation**.
2. Remediation method: **Automatic remediation**.
3. Remediation action: **AWS-ConfigureS3BucketVersioning**.
4. Retries: `3`. Seconds: `60`.
5. **Resource ID parameter**: `BucketName`.
6. Parameters: **AutomationAssumeRole** = the role ARN from step 4; **VersioningState** = `Enabled`.
7. Choose **Save changes**.

CLI fallback: save this as `remediation.json` (use your own role ARN) and apply it.

```json
[
  {
    "ConfigRuleName": "s3-bucket-versioning-enabled",
    "TargetType": "SSM_DOCUMENT",
    "TargetId": "AWS-ConfigureS3BucketVersioning",
    "Parameters": {
      "AutomationAssumeRole": {"StaticValue": {"Values": ["arn:aws:iam::111122223333:role/scs-lab-config-remediation"]}},
      "BucketName": {"ResourceValue": {"Value": "RESOURCE_ID"}},
      "VersioningState": {"StaticValue": {"Values": ["Enabled"]}}
    },
    "Automatic": true,
    "MaximumAutomaticAttempts": 3,
    "RetryAttemptSeconds": 60
  }
]
```

```bash
aws configservice put-remediation-configurations --remediation-configurations file://remediation.json
```

## Step 6: Re-evaluate and watch the fix

1. On the rule page, choose **Actions > Re-evaluate**. Automatic remediation runs for non-compliant resources; the **Remediation status** column shows the action's progress. (You can also select the bucket and choose **Remediate** to start it straight away.)
2. Confirm in CloudShell:

```bash
aws s3api get-bucket-versioning --bucket $BUCKET
```

Expected output: `"Status": "Enabled"`.

3. After the change is recorded, choose **Actions > Re-evaluate** again. The bucket moves to **Compliant**.
4. Open **Resources** in the left navigation, search for your bucket name, open it, and choose **Resource timeline**. You see the configuration item for the bucket's creation and a later one showing the versioning change, plus the compliance change.

## Check your work

- The test bucket was **Noncompliant** and, after automatic remediation, is **Compliant** for `s3-bucket-versioning-enabled`.
- The bucket's **Resource timeline** shows the versioning change.

## Clean up

Do these in order. If Config was already set up before this lab, skip items 4 and 5.

1. **Remediation**: `aws configservice delete-remediation-configuration --config-rule-name s3-bucket-versioning-enabled` (or **Actions > Manage remediation > Delete** in the console).
2. **Rule**: `aws configservice delete-config-rule --config-rule-name s3-bucket-versioning-enabled`.
3. **Test bucket** (it is empty, so it can be removed): `aws s3 rb s3://$BUCKET`.
4. **Stop and delete the recorder and delivery channel**:

```bash
aws configservice stop-configuration-recorder --configuration-recorder-name default
aws configservice delete-delivery-channel --delivery-channel-name default
aws configservice delete-configuration-recorder --configuration-recorder-name default
```

Use `aws configservice describe-configuration-recorders` first if your recorder has another name. Config charges per item recorded, so stopping the recorder matters most.

5. **Config delivery bucket**: in the S3 console, select the `config-bucket-...` bucket, choose **Empty**, type the confirmation text, then choose **Delete** for the bucket.
6. **Automation role**:

```bash
aws iam delete-role-policy --role-name scs-lab-config-remediation --policy-name put-bucket-versioning
aws iam delete-role --role-name scs-lab-config-remediation
```

7. Optionally remove the local files: `rm trust.json perm.json remediation.json`.
