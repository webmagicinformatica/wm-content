# AWS STS and temporary credentials: AssumeRole, federation and presigned URLs

An attacker finds an access key in an old build log. If it's a long-term IAM user key, it works until someone notices and deletes it. If it's a temporary credential, it may already have expired. That difference is why most AWS access today runs on **temporary credentials** from the **AWS Security Token Service (AWS STS)**. When a question asks for short-lived access, STS or a presigned URL is almost always part of the answer.

## What a temporary credential contains

Every STS call that issues credentials returns four values:

| Value | Notes |
|---|---|
| Access key ID | Temporary key IDs start with `ASIA` (long-term ones with `AKIA`) |
| Secret access key | Used to sign requests |
| Session token | Must be sent with every request |
| Expiration | After this time, the credentials stop working |

You can't extend a temporary credential. When it expires, the caller asks STS for a new one.

## The STS calls

| Call | Who calls it | Typical use |
|---|---|---|
| `AssumeRole` | An IAM user or role | Cross-account access, switching to a more privileged role, workloads |
| `AssumeRoleWithSAML` | A user with a SAML assertion from an IdP | Workforce federation without IAM Identity Center |
| `AssumeRoleWithWebIdentity` | An app with an OIDC token | Mobile apps, CI/CD systems with OIDC, Kubernetes service accounts |
| `GetSessionToken` | An IAM user | **MFA-protected API access**: temporary credentials after an MFA check |
| `GetFederationToken` | An IAM user | A custom identity broker that issues credentials for its own users |

Two details the exam likes:

- **MFA-protected API access**: a policy requires `aws:MultiFactorAuthPresent`. An IAM user who works from the CLI calls `GetSessionToken` with the MFA device serial number and a current code, and uses the returned credentials. `AssumeRole` can also take MFA values when the role's trust policy requires MFA.
- `GetFederationToken` credentials are limited to the intersection of the IAM user's permissions and the session policy passed in the call.

## Session duration

- `AssumeRole` sessions last **one hour by default**. You can ask for more, up to the role's **maximum session duration**, which you set on the role (from one to twelve hours).
- **Role chaining** means using one role's credentials to assume another role. A chained session is limited to **one hour**, whatever the role's maximum.
- A **session policy** passed in the call can only reduce what the session can do, never add to it.

## Traceability: source identity and session tags

When many people use the same role, CloudTrail shows the role, not the person. Two features help:

- **Session name**: you choose it in the call, and it appears in the assumed-role ARN.
- **Source identity**: a value, such as the user's name, set when the role is first assumed. It can't be changed later in the session and it carries through role chaining.
- **Session tags**: key-value tags passed when assuming a role. Policies can use them for attribute-based access control. Tags marked **transitive** carry through role chaining.

## Regional and global endpoints

STS has **Regional endpoints**, such as `sts.us-east-1.amazonaws.com`, and a legacy **global endpoint**, `sts.amazonaws.com`. AWS recommends Regional endpoints: lower latency, better resilience, and session tokens that are valid in every Region, including opt-in Regions. Calls to a Regional endpoint are logged in CloudTrail in that Region, while calls to the global endpoint are logged in us-east-1. Many current SDKs and AWS CLI version 2 use Regional endpoints by default; check the STS and SDK documentation for your tool.

## Amazon S3 presigned URLs

A **presigned URL** gives anyone who has the link time-limited access to **one S3 object**, without AWS credentials of their own.

- It is signed with the **signer's credentials**, and it can do only what the signer can do. If the signer loses permission, the URL stops working.
- It has an **expiry** you choose. If the signer used temporary credentials, the URL stops working when those credentials expire, even if the expiry is later.
- Anyone with the link can use it until it expires, so treat it like a short-lived password.

```bash
aws s3 presign s3://example-reports/q3.pdf --expires-in 300
```

## Revoking active role sessions

If a role's temporary credentials are stolen, you can't delete them. Instead, open the role in the IAM console and choose **Revoke active sessions**. IAM adds an inline policy that denies every action for sessions issued before that moment, using the `aws:TokenIssueTime` condition. New sessions still work, so fix the root cause too.

## Worked example: assume a role from the CLI

```bash
aws sts assume-role \
  --role-arn arn:aws:iam::111122223333:role/audit-readonly \
  --role-session-name asha-audit \
  --duration-seconds 3600
```

The response holds `Credentials` with `AccessKeyId`, `SecretAccessKey`, `SessionToken` and `Expiration`, plus an `AssumedRoleUser` ARN ending in `audit-readonly/asha-audit`. To use them in the same shell, export the three values:

```bash
creds=$(aws sts assume-role \
  --role-arn arn:aws:iam::111122223333:role/audit-readonly \
  --role-session-name asha-audit \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)
read -r AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN <<< "$creds"
export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws sts get-caller-identity
```

`get-caller-identity` now shows the assumed-role ARN. In CloudTrail, the `AssumeRole` event records the role and session name.

## Try it

1. In CloudShell, run `aws sts get-caller-identity` and note your ARN.
2. Run `aws sts get-session-token --duration-seconds 900`. In CloudShell it returns an error, and that is the lesson: CloudShell already uses temporary credentials from your console session, and `GetSessionToken` must be called with an IAM user's long-term access key. On a laptop with an IAM user's keys, it returns the four values.
3. Don't save or share the output. Nothing is created, so there is nothing to clean up. The lab that follows assumes a role for real.

## Exam tips

- MFA-protected API access for an IAM user on the CLI uses `GetSessionToken` with the MFA serial and code.
- Role chaining caps the session at one hour, even if the role allows twelve.
- A presigned URL can't do more than its signer, and it dies with the signer's temporary credentials.
- To cut off stolen role credentials, revoke active sessions; you can't delete temporary credentials.
- Use source identity or session tags to trace which person used a shared role.

## Key terms

- **AWS STS**: the service that issues temporary credentials.
- **Session token**: the third part of a temporary credential, sent with each request.
- **Role chaining**: assuming a role with another role's credentials.
- **Source identity**: a fixed value that identifies who started a role session.
- **Presigned URL**: a time-limited link to one S3 object, signed with someone's credentials.
