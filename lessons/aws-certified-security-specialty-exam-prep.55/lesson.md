# Protecting data in S3: encryption options, Block Public Access, Object Lock and versioning

A team finds three problems in one week: a bucket that was briefly public, a script that deleted a month of reports, and a compliance officer asking for proof that audit files can't be changed for seven years. Amazon S3 has a separate control for each: encryption, Block Public Access, versioning and Object Lock. The exam expects you to layer them.

## Encryption options

| Option | Who manages the key | Notes |
|---|---|---|
| **SSE-S3** | S3 | AES-256. Applied to every new object by default, at no extra cost |
| **SSE-KMS** | AWS KMS (AWS managed `aws/s3` or a customer managed key) | Key policy control and CloudTrail logs of key use |
| **DSSE-KMS** | AWS KMS | Dual-layer server-side encryption: two independent layers, for rules that require it |
| **SSE-C** | You, on every request | S3 uses your key and then discards it; requests must use HTTPS; lose the key and you lose the object. Since April 2026, new buckets block SSE-C until you allow it in the bucket's encryption settings |

**S3 Bucket Keys** cut the cost of SSE-KMS. Without them, S3 calls KMS for a data key for each object. With a Bucket Key, S3 gets a short-lived bucket-level key from KMS and uses it to make data keys, so far fewer KMS requests are made. Turn it on in the bucket's default encryption settings. One side effect: CloudTrail shows the bucket ARN, not the object ARN, as the encryption context.

**Enforcing a choice:**

- Set **default encryption** on the bucket to SSE-KMS with your key, so uploads without encryption headers use it.
- Add a bucket policy that denies `s3:PutObject` when `s3:x-amz-server-side-encryption` is not `aws:kms`, or when `s3:x-amz-server-side-encryption-aws-kms-key-id` is not your key's ARN.

Remember that a reader of an SSE-KMS object needs `kms:Decrypt` on the key as well as `s3:GetObject`.

## Block Public Access, Object Ownership and access points

- **Block Public Access** has four settings (block and ignore public ACLs, block and restrict public bucket policies). You can set them at the **account** level and at the **bucket** level; the stricter one wins. New buckets have all four on by default.
- **Object Ownership** set to **bucket owner enforced** disables ACLs, so the bucket owner owns every object and only policies control access. This is the default for new buckets.
- **Access points** are named endpoints, each with its own policy, for example one per application. An access point can be limited to a VPC.

## Versioning and MFA delete

**Versioning** keeps every version of an object. A delete adds a delete marker instead of removing data, and an overwrite keeps the old version. Once enabled, versioning can be suspended but not turned off.

**MFA delete** requires an MFA code to permanently delete a version or to change the versioning state. Only the root user can enable it, using the CLI or API.

## Object Lock

**S3 Object Lock** stores object versions in a write-once-read-many (WORM) model. It needs versioning, which it turns on.

| | Governance mode | Compliance mode |
|---|---|---|
| Who can delete or shorten retention | Users with `s3:BypassGovernanceRetention`, who send the bypass header | Nobody, including the root user, until retention ends |
| Typical use | Protect against mistakes; test retention settings | Regulations that require records to be unchangeable |

- A **retention period** applies to an object version, or as a default on the bucket. It can be extended but, in compliance mode, never shortened.
- A **legal hold** has no end date; it stays until someone with `s3:PutObjectLegalHold` removes it. It is independent of retention.
- **S3 Glacier Vault Lock** does the same job for S3 Glacier vaults: you initiate a vault lock policy, test it, and complete it within 24 hours, after which it can't be changed.

## Integrity

- **Checksums**: S3 checks data on upload and can store checksums such as CRC32C or SHA-256 that you can verify on download.
- **File validation**: for example CloudTrail digest files prove log files weren't changed.
- **Code signing**: AWS Signer lets Lambda run only code signed by trusted publishers.

## Worked example

An audit log bucket for a finance team:

1. Default encryption SSE-KMS with a customer managed key and a Bucket Key.
2. Block Public Access on at account and bucket level; ACLs disabled.
3. Versioning on, with Object Lock in compliance mode, default retention of seven years.
4. A bucket policy that denies uploads without `aws:kms` and requests without TLS.

The script that deleted reports would now only add delete markers, and the officer has WORM proof.

## Try it

A test bucket with one small object costs a fraction of a cent; the `aws/s3` key has no monthly key charge. In AWS CloudShell, us-east-1:

1. Create a bucket and read its defaults:
```bash
B=s3-protect-demo-<your-initials>-$RANDOM
aws s3 mb s3://$B --region us-east-1
aws s3api get-bucket-encryption --bucket $B
aws s3api get-public-access-block --bucket $B
```
You should see `AES256` (SSE-S3) and all four public access settings `true`.
2. Switch to SSE-KMS with a Bucket Key and turn on versioning:
```bash
aws s3api put-bucket-encryption --bucket $B --server-side-encryption-configuration \
  '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"aws:kms"},"BucketKeyEnabled":true}]}'
aws s3api put-bucket-versioning --bucket $B --versioning-configuration Status=Enabled
```
3. Upload twice and inspect:
```bash
echo v1 > r.txt; aws s3 cp r.txt s3://$B/r.txt
echo v2 > r.txt; aws s3 cp r.txt s3://$B/r.txt
aws s3api head-object --bucket $B --key r.txt --query '[ServerSideEncryption,BucketKeyEnabled]'
aws s3api list-object-versions --bucket $B --query 'Versions[].VersionId'
```
You should see `aws:kms`, `true` and two version IDs.
4. Clean up (delete every version, then the bucket):
```bash
aws s3api list-object-versions --bucket $B --query 'Versions[].[Key,VersionId]' --output text |
  while read k v; do aws s3api delete-object --bucket $B --key "$k" --version-id "$v"; done
aws s3 rb s3://$B
rm r.txt
```

## Exam tips

- "Reduce KMS request costs for SSE-KMS" means S3 Bucket Keys.
- Compliance mode can't be bypassed by anyone, including root; governance mode can, with `s3:BypassGovernanceRetention`.
- An SSE-KMS object that returns access denied may be missing `kms:Decrypt`, not an S3 permission.
- Block Public Access overrides bucket policies and ACLs that would make data public.
- Versioning alone doesn't stop someone with permission from deleting versions; add MFA delete or Object Lock.

## Key terms

- **S3 Bucket Key**: a bucket-level key that reduces KMS requests.
- **WORM**: write once, read many.
- **Legal hold**: an Object Lock hold with no end date.
- **Delete marker**: the placeholder a delete creates in a versioned bucket.
