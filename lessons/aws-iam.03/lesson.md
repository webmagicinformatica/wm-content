# IAM policies: identity-based and resource-based policies, actions, resources and conditions

A developer asks for "read access to the reports bucket". You could attach a broad managed policy and move on. Or you could write a short policy that allows exactly two actions, on one bucket, only over HTTPS and only from your network. Both take a few minutes. Only the second one is least privilege. To write it, you need to read and write the policy language fluently.

## What a policy is

An IAM policy is a JSON document that says who can do what, on which resources, under which conditions. AWS checks the policies that apply every time a request is made. Every request is denied unless some policy allows it.

There are two main places a policy can live:

- **Identity-based policies** are attached to an IAM user, group or role. They answer "what can this identity do?". They have no `Principal` element, because the principal is whoever the policy is attached to.
- **Resource-based policies** are attached to a resource, such as an S3 bucket or a KMS key. They answer "who can use this resource?". They must have a `Principal` element. They are also the usual way to let another account in.

Identity-based policies come in three kinds:

| Kind | Who writes it | Notes |
|---|---|---|
| AWS managed | AWS | Easy to start with, often broader than you need, updated by AWS |
| Customer managed | You | Reusable, versioned, the best home for least-privilege rules |
| Inline | You | Embedded in one identity, deleted with it; use only for a strict one-to-one link |

## The elements of a statement

A policy has a `Version` (always `"2012-10-17"`, the current policy language version) and one or more statements. Each statement has:

- **Effect**: `Allow` or `Deny`.
- **Action**: the API actions, written as `service:Action`, for example `s3:GetObject`. Wildcards such as `s3:Get*` are allowed.
- **Resource**: the ARNs the actions apply to. Some actions, such as `s3:ListAllMyBuckets`, only work with `"*"`.
- **Condition** (optional): extra tests on the request context.
- **Principal**: only in resource-based policies (and role trust policies).
- **Sid** (optional): a label for the statement.

**NotAction** and **NotResource** mean "everything except". They are useful in deny statements, for example "deny everything except IAM and STS when MFA is missing". Used with `Allow`, they can grant far more than you meant, including actions from services AWS launches later. Use them with care.

## Condition keys that matter for security

| Key | What it tests |
|---|---|
| `aws:SourceIp` | The caller's public IP address range |
| `aws:SourceVpce` | The VPC endpoint the request came through |
| `aws:PrincipalOrgID` | The AWS Organizations ID of the caller's account |
| `aws:SecureTransport` | Whether the request used TLS (HTTPS) |
| `aws:MultiFactorAuthPresent` | Whether the caller signed in with MFA |
| `aws:RequestedRegion` | The Region the request is going to |
| `aws:PrincipalTag/key` | A tag on the calling user or role |
| `aws:ResourceTag/key` | A tag on the resource being accessed |

Note that `aws:SourceIp` does not match requests that arrive through a VPC endpoint; use `aws:SourceVpce` or `aws:SourceVpc` for those.

## Condition operators

- **StringEquals** and **StringLike** compare text; `StringLike` allows `*` and `?` wildcards.
- **ArnLike** compares ARNs with wildcards.
- **Bool** tests true or false keys such as `aws:SecureTransport`.
- **IfExists** (for example `StringEqualsIfExists`) passes when the key is missing from the request. Be careful: in an `Allow`, a missing key then counts as a match.
- **ForAnyValue** and **ForAllValues** handle multi-valued keys such as `aws:TagKeys`. `ForAnyValue` matches if at least one value matches. `ForAllValues` matches if every value matches, and it also matches when the key is missing or empty, so pair it with a check that the key exists when that matters.

Several keys in one condition block are combined with AND. Several values for one key are combined with OR.

## Worked example

The same rule, written twice. First as an identity-based policy for the reports team's role:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "ReadReports",
    "Effect": "Allow",
    "Action": ["s3:GetObject", "s3:ListBucket"],
    "Resource": ["arn:aws:s3:::example-reports", "arn:aws:s3:::example-reports/*"],
    "Condition": {"Bool": {"aws:SecureTransport": "true"}}
  }]
}
```

`s3:ListBucket` applies to the bucket ARN and `s3:GetObject` to the object ARNs, which is why both resources are listed.

Then as a bucket policy, which needs a `Principal`. This one also refuses any request that isn't using HTTPS, for everyone:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Sid": "AllowReportsRole", "Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::111122223333:role/reports-reader"},
     "Action": ["s3:GetObject", "s3:ListBucket"],
     "Resource": ["arn:aws:s3:::example-reports", "arn:aws:s3:::example-reports/*"]},
    {"Sid": "DenyInsecureTransport", "Effect": "Deny", "Principal": "*",
     "Action": "s3:*",
     "Resource": ["arn:aws:s3:::example-reports", "arn:aws:s3:::example-reports/*"],
     "Condition": {"Bool": {"aws:SecureTransport": "false"}}}
  ]
}
```

Other common resource-based policies: KMS key policies (every key has one, and it is required), SQS queue policies, SNS topic policies, Lambda function policies and Secrets Manager secret policies.

## Try it

This uses only the IAM policy editor and creates nothing.

1. In the IAM console, open **Policies** and choose **Create policy**.
2. Switch the editor to **JSON** and paste the identity-based policy above.
3. Read any warnings that IAM Access Analyzer policy validation shows under the editor.
4. Change `"s3:GetObject"` to `"s3:GetObjects"` and note the error about an unrecognised action.
5. Choose **Cancel** so that nothing is created.

## Exam tips

- A policy with a `Principal` element is resource-based (or a role trust policy). Identity-based policies never have one.
- "Allow only from our corporate network" points to `aws:SourceIp`; "only through our VPC endpoint" points to `aws:SourceVpce`.
- "Deny any request without encryption in transit" is a bucket policy deny with `aws:SecureTransport` set to `false`.
- "Only accounts in our organization" points to `aws:PrincipalOrgID` in a resource-based policy, which avoids listing every account.
- Watch for `NotAction` with `Allow` and `ForAllValues` without an existence check: both can grant more than intended.

## Key terms

- **Identity-based policy**: attached to a user, group or role; no Principal.
- **Resource-based policy**: attached to a resource; names a Principal.
- **Customer managed policy**: a reusable, versioned policy that you own.
- **Inline policy**: a policy embedded in a single identity.
- **Condition key**: a value from the request context, such as `aws:SourceIp`.
- **Condition operator**: how a key is compared, such as `StringEquals` or `Bool`.
