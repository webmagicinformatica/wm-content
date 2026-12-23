# AWS KMS: keys, key policies, grants and envelope encryption

An auditor asks a simple question: "Who can decrypt the customer database backups, and how would you know if someone did?" If the backups are encrypted with an AWS Key Management Service (AWS KMS) key, the answer sits in two places: the key's policy and the CloudTrail log of every key use.

## Types of KMS keys

By who manages them:

| Key | Who creates it | Can you change its policy? | Rotation |
|---|---|---|---|
| AWS owned key | AWS, shared across accounts; you don't see it | No | AWS decides |
| AWS managed key (alias `aws/s3`, `aws/ebs` and so on) | A service, in your account, when you first use it | No | Automatic, every year |
| Customer managed key | You | Yes | Optional, you choose |

Pick a customer managed key whenever you need to control who uses the key, use it across accounts, choose rotation or be able to disable or delete it.

By what they do:

- **Symmetric** (the default): one 256-bit AES key that never leaves KMS unencrypted. Used by almost every AWS service integration.
- **Asymmetric**: an RSA or elliptic curve key pair for encryption or signing. You can download the public key; the private key stays in KMS.
- **HMAC**: creates and verifies message authentication codes, to prove a message was not changed.

## The key policy comes first

Every KMS key has exactly one **key policy**, a resource-based policy. It is the primary control: no principal, not even the account root, can use the key unless the key policy allows it, either directly or by delegating to IAM.

The **default key policy** contains a statement that gives the account principal (`arn:aws:iam::111122223333:root`) `kms:*`. That statement does not open the key to everyone; it **lets IAM policies in the account grant access**. Remove it and only the principals named in the key policy can use the key.

A typical customer managed key policy has three parts: the account statement, key administrators (who can manage but not necessarily use the key), and key users (who can encrypt and decrypt).

Useful conditions:

- `kms:ViaService` limits use to requests that come through a named service, such as `ec2.us-east-1.amazonaws.com`.
- `kms:EncryptionContext:<key>` requires a specific **encryption context**: non-secret key-value pairs bound to the ciphertext. Decrypt fails unless the same context is supplied, and the context appears in CloudTrail.

## Grants

A **grant** gives a principal permission to use a key for specific operations, created with `CreateGrant` and removed by retiring or revoking it. Grants only allow; they never deny. AWS services use them for temporary, programmatic access: when you attach an encrypted EBS volume, EBS creates a grant so the instance's host can decrypt the volume's data key, and retires it when the work is done. List them with `aws kms list-grants`.

## Envelope encryption in KMS

- `Encrypt` encrypts up to 4 KB directly, enough for a password or a data key.
- `GenerateDataKey` returns a data key twice: in plaintext, to encrypt your data now, and encrypted under the KMS key, to store with the data.
- `Decrypt` turns the encrypted data key back into plaintext. For symmetric keys, the ciphertext already records which KMS key was used.

Services such as S3, EBS and RDS work this way, so large data never travels to KMS.

## Rotation, aliases and deletion

- **Automatic rotation** for customer managed symmetric keys is off by default. When on, the default period is one year, and you can choose a different period. **On-demand rotation** rotates right away. The key ID and ARN stay the same, old key material is kept, and existing ciphertext still decrypts.
- An **alias** (`alias/app-data`) is a friendly name you can point at a different key later.
- **Deletion** is scheduled, never immediate: a waiting period of **7 to 30 days** (default 30). During it the key is pending deletion and can't be used, and you can cancel. After it, data encrypted under the key cannot be recovered. Disabling a key is the reversible alternative.

## Audit

CloudTrail records every KMS API call, including `Encrypt`, `Decrypt` and `GenerateDataKey`, with the caller, the key and the encryption context. Alarm on `ScheduleKeyDeletion` and `DisableKey`.

## Worked example

This key policy statement lets one application role use the key only through S3 in us-east-1:

```json
{
  "Sid": "AllowAppUseThroughS3",
  "Effect": "Allow",
  "Principal": {"AWS": "arn:aws:iam::111122223333:role/app-role"},
  "Action": ["kms:Encrypt", "kms:Decrypt", "kms:GenerateDataKey*"],
  "Resource": "*",
  "Condition": {"StringEquals": {"kms:ViaService": "s3.us-east-1.amazonaws.com"}}
}
```

In a key policy, `"Resource": "*"` means "this key". If the role calls `kms:Decrypt` directly from the CLI, it is denied; S3 reading an object for the role succeeds.

## Try it

A customer managed key has a monthly charge (prorated) plus request charges; check the current AWS KMS pricing page. In AWS CloudShell (us-east-1):

1. Create a key and alias:
```bash
KEY_ID=$(aws kms create-key --description "kms demo" --query KeyMetadata.KeyId --output text)
aws kms create-alias --alias-name alias/kms-demo --target-key-id "$KEY_ID"
```
2. Encrypt and decrypt with an encryption context:
```bash
echo "hello" > note.txt
aws kms encrypt --key-id alias/kms-demo --plaintext fileb://note.txt \
  --encryption-context app=demo --query CiphertextBlob --output text | base64 -d > note.enc
aws kms decrypt --ciphertext-blob fileb://note.enc --encryption-context app=demo \
  --query Plaintext --output text | base64 -d
```
You should see `hello`. Run the decrypt without `--encryption-context` and it fails with `InvalidCiphertextException`.
3. Generate a data key: `aws kms generate-data-key --key-id alias/kms-demo --key-spec AES_256` returns `Plaintext` and `CiphertextBlob`.
4. Clean up: `aws kms delete-alias --alias-name alias/kms-demo`, `aws kms schedule-key-deletion --key-id "$KEY_ID" --pending-window-in-days 7`, and `rm note.txt note.enc`.

## Exam tips

- IAM policies alone can't grant access to a KMS key unless the key policy allows the account (the default statement). For cross-account use, both the key policy and the other account's IAM policy must allow it.
- AWS managed keys can't be shared across accounts or have their policy edited; choose a customer managed key.
- Key deletion waits 7 to 30 days; to stop use immediately, disable the key.
- Encryption context is not secret, but a mismatch makes decrypt fail; use it in conditions and audits.
- An "access denied" on an encrypted S3 object or EBS volume is often a missing KMS permission.

## Key terms

- **Key policy**: the resource policy that controls a KMS key.
- **Grant**: a delegated, revocable permission to use a key.
- **Encryption context**: key-value pairs bound to ciphertext.
- **Data key**: a key from `GenerateDataKey` that encrypts data outside KMS.
