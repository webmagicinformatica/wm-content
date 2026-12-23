# Securing Amazon S3: Block Public Access, bucket policies and encryption

Most S3 data leaks come from one cause: a bucket made public by mistake. Today the defaults protect you: new buckets block public access, ACLs are off, every object is encrypted, and SSE-C is blocked unless you enable it. Securing S3 means keeping those defaults, then adding policies, encryption choices and safe ways to share and protect data.

## The layers

1. **S3 Block Public Access**: the gate. Overrides anything that would make data public.
2. **Bucket policies and IAM policies**: the door. Decide who may do what, and under which conditions.
3. **Encryption**: protects each object at rest.
4. **Presigned URLs, Access Points, Object Lock**: controlled sharing and protection.

## Block Public Access and Object Ownership

- **Block Public Access** has four settings that block public ACLs and public bucket policies. All four are **on by default for new buckets**. You can also set them for the whole **account**, which overrides bucket settings.
- Leave it on. If content must be public, serve it through **Amazon CloudFront** with origin access control and keep the bucket private.
- **Object Ownership** defaults to **Bucket owner enforced**: access control lists (ACLs) are disabled, the bucket owner owns every object, and access is controlled only by policies.

## Bucket policies vs IAM policies

| | Bucket policy | IAM policy |
|---|---|---|
| Attached to | The bucket (resource-based) | A user, group or role (identity-based) |
| Has a `Principal` | Yes | No (the principal is the identity) |
| Cross-account access | Grants access to other accounts | Needed in the other account as well |
| Best for | Rules for everyone using the bucket | What one identity can do across services |

Within one account, either policy can allow access; an **explicit deny** in any policy always wins. For cross-account access, the bucket policy must allow the other account and that account's IAM policy must allow its user or role.

## Conditions that matter

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyInsecureTransport",
    "Effect": "Deny",
    "Principal": "*",
    "Action": "s3:*",
    "Resource": [
      "arn:aws:s3:::example-reports",
      "arn:aws:s3:::example-reports/*"
    ],
    "Condition": {
      "Bool": {"aws:SecureTransport": "false"}
    }
  }]
}
```

- `aws:SecureTransport`: deny requests not made over HTTPS (TLS), as above.
- `aws:SourceVpce`: allow (or deny unless) requests come through a specific VPC endpoint, so data cannot be read from the internet even with valid credentials.
- `aws:PrincipalOrgID`: allow every account in your AWS Organizations organization without listing account IDs.

## Encryption

| Option | Keys | When |
|---|---|---|
| **SSE-S3** | Managed by S3 | The default for all new objects, at no extra cost |
| **SSE-KMS** | An AWS KMS key | You need a key policy, separate permission to decrypt, and a CloudTrail record of each use |
| **DSSE-KMS** | KMS, two layers | Rules that require two independent layers of encryption |
| **SSE-C** | Keys you send with each request | You must hold the keys yourself (blocked by default on new buckets; enable it explicitly) |

With SSE-KMS, turn on **S3 Bucket Keys**: S3 uses a short-lived bucket-level key and calls KMS far less often, which cuts KMS request costs. In transit, use HTTPS, enforced with `aws:SecureTransport`.

## Sharing and protecting data

- **Presigned URLs**: a URL signed with your credentials that allows one action (usually GET or PUT) on one object until it expires. The URL can do only what the signer can do, and stops working when the signer's credentials expire.
- **S3 Access Points**: named endpoints on a bucket, each with its own policy, such as one per team or application. An access point can be limited to one VPC. They replace one huge, hard-to-read bucket policy.
- **S3 Object Lock**: write once, read many (WORM). Requires versioning. **Governance mode**: users with the `s3:BypassGovernanceRetention` permission can shorten or remove a lock. **Compliance mode**: no one, including the root user, can delete the version or shorten its retention until it ends. A **legal hold** blocks deletion with no end date until removed.
- **MFA Delete**: requires an MFA code to permanently delete a version or suspend versioning. Only the root user can turn it on, with the CLI or API.

## Worked example

A finance bucket `example-reports`: Block Public Access on at account level; Object Ownership set to bucket owner enforced; default encryption SSE-KMS with a customer managed key and S3 Bucket Keys on; a bucket policy that denies non-TLS requests and allows reads only through the company's S3 gateway endpoint; Object Lock in compliance mode with seven-year retention for audit records; and presigned URLs valid for 15 minutes when an auditor needs one file.

## Try it

1. Create a bucket and open **Permissions**: confirm **Block all public access** is on and **Object Ownership** is **Bucket owner enforced**.
2. Under **Bucket policy**, paste the policy above with your bucket name and save.
3. Upload a file, select it and choose **Object actions > Share with a presigned URL** for 5 minutes. Open the URL in a browser, then again after it expires.
4. Clean up: delete the object, then the bucket.

## Exam tips

- "Ensure no bucket in the account can ever be public" points to Block Public Access at the account level.
- "Encrypt with keys the company controls and audit every use" points to SSE-KMS with a customer managed key.
- "Temporary access to one private object for a user without AWS credentials" points to a presigned URL.
- "No one, including administrators, can delete records for N years" points to Object Lock in compliance mode.
- "Only allow access from inside the VPC" points to a bucket policy with `aws:SourceVpce` and a VPC endpoint.

## Key terms

- **Block Public Access**: settings that override any public ACL or policy.
- **Bucket policy**: a resource-based JSON policy on a bucket.
- **S3 Bucket Key**: a bucket-level key that reduces calls to KMS.
- **Presigned URL**: a time-limited, signed URL for one object action.
- **WORM**: write once, read many, as enforced by Object Lock.
