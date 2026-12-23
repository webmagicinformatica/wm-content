# Encryption at rest in practice: EBS, S3, RDS defaults and troubleshooting KMS errors

An audit finds three unencrypted EBS volumes and an unencrypted RDS database from an old project. You cannot just tick an "encrypt" box on them. Each service has its own defaults and its own path to encrypt existing data, and when encryption uses AWS KMS, a missing permission shows up as a confusing error. This page walks through all three services and the errors you will meet.

## Amazon EBS

**EBS encryption by default** is a setting per account and per Region. Once on, every new volume and every new snapshot copy in that Region is encrypted, using the AWS managed key `aws/ebs` or a customer managed key you choose. It does not change existing volumes.

```bash
aws ec2 enable-ebs-encryption-by-default --region us-east-1
aws ec2 modify-ebs-default-kms-key-id --kms-key-id alias/lab-data --region us-east-1
aws ec2 get-ebs-encryption-by-default --region us-east-1
```

To encrypt an **existing unencrypted volume**:

1. Create a snapshot of the volume.
2. Copy the snapshot with encryption turned on (`aws ec2 copy-snapshot --encrypted --kms-key-id ...`), or create a volume from the snapshot with encryption selected.
3. Create a new volume from the encrypted snapshot in the same Availability Zone.
4. Stop the instance, detach the old volume, attach the new one with the same device name, and start the instance.

Snapshots of encrypted volumes are encrypted, and volumes created from them are encrypted. You cannot turn encryption off on an encrypted volume.

## Amazon S3

Since January 2023, S3 encrypts every new object with **SSE-S3** (keys managed by S3) by default, at no extra cost. You can change a bucket's default encryption to:

- **SSE-KMS**: objects encrypted with a KMS key, so key policies control who can decrypt and CloudTrail logs every use.
- **DSSE-KMS**: two layers of encryption with KMS keys, for rules that require dual-layer encryption.

With SSE-KMS, every object request can call KMS. **S3 Bucket Keys** reduce this: S3 gets a short-lived bucket-level key from KMS and uses it to create data keys for objects, which cuts KMS requests and their cost. Turn Bucket Keys on whenever you use SSE-KMS at scale.

Changing the default encryption only affects new objects. To re-encrypt existing objects, copy them in place with the new settings, or use S3 Batch Operations for many objects.

## Amazon RDS and Aurora

You choose encryption when you **create** a DB instance or cluster; you cannot turn it on later. To encrypt an existing database:

1. Take a snapshot.
2. Copy the snapshot and choose encryption and a KMS key.
3. Restore a new DB instance from the encrypted copy.
4. Point the application at the new endpoint, then delete the old database.

Read replicas share the encryption state of their source. A cross-Region replica or copy needs a KMS key in the destination Region.

## AWS managed keys and customer managed keys

| | AWS managed key (`aws/ebs`, `aws/s3`, `aws/rds`) | Customer managed key |
|---|---|---|
| Created by | AWS, on first use | You |
| Key policy | Fixed by AWS | You write it |
| Rotation | Automatic, every year | Optional, configurable period, or on demand |
| Cross-account sharing | Not possible | Possible through the key policy |

You need a customer managed key to share encrypted snapshots or AMIs with another account, or to control exactly who can decrypt.

## Troubleshooting KMS errors

- **AccessDeniedException**: the key policy does not allow the caller, or the key policy does not delegate to IAM and the caller relies on an IAM policy, or a condition such as `kms:ViaService` or an encryption context does not match.
- **Cross-account use** needs both sides: the key policy in the key's account must allow the other account, and an IAM policy in the other account must allow the KMS actions.
- **Services acting for you**, such as EC2 attaching an encrypted volume, use grants. The calling role needs `kms:CreateGrant`, usually with the condition `kms:GrantIsForAWSResource`.
- **DisabledException** or **KMSInvalidStateException**: the key is disabled or pending deletion.
- **ThrottlingException**: too many requests for the KMS request quota. Use S3 Bucket Keys, or request a quota increase in Service Quotas.

CloudTrail records every KMS call with the error, which tells you who called, with which key, and why it failed.

## When a key is disabled or deleted

Disabling a key stops all new encrypt and decrypt calls. An EBS volume that is already attached keeps working until the instance stops, but it cannot be attached or started again until you re-enable the key. **Scheduling deletion** sets a waiting period of 7 to 30 days (30 by default) during which you can cancel. After deletion, data encrypted under that key cannot be recovered. Disable a key first and watch for errors before you schedule deletion.

## Try it

1. In the EC2 console, open **EC2 Dashboard > Account attributes > Data protection and security** and look at **EBS encryption**.
2. In CloudShell, run `aws ec2 get-ebs-encryption-by-default`.
3. Open any S3 bucket, choose **Properties > Default encryption** and confirm it shows SSE-S3 or SSE-KMS.
4. Nothing to clean up if you only looked. If you turned on encryption by default, you can leave it on.

## Exam tips

- EBS encryption by default is per Region and only affects new volumes; existing volumes need snapshot, encrypted copy, new volume.
- RDS encryption is chosen at creation; encrypt an existing database through an encrypted snapshot copy and a restore.
- S3 encrypts new objects with SSE-S3 by default; S3 Bucket Keys lower SSE-KMS request costs.
- Sharing encrypted snapshots across accounts needs a customer managed key.
- AccessDeniedException from KMS usually means the key policy, a grant or a condition.

## Key terms

- **EBS encryption by default**: a Region setting that encrypts all new EBS volumes.
- **SSE-KMS**: S3 server-side encryption with an AWS KMS key.
- **S3 Bucket Key**: a bucket-level key that reduces calls to KMS.
- **Grant**: a KMS permission a service uses on your behalf.
- **Pending deletion**: the 7 to 30 day wait before a KMS key is deleted.
