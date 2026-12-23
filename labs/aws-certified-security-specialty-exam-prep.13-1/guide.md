# Lab: Control a KMS key with a key policy and use envelope encryption

**Goal:** create a customer managed AWS KMS key whose key policy separates a key administrator (you) from a key user (an application role), use it for direct and envelope encryption, prove that encryption context is enforced, and find every key use in CloudTrail.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) us-east-1. About 20 minutes. A customer managed key has a monthly charge, prorated by the hour, plus a charge per request; a key that exists for a few days before deletion costs a few cents at most. Check the current AWS KMS pricing page. IAM roles and CloudTrail Event history are free.

**Before you start:**

- Sign in as your admin identity (the IAM Identity Center user or IAM admin user from the first lab), not the root user.
- Check the Region selector in the top bar shows **US East (N. Virginia)**.
- Open **AWS CloudShell** from the icon in the top bar.

## Step 1: Create the application role

The key user will be a role, `scs-lab-app`, that your own account can assume. It needs no IAM policies: the key policy will give it access directly.

1. In CloudShell, save your account ID and create the role:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
cat > trust.json <<JSON
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"AWS": "arn:aws:iam::${ACCOUNT}:root"},
    "Action": "sts:AssumeRole"
  }]
}
JSON
aws iam create-role --role-name scs-lab-app --assume-role-policy-document file://trust.json
```

You should see JSON describing the role, with an `Arn` ending in `role/scs-lab-app`.

## Step 2: Create the key in the console

1. Open **Key Management Service (KMS) > Customer managed keys > Create key**.
2. **Configure key**: Key type **Symmetric**; Key usage **Encrypt and decrypt**. Under **Advanced options**, leave Key material origin **KMS** and Regionality **Single-Region key**. Choose **Next**.
3. **Add labels**: Alias `scs-lab` (the console adds the `alias/` prefix). Description `SCS lab key`. Choose **Next**.
4. **Define key administrative permissions**: tick your admin identity (your IAM user, or the `AWSReservedSSO_...` role if you sign in through IAM Identity Center). Leave **Allow key administrators to delete this key** ticked. Choose **Next**.
5. **Define key usage permissions**: tick **scs-lab-app**. Leave **Other AWS accounts** empty. Choose **Next**.
6. **Review**: scroll to the **Key policy** and read it. You should see four statements: one that enables IAM policies for the account (`arn:aws:iam::<account>:root` with `kms:*`), one for key administrators (actions such as `kms:Create*`, `kms:Put*`, `kms:ScheduleKeyDeletion`, but not `kms:Encrypt`), one for key users (`kms:Encrypt`, `kms:Decrypt`, `kms:ReEncrypt*`, `kms:GenerateDataKey*`, `kms:DescribeKey`) and one that lets key users create grants for AWS services.
7. Choose **Finish**. The key appears with status **Enabled**.

CLI fallback: `aws kms create-key --description "SCS lab key"` followed by `aws kms create-alias --alias-name alias/scs-lab --target-key-id <key-id>` creates the key with the default key policy only; add the key user statement with `aws kms put-key-policy` if you go this way.

## Step 3: Encrypt and decrypt directly

1. In CloudShell, encrypt a short file. The CLI returns base64 text, so decode it into a binary file:

```bash
echo "card batch 2026-12" > secret.txt
aws kms encrypt --key-id alias/scs-lab --plaintext fileb://secret.txt \
  --query CiphertextBlob --output text | base64 -d > secret.enc
```

2. Decrypt it. You don't name the key: for symmetric keys the ciphertext records which key was used.

```bash
aws kms decrypt --ciphertext-blob fileb://secret.enc \
  --query Plaintext --output text | base64 -d
```

You should see `card batch 2026-12`.

## Step 4: Generate a data key (envelope encryption)

```bash
aws kms generate-data-key --key-id alias/scs-lab --key-spec AES_256
```

The output has three fields:

- `CiphertextBlob`: the data key encrypted under your KMS key. This is what you would store next to your data.
- `Plaintext`: the same data key in plain form (base64). You would use it to encrypt data in memory and then discard it.
- `KeyId`: the ARN of the KMS key that wrapped it.

Run the command twice: you get a different data key each time.

## Step 5: Enforce an encryption context

1. Encrypt with the context `app=scs`:

```bash
aws kms encrypt --key-id alias/scs-lab --plaintext fileb://secret.txt \
  --encryption-context app=scs --query CiphertextBlob --output text | base64 -d > ctx.enc
```

2. Decrypt without the context:

```bash
aws kms decrypt --ciphertext-blob fileb://ctx.enc
```

It fails with `An error occurred (InvalidCiphertextException) when calling the Decrypt operation`.

3. Decrypt with the same context:

```bash
aws kms decrypt --ciphertext-blob fileb://ctx.enc --encryption-context app=scs \
  --query Plaintext --output text | base64 -d
```

It works. The context is not secret, but it must match exactly.

## Step 6: Act as the application role

1. Assume `scs-lab-app` and export its temporary credentials:

```bash
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::${ACCOUNT}:role/scs-lab-app \
  --role-session-name kms-lab --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo "$CREDS" | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo "$CREDS" | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo "$CREDS" | jq -r .SessionToken)
aws sts get-caller-identity --query Arn --output text
```

You should see an ARN like `arn:aws:sts::<account>:assumed-role/scs-lab-app/kms-lab`.

2. Encrypt as the role (this works, because the key policy names it as a key user):

```bash
aws kms encrypt --key-id alias/scs-lab --plaintext fileb://secret.txt --query KeyId --output text
```

3. Try to schedule the key for deletion:

```bash
KEY_ARN=$(aws kms describe-key --key-id alias/scs-lab --query KeyMetadata.Arn --output text)
aws kms schedule-key-deletion --key-id "$KEY_ARN" --pending-window-in-days 7
```

It fails with `AccessDeniedException`: the role is a key user, not a key administrator.

4. Return to your admin identity:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
```

## Step 7: Find the key use in CloudTrail

1. Wait about five minutes, then open **CloudTrail > Event history**.
2. Set the filter **Event source** to `kms.amazonaws.com`.
3. Find the **Encrypt**, **Decrypt** and **GenerateDataKey** events. Open a Decrypt event from step 5 and look at `requestParameters`: the `encryptionContext` shows `app: scs`.
4. Find the **ScheduleKeyDeletion** event from step 6. Its `errorCode` is `AccessDenied` and its `userIdentity` is the `scs-lab-app` session.

## Check your work

- Encrypt and decrypt worked in step 3, and generate-data-key returned `Plaintext` and `CiphertextBlob`.
- Decrypt without the `app=scs` encryption context failed with `InvalidCiphertextException`, and worked with it.
- The `scs-lab-app` role could encrypt but was refused `kms:ScheduleKeyDeletion` (key administration).
- CloudTrail Event history shows the Encrypt and Decrypt events.

## Clean up

Run these as your admin identity (check `aws sts get-caller-identity` shows your admin, not the role):

```bash
KEY_ID=$(aws kms describe-key --key-id alias/scs-lab --query KeyMetadata.KeyId --output text)
aws kms delete-alias --alias-name alias/scs-lab
aws kms schedule-key-deletion --key-id "$KEY_ID" --pending-window-in-days 7
aws iam delete-role --role-name scs-lab-app
rm -f trust.json secret.txt secret.enc ctx.enc
```

The key shows **Pending deletion** with a date 7 days away, the minimum waiting period. Until then you can still cancel with `aws kms cancel-key-deletion`; after that, anything encrypted with it can't be decrypted.
