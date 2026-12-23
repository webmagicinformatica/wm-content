# Lab: Encrypt an S3 bucket with your own KMS key and read a secret from Secrets Manager

**Goal:** create your own customer managed KMS key, use it as the default encryption for an S3 bucket, force TLS with a bucket policy, and store and read a database secret in AWS Secrets Manager.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 20 minutes. Cost: a few cents. A customer managed KMS key and a secret are both charged monthly but prorated by the hour, so delete them at the end as described in **Clean up**.

**Before you start:** sign in as your admin identity (not the root user), switch the console to **US East (N. Virginia) us-east-1**, and open AWS CloudShell from the console toolbar. Pick a unique bucket name such as `saa-lab-enc-<your-initials>-<random-number>`; this guide calls it `BUCKET`.

## Part 1: Create a customer managed KMS key

1. Open the **Key Management Service (KMS)** console and choose **Customer managed keys > Create key**.
2. **Key type:** **Symmetric**. **Key usage:** **Encrypt and decrypt**. Leave **Advanced options** as they are and choose **Next**.
3. **Alias:** `saa-lab-key`. **Description:** `SAA lab key`. Choose **Next**.
4. **Key administrators:** tick the IAM user or role you are signed in as. Choose **Next**.
5. **Key users:** tick the same identity, so it may encrypt and decrypt with the key. Choose **Next**.
6. Review the key policy preview and choose **Finish**. The key appears with **Status** **Enabled**. Open it and copy its **ARN**: you will compare it with the object's metadata later.

CLI fallback (CloudShell):

```bash
KEY_ID=$(aws kms create-key --description "SAA lab key" --query KeyMetadata.KeyId --output text)
aws kms create-alias --alias-name alias/saa-lab-key --target-key-id "$KEY_ID"
```

With the CLI, the default key policy lets IAM policies in your account control use of the key, so your admin identity can use it.

## Part 2: Create a bucket encrypted with SSE-KMS

7. Open the **S3** console and choose **Create bucket**.
8. **Bucket type:** **General purpose**. **Bucket name:** your `BUCKET` name. Leave **Block all public access** turned on.
9. Under **Default encryption**: **Encryption type:** **Server-side encryption with AWS Key Management Service keys (SSE-KMS)**. **AWS KMS key:** **Choose from your AWS KMS keys**, then `saa-lab-key`. **Bucket Key:** **Enable**.
10. Choose **Create bucket**.

## Part 3: Upload a file and check its encryption

11. In CloudShell, create and upload a small file:

```bash
BUCKET=saa-lab-enc-xx-12345   # replace with your bucket name
echo "hello from the encryption lab" > hello.txt
aws s3 cp hello.txt s3://$BUCKET/hello.txt
```

12. In the S3 console, open the bucket, choose `hello.txt` and look at **Properties > Server-side encryption settings**. It shows **SSE-KMS** and your key's ARN, and **Bucket Key** **Enabled**.
13. In CloudShell, check the same thing from the API:

```bash
aws s3api head-object --bucket $BUCKET --key hello.txt
```

The output includes `"ServerSideEncryption": "aws:kms"`, an `"SSEKMSKeyId"` equal to your key's ARN, and `"BucketKeyEnabled": true`.

## Part 4: Deny requests that are not made over TLS

14. In the S3 console, open the bucket's **Permissions** tab. Under **Bucket policy** choose **Edit**.
15. Paste this policy, replacing both `BUCKET` placeholders with your bucket name, and choose **Save changes**:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::BUCKET", "arn:aws:s3:::BUCKET/*"],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

16. Test it. A normal CLI call uses HTTPS and still works:

```bash
aws s3 ls s3://$BUCKET
```

You see `hello.txt`. Now force plain HTTP with an explicit endpoint:

```bash
aws s3 ls s3://$BUCKET --endpoint-url http://s3.us-east-1.amazonaws.com
```

This time the command fails with `An error occurred (AccessDenied)`, because the request did not use TLS.

## Part 5: Store and read a secret

17. Open the **Secrets Manager** console and choose **Store a new secret**.
18. **Secret type:** **Other type of secret**. Under **Key/value pairs**, add `username` with value `labuser`, choose **Add row**, and add `password` with a made-up value such as `Example-Pass-123`.
19. **Encryption key:** leave `aws/secretsmanager`, or choose `saa-lab-key` to use your own key. Choose **Next**.
20. **Secret name:** `saa-lab/db`. Choose **Next**. On **Configure rotation**, leave **Automatic rotation** off. Choose **Next**, then **Store**.
21. In CloudShell, read the secret as an application would:

```bash
aws secretsmanager get-secret-value --secret-id saa-lab/db --query SecretString --output text
```

The output is the JSON you stored: `{"username":"labuser","password":"Example-Pass-123"}`.

CLI fallback for steps 17 to 20:

```bash
aws secretsmanager create-secret --name saa-lab/db \
  --secret-string '{"username":"labuser","password":"Example-Pass-123"}'
```

## Check your work

- `head-object` shows `"ServerSideEncryption": "aws:kms"` with your key's ARN.
- The bucket policy denies non-TLS requests: the `http://` command returns `AccessDenied` while the normal command works.
- `get-secret-value` returns the JSON you stored.

## Clean up

No later lab in this section needs these resources, so remove them all:

```bash
aws secretsmanager delete-secret --secret-id saa-lab/db --force-delete-without-recovery
aws s3 rm s3://$BUCKET --recursive
aws s3 rb s3://$BUCKET
aws kms schedule-key-deletion --key-id alias/saa-lab-key --pending-window-in-days 7
```

The first command deletes the secret at once. The next two empty and delete the bucket. The last one schedules the key for deletion after the minimum 7-day waiting period; its status shows **Pending deletion**. In the console you can do the same from **Customer managed keys > Key actions > Schedule key deletion**, with a **Waiting period** of `7` days.
