# Lab: Detect non-compliant resources with AWS Config rules

## Goal

Record S3 bucket configurations with AWS Config, evaluate them with two managed rules, and watch a bucket move from non-compliant to compliant.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 30 minutes.
- Cost: a few cents. AWS Config charges per configuration item recorded and per rule evaluation, so you record only S3 buckets and delete everything at the end.

## Before you start

- Sign in as your admin identity, Region **us-east-1**.
- If Config is already recording in this Region (for example in an organization), skip step 1 and don't delete the existing recorder at the end.

## Step 1: Turn on recording for S3 buckets only

1. Open **AWS Config**. If you see **Get started**, choose it; otherwise choose **Settings > Edit**.
2. Recording strategy: **Specific resource types**. Add resource type **AWS S3 Bucket** with frequency **Continuous**.
3. Data governance: keep the default retention.
4. IAM role: **Use an existing AWS Config service-linked role** (or create it).
5. Delivery method: **Create a bucket**, keep the suggested name.
6. If the wizard offers rules, skip them. Choose **Confirm**.

## Step 2: Add two managed rules

1. Choose **Rules > Add rule > Add AWS managed rule**.
2. Search for `s3-bucket-versioning-enabled`, select it, choose **Next**, keep the defaults, choose **Next** and **Save**.
3. Repeat for `s3-bucket-server-side-encryption-enabled`.

## Step 3: Create two buckets

In CloudShell:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3api create-bucket --bucket sap-config-good-$ACCOUNT
aws s3api put-bucket-versioning --bucket sap-config-good-$ACCOUNT \
  --versioning-configuration Status=Enabled
aws s3api create-bucket --bucket sap-config-bad-$ACCOUNT
```

New buckets are encrypted with SSE-S3 by default, so the encryption rule should pass for both. Only the versioning rule should fail, for the `bad` bucket.

## Step 4: Read the results

1. Wait two or three minutes, then open **Rules > s3-bucket-versioning-enabled**. If the buckets don't appear yet, choose **Actions > Re-evaluate**.
2. Under **Resources in scope**, `sap-config-bad-...` shows **Noncompliant** and `sap-config-good-...` shows **Compliant**.
3. Choose the non-compliant bucket, then **Resource timeline**. You see the configuration item recorded when the bucket was created, including `"status"` for versioning.

## Step 5: Fix it and re-evaluate

```bash
aws s3api put-bucket-versioning --bucket sap-config-bad-$ACCOUNT \
  --versioning-configuration Status=Enabled
```

Back in the rule, choose **Actions > Re-evaluate** and refresh after a minute or two. The bucket becomes **Compliant**, and its timeline shows a new configuration change.

## Check your work

- Both rules list your buckets; the versioning rule showed the `bad` bucket as non-compliant first, then compliant.
- The resource timeline shows the versioning change.

## Clean up

1. In **Rules**, select each of the two rules and choose **Actions > Delete rule**.
2. Stop and delete the recorder and delivery channel (only if you created them in this lab):

```bash
aws configservice stop-configuration-recorder --configuration-recorder-name default
aws configservice delete-delivery-channel --delivery-channel-name default
aws configservice delete-configuration-recorder --configuration-recorder-name default
```

If your recorder has another name, find it with `aws configservice describe-configuration-recorders`.

3. Delete the buckets. Versioned buckets keep old versions, so empty them in the console (**S3 > bucket > Empty**) or with `--force`, then delete them, including the Config delivery bucket:

```bash
aws s3 rb s3://sap-config-good-$ACCOUNT --force
aws s3 rb s3://sap-config-bad-$ACCOUNT --force
```

Delete the `config-bucket-...` delivery bucket from the S3 console with **Empty** then **Delete**.
