# Lab: Encryption by default, a customer managed KMS key and an encrypted secret

## Goal

Create your own KMS key, make it the default for new EBS volumes and an S3 bucket, store a secret in Secrets Manager, and find the KMS calls in CloudTrail.

## Where and cost

- Your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**.
- About 25 minutes.
- Cost: a customer managed KMS key, a 1 GiB gp3 volume and a secret are each billed (per month, prorated by the hour or day). Deleted within the hour, this costs a few cents. Check the current pricing pages for AWS KMS, Amazon EBS and AWS Secrets Manager.

## Step 1: Create the KMS key

1. Open the **Key Management Service (KMS)** console and choose **Customer managed keys > Create key**.
2. **Key type**: **Symmetric**. **Key usage**: **Encrypt and decrypt**. Choose **Next**.
3. **Alias**: `lab-data`. Choose **Next**.
4. **Key administrators**: tick your admin user or role. Choose **Next**.
5. **Key users**: tick your admin user or role. Choose **Next**, review the generated key policy, then **Finish**.
6. Open the key, choose the **Key rotation** tab, in **Automatic key rotation** choose **Edit**, set **Key rotation** to **Enable**, keep the default rotation period (365 days) and choose **Save**.

CLI fallback (CloudShell):

```bash
KEY_ID=$(aws kms create-key --description "lab data key" --query KeyMetadata.KeyId --output text)
aws kms create-alias --alias-name alias/lab-data --target-key-id $KEY_ID
aws kms enable-key-rotation --key-id $KEY_ID
aws kms get-key-rotation-status --key-id $KEY_ID
```

## Step 2: EBS encryption by default

1. Open the **EC2** console. In the navigation pane, choose **Settings**, then the **Data protection and security** tab.
2. Under **EBS encryption**, choose **Manage**. Tick **Enable**, set **Default encryption key** to `alias/lab-data`, and choose **Update EBS encryption**.
3. Choose **Elastic Block Store > Volumes > Create volume**. **Volume type**: **gp3**. **Size**: `1`. **Availability Zone**: `us-east-1a`. Notice that **Encrypt this volume** is already ticked and cannot be cleared, and the key shows `alias/lab-data`. Choose **Create volume**.
4. Select the new volume and check, on the **Details** tab, that **Encryption** is **Encrypted** and **KMS key alias** is `alias/lab-data`.

CLI fallback:

```bash
aws ec2 enable-ebs-encryption-by-default
aws ec2 modify-ebs-default-kms-key-id --kms-key-id alias/lab-data
VOL=$(aws ec2 create-volume --volume-type gp3 --size 1 --availability-zone us-east-1a \
  --query VolumeId --output text)
aws ec2 describe-volumes --volume-ids $VOL --query 'Volumes[0].[Encrypted,KmsKeyId]'
```

Encryption by default is a setting per Region. It applies to new volumes only, never to existing ones.

## Step 3: An S3 bucket with SSE-KMS and a Bucket Key

1. Open the **S3** console and choose **Create bucket**. **Bucket name**: `lab-data-<your-account-id>` (bucket names are global, so make it unique). Keep **Block all public access** ticked.
2. Under **Default encryption**, choose **Server-side encryption with AWS Key Management Service keys (SSE-KMS)**, then **Choose from your AWS KMS keys** and select `alias/lab-data`. Set **Bucket Key** to **Enable**. Choose **Create bucket**.
3. Open the bucket, choose **Upload > Add files**, pick any small text file and choose **Upload**.
4. Open the object and look at **Server-side encryption settings**: it shows **SSE-KMS**, the key ARN of `lab-data`, and **Bucket Key: Enabled**.

CLI fallback:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=lab-data-$ACCOUNT
aws s3api create-bucket --bucket $BUCKET
aws s3api put-bucket-encryption --bucket $BUCKET --server-side-encryption-configuration \
  '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"aws:kms","KMSMasterKeyID":"alias/lab-data"},"BucketKeyEnabled":true}]}'
echo "hello" > hello.txt && aws s3 cp hello.txt s3://$BUCKET/
aws s3api head-object --bucket $BUCKET --key hello.txt \
  --query '[ServerSideEncryption,SSEKMSKeyId,BucketKeyEnabled]'
```

## Step 4: Store and read a secret

1. Open the **Secrets Manager** console and choose **Store a new secret**.
2. **Secret type**: **Other type of secret**. Add two key/value pairs: `username` = `labuser` and `password` = a made-up value. **Encryption key**: `alias/lab-data`. Choose **Next**.
3. **Secret name**: `lab/app`. Choose **Next**. On **Configure rotation**, leave rotation off (rotating a database secret needs a database and a rotation function; you would turn it on here with a schedule). Choose **Next**, then **Store**.
4. In CloudShell, read it back:

```bash
aws secretsmanager get-secret-value --secret-id lab/app --query SecretString --output text
```

CLI fallback for creating it:

```bash
aws secretsmanager create-secret --name lab/app --kms-key-id alias/lab-data \
  --secret-string '{"username":"labuser","password":"use-a-made-up-value"}'
```

## Step 5: Find the KMS calls in CloudTrail

1. Open the **CloudTrail** console and choose **Event history**.
2. Under **Lookup attributes**, choose **Event source** and enter `kms.amazonaws.com`.
3. Look for **GenerateDataKey** (from S3 and Secrets Manager when they encrypted data) and **Decrypt** (when you read the secret). Open one and find your key's ARN under **Resources referenced**, and the calling service in `userAgent` or `invokedBy`. Events can take a few minutes to appear.

CLI fallback:

```bash
aws cloudtrail lookup-events --max-results 20 \
  --lookup-attributes AttributeKey=EventSource,AttributeValue=kms.amazonaws.com \
  --query 'Events[].[EventTime,EventName,Username]' --output table
```

## Check your work

- The new volume shows **Encrypted** with `alias/lab-data`.
- The uploaded object shows **SSE-KMS** with the `lab-data` key and Bucket Key enabled.
- `get-secret-value` prints the username and password you stored.
- CloudTrail Event history shows **GenerateDataKey** or **Decrypt** events that reference your key.

## Clean up

Nothing here is needed by the next lab.

1. **EC2 > Volumes**: select the 1 GiB volume, choose **Actions > Delete volume**.
2. **S3**: select the bucket, choose **Empty**, confirm, then **Delete** it.
3. **Secrets Manager**: open `lab/app`, choose **Actions > Delete secret**. The console needs a waiting period of 7 to 30 days; to delete it now, use the CLI below.
4. **EC2 > Settings > Data protection and security > EBS encryption > Manage**: clear **Enable** if you prefer encryption by default off. If you keep it on, set the default key back to the AWS managed key `alias/aws/ebs` first, because the next step disables your key.
5. **KMS**: select `lab-data`, choose **Key actions > Schedule key deletion**, set the waiting period to **7** days and confirm. The key is no longer usable from now on, and there is no charge while it is pending deletion.

Or with the CLI (set `VOL` and `BUCKET` first if you used the console):

```bash
aws ec2 delete-volume --volume-id $VOL
aws s3 rb s3://$BUCKET --force
aws secretsmanager delete-secret --secret-id lab/app --force-delete-without-recovery
aws ec2 reset-ebs-default-kms-key-id
aws ec2 disable-ebs-encryption-by-default
aws kms schedule-key-deletion --key-id alias/lab-data --pending-window-in-days 7
```
