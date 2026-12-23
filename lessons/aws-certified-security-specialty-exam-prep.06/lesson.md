# Troubleshooting authentication: CloudTrail, Identity Center and AWS Directory Service

Monday morning, three messages arrive. An engineer can't sign in to the console. A contractor signs in through the company identity provider but sees no accounts. A deployment script fails with `AccessDenied` on `sts:AssumeRole`. They feel like three different problems, but you can solve all three the same way: find the event, read what it says, and compare it with the configuration.

## Start with CloudTrail

AWS CloudTrail records sign-in and STS activity. **Event history** keeps 90 days of management events in each Region, with no setup. Useful events:

| Event | Source | What it tells you |
|---|---|---|
| `ConsoleLogin` | `signin.amazonaws.com` | `responseElements.ConsoleLogin` is `Success` or `Failure`; `errorMessage` gives the reason, such as `Failed authentication`; `additionalEventData.MFAUsed` shows whether MFA was used |
| `AssumeRole` | `sts.amazonaws.com` | Who tried to assume which role; an `errorCode` of `AccessDenied` when the trust policy didn't allow it |
| `AssumeRoleWithSAML` | `sts.amazonaws.com` | A federated sign-in through an IAM SAML provider, with the SAML subject and role |
| Identity Center sign-in events: `CredentialChallenge`, `CredentialVerification` and `UserAuthentication` | `signin.amazonaws.com` | Each password, MFA or external IdP step, and a `UserAuthentication` event only when the whole sign-in succeeds |

Two details:

- Sign-in events are recorded in a specific Region, and not always the one you work in. CloudTrail records a root user sign-in in us-east-1, us-east-2 or us-west-2. An IAM user sign-in through the global sign-in page is recorded in us-east-1 or, depending on the browser, in another Region such as us-east-2, and a sign-in through a Regional sign-in endpoint in that Region. If an event seems missing, look in those Regions.
- For a failed sign-in with a user name that doesn't exist, CloudTrail hides the name it was given, so that typed passwords aren't logged by mistake.

From CloudShell:

```bash
aws cloudtrail lookup-events \
  --region us-east-1 \
  --lookup-attributes AttributeKey=EventName,AttributeValue=ConsoleLogin \
  --max-results 5 \
  --query 'Events[].CloudTrailEvent' --output text
```

Each result is the full event as JSON. Look for `"ConsoleLogin":"Failure"` and the `errorMessage`.

## The usual causes

**An MFA problem.** The user lost the device, the clock on an authenticator app is wrong, or a policy requires `aws:MultiFactorAuthPresent` and the user signed in without MFA. `MFAUsed` in the event tells you which.

**SAML problems.** For federation through an external identity provider (IdP):

- The IdP's **signing certificate expired** or was rotated, and AWS still has the old metadata. Update the IdP metadata in the IAM SAML provider or in IAM Identity Center.
- **Wrong attribute mapping.** For IAM SAML federation, the assertion must include the `https://aws.amazon.com/SAML/Attributes/Role` attribute with the role ARN and the provider ARN, plus a `RoleSessionName`. For Identity Center, the subject (`NameID`) must match a user name in Identity Center.
- To see what the IdP sent, capture the **SAML response** in the browser's developer tools. It is Base64-encoded XML; decode it and check the attributes and the certificate.

**A permission set not provisioned.** In IAM Identity Center, the user is assigned, but the account shows nothing. Open **Permission sets**, choose the set and check its accounts. A status such as outdated or failed means the role wasn't created or updated. A common cause is a permission set that references a customer managed policy that doesn't exist in that account. Create the policy, then reprovision.

**A trust policy that doesn't trust the caller.** `AccessDenied` on `AssumeRole` usually means the role's trust policy names a different principal, requires an external ID or MFA that the caller didn't send, or doesn't allow `sts:TagSession` when the caller passes session tags. The caller also needs `sts:AssumeRole` in its own permissions when the role is in another account.

## AWS Directory Service

When users live in Active Directory, the directory itself can be the problem. AWS Directory Service offers three options:

| Option | What it is | Trusts with on-premises AD | Good for |
|---|---|---|---|
| AWS Managed Microsoft AD | A real Microsoft AD run by AWS | Yes, one-way or two-way | AD-aware workloads in AWS, or extending an on-premises forest |
| AD Connector | A proxy that sends requests to your on-premises AD; it stores no users | No (it uses your existing AD) | Using existing on-premises users with AWS, such as IAM Identity Center |
| Simple AD | A small, basic directory compatible with some AD features | No | Simple needs only |

With AD Connector, sign-in fails when the **network path** to the on-premises domain controllers is down, or when the **service account** that AD Connector uses is locked or its password changed. With a Managed Microsoft AD trust, check the trust status, DNS forwarding between the domains and the security groups.

## Where errors show

- **The AWS access portal**: messages such as no accounts assigned, or an error after the IdP redirect.
- **The browser**: the SAML response, and the IdP's own error page.
- **Amazon Cognito**: user pools can send logs, such as message delivery errors and user activity, to CloudWatch Logs; app-side errors usually name the app client or the callback URL.

## Worked example: the contractor with no accounts

The contractor signs in at the IdP and reaches the access portal, so SAML works. But no accounts appear. You check Identity Center: the user exists and is in the `Contractors` group. The group is assigned the `ReadOnlyAudit` permission set for the `audit` account, but the set shows a failed provisioning status there. It references a customer managed policy named `audit-extra` that was never created in that account. You create the policy and reprovision. The contractor refreshes the portal and the account appears.

## Try it

1. In CloudShell, run the `lookup-events` command above.
2. Find your own latest `ConsoleLogin` and check `MFAUsed`.
3. Change the event name to `AssumeRole` and see whether any roles were assumed recently.

Nothing is created, so there is nothing to clean up.

## Exam tips

- A failed console sign-in is a `ConsoleLogin` event with `Failure` in CloudTrail; if it seems missing, check other Regions (root user sign-ins go to us-east-1, us-east-2 or us-west-2).
- An expired IdP certificate breaks every SAML sign-in at once; one user failing points to that user's mapping or MFA.
- "Assigned but sees no account" points to permission set provisioning.
- AD Connector is a proxy with no trusts; Managed Microsoft AD supports trusts with on-premises AD.

## Key terms

- **ConsoleLogin**: the CloudTrail event for a console sign-in.
- **SAML response**: the signed assertion an IdP sends to AWS.
- **Provisioning**: Identity Center creating or updating a permission set's role in an account.
- **AD Connector**: a directory proxy to on-premises Active Directory.
- **Trust**: a relationship that lets one AD domain accept users from another.
