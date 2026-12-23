# Lab: Remediate an S3 setting automatically with AWS Config and alert with EventBridge

**Goal:** Detect S3 buckets without versioning with an AWS Config managed rule, fix them automatically with a Systems Manager Automation runbook, and send an email through Amazon EventBridge and Amazon SNS whenever the rule's compliance changes.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Cents: AWS Config charges per configuration item recorded and per rule evaluation, and recording only S3 buckets keeps this small. Check the current AWS Config pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Pick a suffix such as `ab-4821`.
- Open **AWS Config**. If recording is already on and includes S3 buckets, skip Step 1 and keep your settings.

## Step 1: Record S3 buckets

1. Open **AWS Config > Settings** (or **Get started** if Config has never been set up) and choose **Edit** under recorder settings.
2. Recording strategy **Specific resource types**, resource type `AWS::S3::Bucket`, frequency **Continuous**.
3. IAM role: **Use an existing AWS Config service-linked role** (it is created if missing).
4. Delivery method: **Create a bucket**, name `config-delivery-<suffix>`.
5. Skip adding rules in the wizard, then **Confirm**.

Write down whether you turned recording on now; clean-up depends on it.

## Step 2: Add the managed rule

1. **AWS Config > Rules > Add rule**, **Add AWS managed rule**.
2. Search for and select `s3-bucket-versioning-enabled`. **Next**.
3. Keep the defaults (scope: S3 buckets, triggered on configuration changes). **Next**, **Save**.

Existing buckets in your account are evaluated within a few minutes.

## Step 3: Create the remediation role

In **CloudShell**:

```bash
aws iam create-role --role-name dop-remediation --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ssm.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
aws iam put-role-policy --role-name dop-remediation --policy-name s3-versioning --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["s3:PutBucketVersioning","s3:GetBucketVersioning"],"Resource":"*"}]}'
aws iam get-role --role-name dop-remediation --query Role.Arn --output text
```

Copy the role ARN. Systems Manager Automation assumes this role to run the fix, so the rule never needs broader permissions.

## Step 4: Attach automatic remediation

1. Open the rule `s3-bucket-versioning-enabled`, choose **Actions > Manage remediation**.
2. Select remediation method **Automatic remediation**.
3. Remediation action: `AWS-ConfigureS3BucketVersioning`.
4. Retries: `5` within `60` seconds (defaults are fine).
5. Resource ID parameter: `BucketName`.
6. Parameters: `VersioningState` = `Enabled`, `AutomationAssumeRole` = the role ARN you copied.
7. **Save changes**.

Config now starts the runbook for every bucket the rule marks NON_COMPLIANT, passing the bucket name as `BucketName`.

Warning: this also turns on versioning for any existing non-compliant bucket in this Region. If you have buckets that must stay unversioned, use manual remediation instead and run it only on the test bucket.

## Step 5: Alert on compliance changes

1. **SNS > Topics > Create topic**: Standard, name `dop-config-alerts`. Add an **Email** subscription and confirm it.
2. **EventBridge > Rules > Create rule**: name `dop-config-compliance`, event bus **default**, **Rule with an event pattern**. **Next**.
3. Event source **AWS events or EventBridge partner events**, Creation method **Custom pattern (JSON editor)**:

```json
{
  "source": ["aws.config"],
  "detail-type": ["Config Rules Compliance Change"],
  "detail": {
    "configRuleName": ["s3-bucket-versioning-enabled"]
  }
}
```

4. **Next**. Target **AWS service > SNS topic > dop-config-alerts**. **Next** through to **Create rule**.

The console adds a statement to the topic's access policy so EventBridge can publish to it.

## Step 6: Create a non-compliant bucket and watch

```bash
aws s3 mb s3://dop-noversion-ab-4821   # use your suffix
aws s3api get-bucket-versioning --bucket dop-noversion-ab-4821
```

The second command prints nothing: versioning has never been enabled.

1. In **AWS Config > Rules > s3-bucket-versioning-enabled**, watch **Resources in scope**. Within a few minutes the new bucket appears as **Noncompliant**.
2. An email arrives with the event JSON, including `"complianceType": "NON_COMPLIANT"`.
3. The remediation starts. Its **Remediation status** shows the action executed; **Systems Manager > Automation** lists an `AWS-ConfigureS3BucketVersioning` execution with status **Success**.
4. Run `aws s3api get-bucket-versioning --bucket dop-noversion-ab-4821` again: `"Status": "Enabled"`.
5. Config re-evaluates the bucket after the change. It turns **Compliant**, and a second email reports `COMPLIANT`.

## Check your work

- The test bucket went from **Noncompliant** to **Compliant** without you changing it by hand.
- You received an email for the compliance change.

## Clean up

1. On the rule, **Actions > Manage remediation**, remove the remediation action, then **Actions > Delete rule**.
2. Delete the EventBridge rule `dop-config-compliance` and the SNS topic `dop-config-alerts`.
3. Delete the role:

```bash
aws iam delete-role-policy --role-name dop-remediation --policy-name s3-versioning
aws iam delete-role --role-name dop-remediation
aws s3 rb s3://dop-noversion-ab-4821 --force
```

The test bucket is versioned now but holds no objects, so `rb --force` removes it.

4. If you turned recording on for this lab: **AWS Config > Settings > Edit**, stop recording (or run `aws configservice stop-configuration-recorder --configuration-recorder-name default`). To remove Config completely, also delete the delivery channel and recorder (`aws configservice delete-delivery-channel --delivery-channel-name default`, then `aws configservice delete-configuration-recorder --configuration-recorder-name default`), and empty and delete `config-delivery-<suffix>`. The remediation has probably turned on versioning for that bucket too, so use the console's **Empty** button, which removes every object version; `aws s3 rb --force` does not.
