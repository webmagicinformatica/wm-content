# IAM in practice: password policies, MFA, federation, policy conditions and the policy simulator

A developer messages you: "I get AccessDenied when I read the reports bucket, but my policy allows it." You could guess and add permissions until the error goes away. A better operator finds the exact policy that said no, fixes only that, and removes access nobody uses. This page covers the IAM features you set up every day and the tools that explain a denied request.

## Password policies and MFA

An **account password policy** sets rules for IAM users' console passwords: minimum length, required character types, expiry, preventing reuse of earlier passwords and whether users may change their own password. It applies to IAM users only. It does not apply to the root user or to people who sign in through IAM Identity Center.

**Multi-factor authentication (MFA)** adds a second proof, such as a passkey, a security key or an authenticator app. Turning MFA on for a user does not force them to use it for API calls. To enforce it, write a policy that denies actions when MFA is missing:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyWithoutMFA",
    "Effect": "Deny",
    "NotAction": ["iam:ChangePassword", "iam:CreateVirtualMFADevice", "iam:EnableMFADevice", "iam:ListMFADevices", "sts:GetSessionToken"],
    "Resource": "*",
    "Condition": {"BoolIfExists": {"aws:MultiFactorAuthPresent": "false"}}
  }]
}
```

`BoolIfExists` matters. Requests signed with long-term access keys carry no `aws:MultiFactorAuthPresent` key at all, so a plain `Bool` test would not match them and they would slip through. With `IfExists`, a missing key is treated as a match, and the deny applies.

## Roles instead of access keys

Long-term access keys leak: in code, in screenshots, in old laptops. Prefer temporary credentials from roles:

- **EC2**: an instance profile gives the instance a role. The SDK and CLI pick up credentials from the instance metadata service and refresh them automatically.
- **Lambda**: the execution role.
- **People**: federation. Your identity provider signs users in and they assume a role. **SAML 2.0** suits corporate directories; **OpenID Connect (OIDC)** suits web identities and CI systems such as GitHub Actions, which can assume a role with no stored secret.

## Condition keys you will use

| Condition key | What it checks | Typical use |
|---|---|---|
| `aws:SourceIp` | The caller's public IP address | Allow only from the office range |
| `aws:RequestedRegion` | The Region the request is sent to | Keep work in approved Regions |
| `aws:PrincipalOrgID` | The caller's organization | Share a bucket with your whole organization |
| `aws:SecureTransport` | Whether the request used TLS | Deny plain HTTP to S3 |
| `aws:ResourceTag/<key>` | A tag on the resource | Let teams manage only their tagged resources |

A common trap: `aws:SourceIp` holds the public address. Requests that reach S3 through a VPC endpoint carry a private address, so use `aws:SourceVpce` or `aws:SourceVpc` for those.

## Reading an AccessDenied message

IAM evaluates every applicable policy. An **explicit deny** in any policy always wins. Without one, the request needs an allow from the relevant policies, and if nothing allows it, the result is an **implicit deny**. For a request inside one account, the checks run through service control policies (SCPs), resource-based policies, permissions boundaries, session policies and identity-based policies.

Many services now say which policy type was responsible:

- "...because no identity-based policy allows the s3:GetObject action" means an implicit deny: add an allow.
- "...with an explicit deny in a service control policy" means an SCP blocks it: changing the user's policy will not help.

Amazon EC2 returns an encoded message instead. Decode it with `aws sts decode-authorization-message --encoded-message <message>`, using an identity allowed to call `sts:DecodeAuthorizationMessage`.

## The IAM policy simulator and CloudTrail

The **IAM policy simulator** (IAM console, or `aws iam simulate-principal-policy`) tests chosen actions for a user, group or role and shows **allowed**, **explicitly denied** or **implicitly denied**, with the statement that decided. You can add context keys such as `aws:MultiFactorAuthPresent` or `aws:RequestedRegion` to see how conditions behave, and test a policy before you attach it.

```bash
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111122223333:user/asha \
  --action-names s3:GetObject s3:PutObject \
  --context-entries ContextKeyName=aws:MultiFactorAuthPresent,ContextKeyValues=true,ContextKeyType=boolean
```

**AWS CloudTrail** shows what really happened. A denied call is recorded with an `errorCode` such as `AccessDenied` or `Client.UnauthorizedOperation`, plus an `errorMessage`, the caller's identity and the source IP address. Event history keeps 90 days of management events; for broad searches by error code, query a trail in CloudTrail Lake, Amazon Athena or CloudWatch Logs Insights.

## Removing unused access

- The **credential report** (`aws iam generate-credential-report`, then `get-credential-report`) is a CSV of every IAM user: password last used, MFA active, access keys and when each was last used and rotated.
- **Last accessed information** (Access Advisor) shows when a user, role or policy last used each service, and individual actions for some services. Remove permissions that are never used.

## Worked example

Asha gets AccessDenied reading `s3://reports-example/q3.csv`. Her CloudTrail event shows `errorCode: AccessDenied` and the message "no identity-based policy allows the s3:GetObject action". You run the simulator for her user: `s3:GetObject` is implicitly denied. Her policy allows `s3:GetObject` on `arn:aws:s3:::reports-example`, the bucket, but objects need `arn:aws:s3:::reports-example/*`. You fix the resource, re-run the simulator and see allowed.

## Try it

1. In the IAM console, open **Account settings** and review the password policy.
2. Open **Policy simulator**, choose your admin user and test `iam:CreateUser`; note which policy allows it.
3. Run `aws iam generate-credential-report` in CloudShell, then `aws iam get-credential-report --query Content --output text | base64 -d | head`.
4. Nothing to clean up: you created no resources.

## Exam tips

- Enforce MFA with a deny and `BoolIfExists` on `aws:MultiFactorAuthPresent`.
- An explicit deny anywhere wins; with no allow at all, the result is an implicit deny.
- Use roles and federation, not long-term access keys, for workloads and people.
- The policy simulator answers "would this be allowed, and by which statement"; CloudTrail answers "what happened".
- Credential reports and last accessed data find unused users, keys and permissions.

## Key terms

- **Explicit deny**: a Deny statement that matches; it overrides every allow.
- **Implicit deny**: the default when no policy allows the request.
- **Federation**: signing people in through an external identity provider who then assume roles.
- **Context key**: request information, such as source IP or MFA, that conditions test.
- **Credential report**: an account-wide CSV of IAM users and their credential status.
