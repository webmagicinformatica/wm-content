# Roles across accounts: AWS STS, role switching and resource policies

An auditor in your security account needs to read logs in 50 other accounts. Creating an IAM user with a password and keys in each one would be slow to set up, hard to audit and risky when the auditor leaves. Instead, the auditor assumes a role in each account for a short time. Picture two accounts side by side: a user in account A walks through a door (the trust policy) into a role in account B, carrying a token that expires.

## A role has two policies

| Policy | Answers | Example |
|---|---|---|
| **Trust policy** (a resource-based policy on the role) | Who may assume the role? | Principal `arn:aws:iam::111111111111:root` (account A) |
| **Permissions policy** | What may the role do? | `s3:GetObject` on one bucket |

A role has no password and no long-term access keys. A principal that is allowed to assume it calls **AWS Security Token Service (STS)** `AssumeRole` and receives **temporary credentials**: an access key ID, a secret access key and a session token. By default a session lasts one hour; the role's **maximum session duration** can be set between one and 12 hours.

## The cross-account flow

1. A user or role in account A calls `sts:AssumeRole` for a role in account B.
2. STS checks the role's **trust policy**: it must trust account A (or that specific principal).
3. The caller's own **identity-based policies** in account A must also allow `sts:AssumeRole` on that role ARN. Both sides must agree.
4. STS returns temporary credentials.
5. The caller acts as the role, with **only the role's permissions**. Its permissions from account A do not come along.

A trust policy for the role in account B:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "AWS": "arn:aws:iam::111111111111:root" },
    "Action": "sts:AssumeRole"
  }]
}
```

Trusting `...:root` means "the account", which then delegates the decision to account A's own IAM policies.

## Switching roles

- **Console**: account menu > **Switch role**, enter the account ID and the role name. The top bar then shows the role you are using. Choose **Switch back** to return.
- **CLI, step by step**:
  ```bash
  aws sts assume-role \
    --role-arn arn:aws:iam::222222222222:role/AuditReader \
    --role-session-name asha-audit
  ```
  Export the returned `AccessKeyId`, `SecretAccessKey` and `SessionToken` as `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_SESSION_TOKEN`.
- **CLI profile**: in `~/.aws/config`, a profile with `role_arn` and `source_profile` makes the CLI assume the role for you.

When the session expires, the credentials stop working. Nothing has to be rotated or revoked.

## Role or resource-based policy?

Some resources have their own **resource-based policy** that can name another account as a principal: S3 buckets, KMS keys, SQS queues, SNS topics and Lambda functions, for example.

| | Role in the target account | Resource-based policy |
|---|---|---|
| Caller's identity | Becomes the role | Keeps its own |
| Caller's own permissions | Given up for the session | Kept |
| Services | Any | Only resources that support such a policy |

Because the caller keeps its own permissions with a resource-based policy, it suits tasks that touch both accounts at once, such as copying objects from a bucket in account A into a bucket in account B. Account A's identity policies must still allow the action.

## Third parties and the confused deputy

When a vendor (for example a monitoring service) assumes roles in many customers' accounts, a malicious customer who learns your role ARN could ask the vendor to use your role. The vendor becomes a "confused deputy". The protection is an **external ID**: the vendor gives you a unique value, and your trust policy requires it with a condition on `sts:ExternalId`. The vendor sends your external ID only when working for you.

## No stored keys on servers

- **Amazon EC2**: attach an **instance profile** containing a role. The SDKs and CLI on the instance get temporary credentials from the instance metadata service automatically.
- **AWS Lambda**: every function has an **execution role**.
- **People with a corporate directory**: federate the identity provider with IAM using **SAML 2.0**, so users sign in with their company account and receive a role (`AssumeRoleWithSAML`). No IAM user per person. For many accounts, IAM Identity Center is usually simpler.

## Try it

In CloudShell, as your admin identity:

1. Note your account ID: `aws sts get-caller-identity --query Account --output text`.
2. In the IAM console, create a role: **Roles > Create role > AWS account > This account**, attach `ReadOnlyAccess`, name it `demo-switch`.
3. Use **Switch role** from the account menu with your account ID and `demo-switch`. Try to create a bucket and see the denial.
4. Choose **Switch back**.
5. Clean up: delete the `demo-switch` role.

## Exam tips

- Applications on EC2 or Lambda: roles (instance profile, execution role), never stored access keys.
- Third party plus "many customers": require an external ID in the trust policy.
- Cross-account access needs both sides: the trust policy in the target and an allowing identity policy in the source.
- If a caller must keep its own permissions while accessing another account's bucket, key or queue, use a resource-based policy.

## Key terms

- **AWS STS**: the service that issues temporary security credentials.
- **Trust policy**: the policy on a role that names who may assume it.
- **External ID**: a value a third party must present to assume a role.
- **Instance profile**: a container that passes a role to an EC2 instance.
- **Federation**: letting identities from another provider sign in to AWS.
