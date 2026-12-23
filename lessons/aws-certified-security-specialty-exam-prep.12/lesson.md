# Resource control policies, declarative policies and AI service opt-out policies

Your SCPs stop your own people from doing risky things. But what about someone outside your organization? A developer adds a bucket policy that lets a partner account read data, and no SCP can stop that, because the partner's principals are not in your organization. And what about a setting such as "IMDSv2 by default" that you want fixed everywhere, whatever any administrator does later? AWS Organizations has more policy types for exactly these jobs.

## Resource control policies (RCPs)

A **resource control policy** sets the maximum permissions on **resources** in your member accounts, whoever the caller is. It was added to AWS Organizations in November 2024.

- It applies to requests from **any** principal, including principals in other AWS accounts.
- At launch it covered Amazon S3, AWS STS, AWS KMS, Amazon SQS and AWS Secrets Manager. Check the AWS Organizations documentation for the current list of supported services.
- Like SCPs, RCPs **never grant** access, are inherited down the tree, and don't affect the management account or service-linked roles.
- AWS attaches `RCPFullAWSAccess` everywhere when you enable RCPs. You write deny statements on top of it.

The short way to remember the difference:

| Policy | Caps | Typical use |
|---|---|---|
| SCP | Your **principals** (users and roles in your accounts) | Deny leaving the organization, restrict Regions |
| RCP | Your **resources** (buckets, keys, queues, secrets) | Only identities from your organization may use your data |

### Worked example: a data perimeter

A **data perimeter** means only trusted identities can reach your trusted resources. This RCP denies access to S3, SQS, KMS, Secrets Manager and role assumption unless the caller belongs to your organization or is an AWS service:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceOrgIdentities",
      "Effect": "Deny",
      "Principal": "*",
      "Action": ["s3:*", "sqs:*", "kms:*", "secretsmanager:*", "sts:AssumeRole"],
      "Resource": "*",
      "Condition": {
        "StringNotEqualsIfExists": { "aws:PrincipalOrgID": "o-exampleorgid" },
        "BoolIfExists": { "aws:PrincipalIsAWSService": "false" }
      }
    }
  ]
}
```

Now, if a developer writes a bucket policy that allows a partner account, the partner's request is still denied, because the partner is not in `o-exampleorgid`. The bucket policy can't override the RCP. If you have a real partner, add a reviewed exception, for example with a condition on their account ID.

## Declarative policies

A **declarative policy** (December 2024) sets a service **configuration** across the organization and keeps it set. You state the result you want, and AWS enforces it in the service itself.

The first service supported was Amazon EC2. Examples:

- **IMDSv2 by default** for new instances.
- **Block public sharing of AMIs** (Amazon Machine Images).
- **VPC Block Public Access**, which stops internet traffic to and from VPCs.
- Block public access for EBS snapshots, and control serial console access and allowed images.

Why not just use an SCP? An SCP blocks API calls, so you must know every API that could change the setting. A declarative policy fixes the setting itself, keeps working when AWS adds new APIs, and administrators in member accounts can't change it. You can also show users a custom error message that tells them who to contact.

## AI services opt-out policies

Some AWS AI services can store and use the content they process to improve the service. An **AI services opt-out policy** tells AWS not to do that, for every account in the organization at once. A policy that opts out of all AI services looks like this:

```json
{
  "services": {
    "default": {
      "opt_out_policy": { "@@assign": "optOut" }
    }
  }
}
```

Attach it to the root and every current and future account is opted out. This is the answer when a question says "stop AWS using our content to improve its AI services".

## Two more management policies

- **Tag policies** standardise tag keys, values and capitalisation, and can block non-compliant tagging on the resource types you choose.
- **Backup policies** deploy AWS Backup plans to accounts across the organization.

## Try it

You need an organization's management account (Organizations has no charge). Use CloudShell in us-east-1.

1. Find your root ID and enable the AI opt-out policy type:
   ```bash
   ROOT=$(aws organizations list-roots --query 'Roots[0].Id' --output text)
   aws organizations enable-policy-type --root-id $ROOT --policy-type AISERVICES_OPT_OUT_POLICY
   ```
2. Save the opt-out JSON above as `optout.json`, then create and attach it:
   ```bash
   aws organizations create-policy --name ai-opt-out-all --type AISERVICES_OPT_OUT_POLICY --description "Opt out of all AI services" --content file://optout.json
   aws organizations attach-policy --policy-id p-examplepolicy --target-id $ROOT
   ```
3. Open Organizations > Policies > AI services opt-out policies and view the effective policy of an account.
4. Clean up: `aws organizations detach-policy`, then `delete-policy` with the same IDs, and disable the policy type with `disable-policy-type` if you don't need it.

## Exam tips

- "Stop principals **outside** the organization from accessing our S3 buckets or KMS keys, whatever the resource policy says" points to an **RCP** with `aws:PrincipalOrgID`. An SCP can't do it, because it only limits your own principals.
- SCPs cap your principals; RCPs cap your resources. Neither grants permissions, and neither affects the management account.
- "Enforce IMDSv2 or block public AMI sharing across all accounts, even for administrators, with least effort" points to a **declarative policy**.
- "Prevent AWS from using our content to improve AI services" points to an **AI services opt-out policy**, not an SCP.

## Key terms

- **Resource control policy (RCP)**: a maximum-permissions guardrail on resources in member accounts.
- **Data perimeter**: controls that let only trusted identities reach trusted resources from expected networks.
- **`aws:PrincipalOrgID`**: the condition key that holds the caller's organization ID.
- **Declarative policy**: an organization policy that sets and keeps a service configuration.
- **AI services opt-out policy**: a management policy that stops AWS AI services storing or using your content to improve services.
