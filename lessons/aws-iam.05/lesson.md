# IAM Access Analyzer: external access, unused access and policy checks

Three questions every security team gets asked, usually in an audit: Which of our resources can someone outside the company reach? Which permissions has nobody used in months? And how do we stop a too-broad policy before it ships? Reading hundreds of policies by hand doesn't answer any of them reliably. IAM Access Analyzer does, using automated reasoning over your policies.

## The zone of trust

An **analyzer** has a **zone of trust**: either your **account** or your whole **organization** (created in the management account or a delegated administrator account). Anything that grants access to a principal outside that zone is reported as a **finding**.

## External access findings

An **external access analyzer** reads resource-based policies and reports resources that are shared outside the zone of trust, including public access. Supported resource types include:

- Amazon S3 buckets (and their access points)
- IAM roles (through their trust policies)
- AWS KMS keys
- AWS Lambda functions and layers
- Amazon SQS queues and Amazon SNS topics
- AWS Secrets Manager secrets
- and more, such as Amazon EBS and Amazon RDS snapshots and Amazon ECR repositories (see the documentation for the current list)

Each finding shows the resource, the **external principal** (an account, a user, a service, or "public"), the actions it can perform and the condition, if any. External access analysis is offered at no additional charge. An analyzer works in one Region, so create one in each Region you use.

When you change a policy, the analyzer re-checks the resource. Findings have three statuses: **Active**, **Archived** (expected, reviewed) and **Resolved** (the access no longer exists).

## Internal access findings

Not every risk comes from outside. **Internal access** analysis lets you choose critical resources, such as an S3 bucket of customer data, and shows which IAM users and roles **inside** your account or organization can reach them, taking organization guardrails into account. It is a paid feature; check the current documentation for supported resource types and pricing.

## Unused access findings

An **unused access analyzer** looks at IAM users and roles and reports:

- **Unused roles**: no activity in the tracking period you choose.
- **Unused access keys** and **unused passwords**.
- **Unused permissions**: services and actions granted but not used.

For unused permissions it can recommend a smaller policy. Unused access analysis is a **paid** feature, charged by the number of IAM roles and users analyzed; check the current pricing page.

## Policy checks

Access Analyzer also helps **before** a policy is deployed:

- **Policy validation** runs automatically in the IAM policy editor and through the `ValidatePolicy` API. It reports **errors** (invalid syntax or actions), **security warnings** (for example, `iam:PassRole` with a wildcard resource), **warnings** and **suggestions**.
- **Policy generation** builds a least-privilege policy for a role or user from its activity in a CloudTrail trail.
- **Custom policy checks** answer yes or no questions about a policy, ideal in CI/CD pipelines:
  - `check-no-new-access`: does this new version grant anything the old (or a reference) policy didn't?
  - `check-access-not-granted`: does this policy grant any of these sensitive actions, such as `iam:CreateUser` or `kms:Decrypt`?
  - `check-no-public-access`: would this resource policy make the resource public?

Custom policy checks are charged per check; check the current pricing page.

## Archive rules

Some findings are expected: a role that a partner account is meant to assume, a bucket shared with your backup account. An **archive rule** filters findings by criteria (for example, principal account `444455556666` on IAM roles) and archives matching findings automatically, now and in the future. That keeps the Active list for things that need a decision.

## Worked example

A team shares an S3 bucket with a vendor and creates a role that a monitoring partner assumes. The organization-wide external access analyzer reports both. You confirm the partner role is expected and add an archive rule for the partner's account ID. The bucket finding shows `Principal: *` with no condition, so it is public by mistake. You fix the bucket policy and the finding moves to Resolved. Meanwhile, in the pipeline, a pull request adds `"Action": "*"` to a role. `check-access-not-granted` fails the build because the policy now grants `iam:CreateUser`. The unused access analyzer shows three roles unused for months; you remove them.

```bash
aws accessanalyzer check-access-not-granted \
  --policy-document file://role-policy.json \
  --access '[{"actions": ["iam:CreateUser", "iam:PassRole"]}]' \
  --policy-type IDENTITY_POLICY
```

The result is `PASS` or `FAIL`, with reasons.

## Try it

1. In the IAM console, open **Access Analyzer** (under Access reports or its own heading; console names may differ) and choose **Create analyzer**.
2. Choose **External access analysis**, zone of trust **Current account**, name `demo-analyzer`, and create it.
3. Wait a few minutes and open **Findings**. Read any finding: resource, external principal, actions.
4. Clean up: open **Analyzers**, select `demo-analyzer` and delete it.

## Exam tips

- "Find resources shared with accounts outside our organization" points to an **external access analyzer** with the **organization** as the zone of trust.
- "Find roles and permissions nobody uses" points to an **unused access analyzer** (paid), not the external one.
- "Block a pipeline change that grants new permissions" points to **custom policy checks** such as `check-no-new-access`.
- Expected sharing is handled with **archive rules**, not by deleting the analyzer.
- Policy generation needs a CloudTrail trail with the activity to learn from.

## Key terms

- **Zone of trust**: the account or organization an analyzer treats as "inside".
- **Finding**: a reported access path; Active, Archived or Resolved.
- **Unused access**: roles, keys, passwords or permissions with no recent use.
- **Policy validation**: checks a policy for errors, security warnings and suggestions.
- **Custom policy check**: a pass or fail test of a policy, such as `check-no-new-access`.
- **Archive rule**: automatically archives findings that match your criteria.
