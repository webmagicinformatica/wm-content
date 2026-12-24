# Lab: Encrypt with an AWS KMS key and keep a password in Secrets Manager

**Goal**: create your own AWS KMS key, use it as the default encryption key of an S3 bucket and of a Secrets Manager secret, read the secret from CloudShell, and find the KMS and Secrets Manager calls in CloudTrail.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 30 minutes. A customer managed KMS key has a small monthly fee, prorated by the hour, and a Secrets Manager secret also has a small monthly fee. Both deletions have a waiting period of at least 7 days, but neither a key scheduled for deletion nor a secret marked for deletion is charged during it, so this lab costs a few cents if you clean up the same day (check the current AWS KMS and AWS Secrets Manager pricing pages). Requests are charged too, but this lab makes only a few.

**Before you start**

- Pick a Region near you and create everything in it. A KMS key belongs to one Region.
- Sign in as your admin user. You will add it as a user of the key.

## Create the key and read its policy

1. Open the **Key Management Service** console and choose **Customer managed keys > Create key**.
2. Key type **Symmetric**, Key usage **Encrypt and decrypt**. Under **Advanced options** keep Key material origin **KMS** and **Single-Region key**. Choose **Next**.
3. Alias: `lab-key`. Description: `Lab key for S3 and Secrets Manager`. Choose **Next**.
4. **Key administrators**: tick your admin user or role. Choose **Next**.
5. **Key users**: tick the same user or role. Choose **Next**.
6. Read the key policy preview, then choose **Finish**.
7. Open `lab-key` and its **Key policy** tab (choose **Switch to policy view**). Read the statements:
   - **Enable IAM User Permissions**: the account root principal (`arn:aws:iam::<account-id>:root`) gets `kms:*`. This lets IAM policies in your account grant access to the key; without it, only the key policy could.
   - **Allow access for Key Administrators**: manage the key, but not use it to encrypt or decrypt.
   - **Allow use of the key**: `kms:Encrypt`, `kms:Decrypt`, `kms:GenerateDataKey*` and others for your key user.
   - **Allow attachment of persistent resources**: grants, which AWS services such as Secrets Manager use on your behalf.

## Encrypt an S3 bucket with the key

8. Open **S3 > Buckets > Create bucket**. Bucket type **General purpose**, Bucket name `lab-kms-` followed by a few random letters and digits (names are global).
9. Under **Default encryption**:
   - Encryption type: **Server-side encryption with AWS Key Management Service keys (SSE-KMS)**
   - AWS KMS key: **Choose from your AWS KMS keys**, then `lab-key`
   - Bucket Key: **Disable**. A bucket key cuts KMS requests and cost in real use; it is off here so that each download makes its own `Decrypt` call for you to find.
10. Leave the rest and choose **Create bucket**.
11. Open the bucket, choose **Upload > Add files**, pick any small text file and choose **Upload**.
12. Open the object and its **Properties** tab. Under **Server-side encryption settings** you see **SSE-KMS** and the ARN of your key.
13. Choose **Open** (or **Download**). S3 asks KMS to decrypt the object's data key before it returns the file.

## Store a secret encrypted with the key

14. Open **Secrets Manager > Store a new secret**.
15. Secret type: **Other type of secret**. Under **Key/value pairs** add:
    - `username`: `appuser`
    - `password`: `Lab-Pass-2026-change-me`
    - `engine`: `postgres`
    - `host`: `db.example.com`
16. Encryption key: `lab-key`. Choose **Next**.
17. Secret name: `lab/app/db`. Choose **Next**. Leave rotation off and choose **Next**, then **Store**.

## Read the secret from CloudShell

18. Open CloudShell and run:

```bash
aws secretsmanager get-secret-value --secret-id lab/app/db --query SecretString --output text
```

It prints the JSON with all four keys. Secrets Manager decrypted it with `lab-key`, which works because you are a key user.

19. Take only the password, the way a script would:

```bash
aws secretsmanager get-secret-value --secret-id lab/app/db --query SecretString --output text | jq -r .password
```

It prints `Lab-Pass-2026-change-me`. In a real script you would put this in a variable, never print it or write it to a file.

## Find the calls in CloudTrail

20. Open **CloudTrail > Event history** in the same Region. Events take about five minutes to appear.
21. Lookup attribute **Event name**, value `GetSecretValue`. Open the event: event source `secretsmanager.amazonaws.com`, your user name, the time, and the secret's ARN in `requestParameters`. The secret value itself is never logged.
22. Change the event name to `Decrypt`. You see two kinds of event from `kms.amazonaws.com`: one made by Secrets Manager for your secret (its event record mentions the secret ARN in the encryption context), and one made by S3 for your object download (the encryption context names the bucket and object). Both show the ARN of `lab-key` under resources.

From CloudShell:

```bash
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=Decrypt --max-results 5 --query "Events[].[EventTime,Username,EventSource]" --output table
```

## Check your work

- The object's properties show SSE-KMS with your key.
- CloudShell printed the secret and the password parsed with `jq`.
- CloudTrail shows `GetSecretValue` and `Decrypt` events that use `lab-key`.

## Clean up

This is the only lab that uses these resources. Delete the secret and the bucket first, then the key they depend on.

1. In **Secrets Manager**, open `lab/app/db`, choose **Actions > Delete secret**, set the waiting period to `7` days and choose **Schedule deletion**. Or run:

```bash
aws secretsmanager delete-secret --secret-id lab/app/db --recovery-window-in-days 7
```

2. In **S3**, select your `lab-kms-` bucket, choose **Empty**, type `permanently delete` and confirm. Then choose **Delete**, type the bucket name and confirm.
3. In **KMS > Customer managed keys**, select `lab-key`, choose **Key actions > Schedule key deletion**, set the waiting period to `7` days, tick the confirmation box and choose **Schedule deletion**. The key's status becomes **Pending deletion**, and it can no longer encrypt or decrypt. The monthly fee stops as soon as the deletion is scheduled; if you cancel the deletion, the key is charged as if it had never been scheduled.
