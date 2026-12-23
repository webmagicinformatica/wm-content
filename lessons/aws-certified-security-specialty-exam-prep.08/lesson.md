# Cross-account access: role trust policies, resource policies and the confused deputy

Your security tooling runs in a central account. It needs to read logs in fifty workload accounts. A monitoring vendor also needs read access to your account. You could create IAM users with access keys in every account, but that means long-term secrets everywhere. AWS gives you two cleaner ways to cross an account boundary, and one classic trap to avoid.

## Two ways in

| | Assume a role | Resource-based policy |
|---|---|---|
| How | The caller calls `sts:AssumeRole` and gets temporary credentials for a role in the other account | The resource's policy names the other account's principal |
| Who must allow it | The role's **trust policy** in the target account, and the caller's identity policy (`sts:AssumeRole`) | The **resource policy** in the target account, and the caller's identity policy (the action) |
| Caller's own permissions | Given up for the session; only the role's permissions apply | Kept; the caller acts as itself |
| Works for | Any service | Only services that support resource-based policies |

In both cases each side has a say. The target account decides who may come in. The caller's account decides who may go out.

## The role trust policy

A trust policy is a resource-based policy on a role. It names who can assume it.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"AWS": "arn:aws:iam::444455556666:root"},
    "Action": "sts:AssumeRole",
    "Condition": {"StringEquals": {"sts:ExternalId": "vendor-7Hq2-example"}}
  }]
}
```

- **Principal** names an account (its `root` ARN means "the account, which then decides with its own IAM policies"), a specific role or user, or a service such as `lambda.amazonaws.com`.
- **Action** is `sts:AssumeRole` (or `sts:AssumeRoleWithSAML` / `sts:AssumeRoleWithWebIdentity` for federation). Add `sts:TagSession` if the caller passes session tags.
- **Condition** narrows it further: `sts:ExternalId` for third parties, `aws:PrincipalOrgID` to accept only callers from your organization, `aws:MultiFactorAuthPresent` for people.

Trusting a whole account is common for your own accounts, because the other account's admins then grant `sts:AssumeRole` to specific roles. For a third party, name their account and require an external ID.

## The confused deputy problem

A **deputy** is a service that acts on behalf of many customers, using its own permissions. Picture a vendor that monitors customers' AWS accounts. Each customer creates a role that trusts the vendor's account, and gives the vendor the role's ARN.

Now an attacker signs up with the same vendor. Instead of their own role ARN, they enter **yours**, which they guessed or found. The vendor's account is trusted by your role, so the vendor assumes it and shows your data to the attacker. The vendor has been tricked into using its power for the wrong customer. That is the **confused deputy**.

**The fix: an external ID.**

1. The vendor generates a unique external ID for each customer and shows it to that customer. The customer doesn't choose it.
2. You put it in your role's trust policy as an `sts:ExternalId` condition.
3. The vendor always passes the external ID of the customer it's working for when it calls `AssumeRole`.

The attacker's account has a different external ID, so the vendor's call with it fails against your role. An external ID is not a password; its job is to tie each role to one customer relationship.

**For AWS services as the deputy**, use `aws:SourceArn` and `aws:SourceAccount` in the resource policy. For example, an SNS topic policy that lets Amazon S3 publish event notifications should only accept them from your bucket:

```json
"Condition": {
  "ArnLike": {"aws:SourceArn": "arn:aws:s3:::example-uploads"},
  "StringEquals": {"aws:SourceAccount": "111122223333"}
}
```

Without it, another account's bucket could be pointed at your topic.

## When a resource policy is better

Choose a resource-based policy when:

- The caller needs to use **its own** permissions at the same time, such as copying objects from its bucket into yours. With a role, it would have only the role's permissions.
- You want no role switch at all, for example a Lambda function in one account writing to an SQS queue in another.

Services that support resource-based policies include Amazon S3, AWS KMS, Amazon SQS, Amazon SNS, AWS Lambda, AWS Secrets Manager, Amazon ECR and Amazon EventBridge event buses. The "AWS services that work with IAM" page lists the rest.

## Sharing with your whole organization

Instead of listing every account ID, use `aws:PrincipalOrgID`:

```json
{
  "Sid": "OrgReadOnly",
  "Effect": "Allow",
  "Principal": "*",
  "Action": "s3:GetObject",
  "Resource": "arn:aws:s3:::example-shared-artifacts/*",
  "Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-a1b2c3d4e5"}}
}
```

New accounts in the organization get access automatically, and an account that leaves loses it. `aws:PrincipalOrgPaths` narrows this to particular OUs. Callers still need an identity policy that allows the action.

## Worked example

A vendor asks for read-only access. You create role `vendor-readonly` with the trust policy above (their account `444455556666`, the external ID they gave you), attach `ReadOnlyAccess` or a narrower policy, and send them the role ARN. Their service calls `AssumeRole` with your external ID. An attacker using the same vendor has a different external ID, so their request for your role is denied.

## Try it

1. In the IAM console, choose **Roles > Create role**.
2. Trusted entity type: **AWS account**, then **Another AWS account**, account ID `444455556666`. Tick **Require external ID** and enter `demo-external-id`.
3. Choose **Next** twice without adding permissions and stop at the review page. Read the generated trust policy.
4. Choose **Cancel** so nothing is created.

## Exam tips

- A third party that assumes a role in many customers' accounts: require **`sts:ExternalId`** in the trust policy.
- An AWS service writing to your resource (S3 to SNS, CloudTrail to S3): use **`aws:SourceArn`** and **`aws:SourceAccount`**.
- "Share with every account in our organization, including future ones" points to **`aws:PrincipalOrgID`**.
- Cross-account access needs both sides: the target's trust or resource policy, and the caller's identity policy.
- If the caller must keep its own permissions, choose a resource-based policy over a role.

## Key terms

- **Trust policy**: the resource-based policy on a role that says who can assume it.
- **External ID**: a value that ties a third party's role assumption to one customer.
- **Confused deputy**: a trusted service tricked into acting for the wrong party.
- **aws:SourceArn / aws:SourceAccount**: condition keys that limit which resource or account a service acts for.
- **aws:PrincipalOrgID**: matches callers from accounts in one AWS Organizations organization.
