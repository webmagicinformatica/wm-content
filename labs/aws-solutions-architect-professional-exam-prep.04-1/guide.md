# Lab: Customer managed keys, automatic rotation and SSE-KMS

## Goal

Create a customer managed key, rotate it automatically, use it as a bucket's default encryption, and see the KMS call in CloudTrail.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 25 minutes.
- Cost: a customer managed key costs about US$1 a month, prorated by the hour, until it is deleted. A few requests cost a fraction of a cent.

## Before you start

Sign in as your admin identity in **us-east-1**.

## Step 1: Create the key

1. Open **Key Management Service (KMS) > Customer managed keys > Create key**.
2. Key type: **Symmetric**. Key usage: **Encrypt and decrypt**. Choose **Next**.
3. Alias: `sap-data-key`. Choose **Next**.
4. Key administrators: select your admin role or user. Keep **Allow key administrators to delete this key** selected. Choose **Next**.
5. Key users: select the same admin role or user. Choose **Next**.
6. Review the key policy. The first statement gives the account root access, which lets IAM policies work with this key. Choose **Finish**.

## Step 2: Turn on automatic rotation

1. Open the key and the **Key rotation** tab. Choose **Edit**.
2. Select **Automatically rotate this KMS key every year**, set the rotation period to `365` days, and choose **Save**.
3. Read the **Next rotation date**.

In CloudShell you can check the same setting:

```bash
aws kms get-key-rotation-status --key-id alias/sap-data-key
```

The output shows `"KeyRotationEnabled": true` and `"RotationPeriodInDays": 365`.

## Step 3: Create a bucket that uses the key

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
KEY_ARN=$(aws kms describe-key --key-id alias/sap-data-key --query KeyMetadata.Arn --output text)
aws s3api create-bucket --bucket sap-kms-$ACCOUNT
aws s3api put-bucket-encryption --bucket sap-kms-$ACCOUNT \
  --server-side-encryption-configuration "{\"Rules\":[{\"ApplyServerSideEncryptionByDefault\":{\"SSEAlgorithm\":\"aws:kms\",\"KMSMasterKeyID\":\"$KEY_ARN\"},\"BucketKeyEnabled\":true}]}"
```

In the console, the bucket's **Properties > Default encryption** now shows **SSE-KMS** with your key and **Bucket Key: Enabled**. A Bucket Key reduces calls to KMS, and so their cost.

## Step 4: Upload and inspect

```bash
echo "secret report" > report.txt
aws s3 cp report.txt s3://sap-kms-$ACCOUNT/
aws s3api head-object --bucket sap-kms-$ACCOUNT --key report.txt
```

The output shows `"ServerSideEncryption": "aws:kms"`, `"SSEKMSKeyId"` with your key's ARN, and `"BucketKeyEnabled": true`.

## Step 5: Find the KMS call in CloudTrail

1. Open **CloudTrail > Event history**.
2. Filter by **Event source** = `kms.amazonaws.com`.
3. Find a `GenerateDataKey` event from a few minutes ago, made by `s3.amazonaws.com` on your behalf. Open it and find your key's ARN under **Resources referenced**.

Events can take up to about five minutes to appear.

## Check your work

- `head-object` shows `SSEKMSKeyId` of `sap-data-key`.
- Rotation is enabled with a 365-day period.
- CloudTrail shows the KMS call for your upload.

## Clean up

```bash
aws s3 rb s3://sap-kms-$ACCOUNT --force
KEY_ID=$(aws kms describe-key --key-id alias/sap-data-key --query KeyMetadata.KeyId --output text)
aws kms schedule-key-deletion --key-id $KEY_ID --pending-window-in-days 7
```

The key enters **Pending deletion** for 7 days, the minimum waiting period, and is then deleted. You are not charged for the key after you schedule deletion.
