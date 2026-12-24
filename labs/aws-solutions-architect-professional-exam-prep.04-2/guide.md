# Lab: Envelope encryption with an encryption context, a grant and a multi-Region key

## Goal

Encrypt a file with a data key from AWS KMS, bind it to an **encryption context**, give a role a narrow **grant** that only works for that context, and decrypt the same ciphertext in a second Region with a **multi-Region replica key**.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1, plus one call in us-west-2.
- About 30 minutes.
- Cost: under US$0.01. Each KMS key costs US$1 a month, charged by the hour, and you create two (a primary and a replica) for about an hour. Keys scheduled for deletion are not charged. The few dozen requests fall in the KMS free request allowance.

## Before you start

- Watch the lessons "AWS KMS: keys, key policies, grants and envelope encryption" and "KMS in depth: imported key material, external key stores, custom key stores and multi-Region keys".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Create a multi-Region primary key

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
KEY=$(aws kms create-key --multi-region --description "SAP lab multi-Region key" \
  --query KeyMetadata.Arn --output text)
aws kms create-alias --alias-name alias/sap-mrk --target-key-id $KEY
echo $KEY
```

The key ARN ends in `key/mrk-...`. The `mrk-` prefix marks a multi-Region key: replicas in other Regions share the same key ID and key material.

## Step 2: Envelope-encrypt a file with an encryption context

```bash
echo "order 1001: 3 items, ship to warehouse B" > order.txt
aws kms generate-data-key --key-id alias/sap-mrk --key-spec AES_256 \
  --encryption-context app=orders --output json > dk.json
jq -r .CiphertextBlob dk.json | base64 -d > order.key.enc
openssl enc -aes-256-cbc -pbkdf2 -in order.txt -out order.txt.enc -pass pass:$(jq -r .Plaintext dk.json)
rm dk.json order.txt
ls
```

You keep only `order.txt.enc` (the data, encrypted with the data key) and `order.key.enc` (the data key, encrypted by KMS). The plaintext data key existed only in memory and in the deleted `dk.json`. KMS never sees your data; it only wraps and unwraps the small key.

## Step 3: Decrypt, then try the wrong context

```bash
aws kms decrypt --ciphertext-blob fileb://order.key.enc --encryption-context app=orders \
  --query Plaintext --output text > dk.b64
openssl enc -d -aes-256-cbc -pbkdf2 -in order.txt.enc -pass pass:$(cat dk.b64); rm dk.b64
aws kms decrypt --ciphertext-blob fileb://order.key.enc --encryption-context app=billing
```

- The first decrypt and `openssl` print the original order line.
- The second decrypt fails with `InvalidCiphertextException`. The encryption context is bound to the ciphertext: it must match exactly, it is logged in CloudTrail with every call, and policies and grants can test it.

## Step 4: Give a role a grant limited to one context

Create a role with **no** IAM permissions, then give it a KMS grant:

```bash
aws iam create-role --role-name sap-kms-reader --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT:root\"},\"Action\":\"sts:AssumeRole\"}]}" \
  --query Role.Arn --output text
GRANT=$(aws kms create-grant --key-id $KEY \
  --grantee-principal arn:aws:iam::$ACCOUNT:role/sap-kms-reader \
  --operations Decrypt --constraints EncryptionContextSubset={app=orders} \
  --query GrantId --output text)
aws kms list-grants --key-id $KEY --query 'Grants[].[GrantId,Operations[0],Constraints]' --output json
```

Also make a second data key under another context, as yourself:

```bash
aws kms generate-data-key --key-id alias/sap-mrk --key-spec AES_256 \
  --encryption-context app=billing --query CiphertextBlob --output text | base64 -d > billing.key.enc
```

Now act as the role (wait 10 seconds first so the new role can be assumed):

```bash
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::$ACCOUNT:role/sap-kms-reader \
  --role-session-name reader --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo $CREDS | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo $CREDS | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo $CREDS | jq -r .SessionToken)
aws kms decrypt --ciphertext-blob fileb://order.key.enc --encryption-context app=orders --query KeyId --output text
aws kms decrypt --ciphertext-blob fileb://billing.key.enc --encryption-context app=billing --query KeyId --output text
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
```

- The `orders` key decrypts and the key ARN prints, although the role has no IAM policy at all: the grant is the permission.
- The `billing` key fails with `AccessDeniedException`: the grant's constraint requires `app=orders`.

Grants are how AWS services (EBS, RDS and others) get temporary, narrow use of your key, and they take effect without editing the key policy.

## Step 5: Replicate the key and decrypt in us-west-2

```bash
aws kms replicate-key --key-id $KEY --replica-region us-west-2 --query ReplicaKeyMetadata.Arn --output text
sleep 15
aws kms decrypt --region us-west-2 --ciphertext-blob fileb://order.key.enc \
  --encryption-context app=orders --query KeyId --output text
```

The replica ARN prints with `us-west-2` and the same `mrk-...` ID. The decrypt in us-west-2 succeeds and returns the replica's ARN: the ciphertext made in us-east-1 is readable in us-west-2 without calling us-east-1. That is why multi-Region keys suit cross-Region disaster recovery and global tables; the trade-off is that the same key material now exists in two Regions, so use them only where you need it.

## Check your work

- The data decrypted with `app=orders` and failed with `app=billing`.
- The role with no IAM policy decrypted the `orders` data key through the grant, and was refused for `billing`.
- The replica key in us-west-2 decrypted ciphertext created in us-east-1.

## Clean up

```bash
aws kms revoke-grant --key-id $KEY --grant-id $GRANT
aws iam delete-role --role-name sap-kms-reader
aws kms schedule-key-deletion --region us-west-2 --key-id ${KEY/us-east-1/us-west-2} --pending-window-in-days 7
aws kms delete-alias --alias-name alias/sap-mrk
aws kms schedule-key-deletion --key-id $KEY --pending-window-in-days 7
rm -f order.* billing.key.enc
```

The replica is deleted after 7 days. The primary waits in **Pending replica deletion** until its replica is gone, then completes its own 7-day wait. Neither is charged while pending deletion.

## Troubleshooting

- **`AccessDenied` on `assume-role`:** you still have the role's variables set; run the `unset` line first.
- **`NotFoundException` in us-west-2:** the replica takes a few seconds to become usable; wait and retry.
- **`bad decrypt` from openssl:** the passphrase was empty, usually because the `decrypt` call failed; run it alone and read the error.
- **`ValidationException` on `create-grant`:** check the `--constraints` syntax: `EncryptionContextSubset={app=orders}` with no spaces.
