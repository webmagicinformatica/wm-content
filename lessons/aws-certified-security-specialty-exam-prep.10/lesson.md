# IAM Roles Anywhere, Amazon Verified Permissions and other authorization tools

Two problems land on your desk in the same week. A build server in your own data centre uploads artifacts to Amazon S3 using an access key that is three years old and copied into four scripts. And your developers are writing the same "can this user edit this invoice?" check by hand in every service of a web application. Neither problem is solved by writing another IAM policy. AWS has a tool for each.

## IAM Roles Anywhere: AWS credentials for servers outside AWS

Workloads inside AWS get temporary credentials from a role (an instance profile, a Lambda execution role). Servers outside AWS, such as on-premises machines, other clouds or edge devices, traditionally got long-term **access keys**. Those keys don't expire, they get copied, and they leak.

**IAM Roles Anywhere** lets those workloads get **temporary credentials** for an IAM role by proving their identity with an **X.509 certificate**, the same kind of certificate used for TLS.

The parts:

- **Trust anchor**: the certificate authority (CA) you trust. Either **AWS Private CA**, or your own CA, by uploading its certificate bundle.
- **Profile**: which roles can be assumed through Roles Anywhere, with optional session policies and a session duration.
- **Role**: an ordinary IAM role whose trust policy trusts the service principal `rolesanywhere.amazonaws.com`. Conditions can check certificate attributes, such as the subject's common name, which arrive as principal tags.
- **Credential helper**: a small AWS-provided tool (`aws_signing_helper`) on the server. It signs a request with the certificate's private key and returns temporary credentials. You can wire it into the AWS CLI and SDKs through the `credential_process` setting.

A trust policy for such a role:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "rolesanywhere.amazonaws.com"},
    "Action": ["sts:AssumeRole", "sts:TagSession", "sts:SetSourceIdentity"],
    "Condition": {
      "StringEquals": {"aws:PrincipalTag/x509Subject/CN": "build01.example.com"},
      "ArnEquals": {"aws:SourceArn": "arn:aws:rolesanywhere:us-east-1:111122223333:trust-anchor/EXAMPLE-ANCHOR-ID"}
    }
  }]
}
```

Why it beats access keys:

- Credentials are **short-lived** and refreshed automatically, so a leaked set expires.
- The private key can stay on the server (or in a hardware module) and is never sent to AWS.
- You can **revoke** a certificate by importing a certificate revocation list (CRL), or disable the trust anchor to cut off every server at once.
- CloudTrail shows the role session, and the certificate details can be logged as the source identity.

Check the current pricing page if you use AWS Private CA, because a private CA has its own charges.

## Amazon Verified Permissions: authorization inside your app

IAM decides who can call **AWS APIs**. It doesn't decide whether Alice can view invoice 42 in **your** application. That logic usually ends up as `if` statements scattered through the code, which are hard to audit and easy to get wrong.

**Amazon Verified Permissions** is a managed authorization service for your own applications. You write the rules once, in the **Cedar** policy language, and your app asks for a decision.

- **Policy store**: holds the policies and a **schema** that describes your entity types (User, Invoice, Folder) and actions.
- **Policies**: Cedar `permit` and `forbid` statements. Default deny applies, and a `forbid` overrides any `permit`, much like an explicit deny in IAM.
- **Policy templates**: one rule shape linked to many principals and resources, for "share this document with Bob" features.
- **Decision**: the app calls `IsAuthorized` with the principal, action, resource and context, and gets Allow or Deny back. Decisions can be logged for audit.

```
permit (
  principal,
  action == Action::"ViewInvoice",
  resource
) when { resource.owner == principal || principal.role == "finance" };
```

**With Amazon Cognito**: set a Cognito user pool (or another OIDC provider) as the policy store's **identity source**. The app then calls `IsAuthorizedWithToken` with the user's token, and Verified Permissions reads the user's identity and attributes from the token's claims.

## Where each tool fits

| Need | Tool |
|---|---|
| People sign in to AWS accounts and business apps | AWS IAM Identity Center |
| Code and services call AWS APIs | IAM roles and policies |
| Servers outside AWS call AWS APIs | IAM Roles Anywhere |
| Customers sign up and sign in to your app | Amazon Cognito user pools |
| What a signed-in user may do inside your app | Amazon Verified Permissions |

Cognito handles **authentication** (who you are) for an app. Verified Permissions handles **authorization** (what you may do) inside it.

## Worked example

The build server: you create a trust anchor from your company CA, a role `build-artifacts-writer` that can only `s3:PutObject` to one bucket, and a profile that allows that role. The server gets a certificate with CN `build01.example.com`. The credential helper exchanges it for temporary credentials, and you delete the old access key. The web app: you create a policy store with a schema for `User` and `Invoice`, add the Cedar policy above, connect your Cognito user pool, and replace the scattered `if` checks with one `IsAuthorizedWithToken` call.

## Try it

1. Open the IAM console, choose **Roles**, and scroll to **Roles Anywhere** (check the current console if it has moved). Read the setup page without creating a trust anchor.
2. Open the Amazon Verified Permissions console and look at the sample policy stores offered when you create one. Cancel before creating anything.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "On-premises servers use long-term access keys to call AWS" points to **IAM Roles Anywhere** with certificates from AWS Private CA or your own CA.
- Roles Anywhere needs a **trust anchor**, a **profile** and a role that trusts `rolesanywhere.amazonaws.com`.
- "Fine-grained permissions inside our application, managed centrally" points to **Amazon Verified Permissions** and Cedar, not IAM policies.
- Cognito authenticates app users; Verified Permissions authorizes their actions. Identity Center is for the workforce, not app customers.

## Key terms

- **Trust anchor**: the CA that IAM Roles Anywhere trusts to vouch for workloads.
- **Profile**: the roles and session settings available through Roles Anywhere.
- **X.509 certificate**: a signed certificate that proves a workload's identity.
- **Cedar**: the open-source policy language used by Verified Permissions.
- **Policy store**: the container for Cedar policies and the schema.
- **Identity source**: a Cognito user pool or OIDC provider whose tokens Verified Permissions accepts.
