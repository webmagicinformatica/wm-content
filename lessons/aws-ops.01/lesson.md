# AWS Config: recording, rules, conformance packs, aggregators and remediation

An auditor asks: "Was versioning on for this bucket last March? Who changed this security group, and what did it look like before?" CloudTrail tells you who called which API. **AWS Config** tells you what each resource looked like, at every point in time, and whether that configuration met your rules. It can also put things right automatically.

## Recording: the foundation

The **configuration recorder** watches the resource types you choose in one account and one Region.

- Every time a recorded resource changes, Config stores a **configuration item (CI)**: the resource's settings, its relationships (for example, which security groups an instance uses) and metadata.
- The CIs over time form the resource's **configuration history**, shown in the console as a **timeline**.
- You can record all supported resource types or only the ones you need, and choose **continuous** recording or **daily** (periodic) recording for lower volume.
- The **delivery channel** sends configuration snapshots and history files to an **Amazon S3 bucket**, and can send change notifications to an **Amazon SNS topic**.

Config is Regional. To cover your estate, turn it on in every account and Region you use; AWS Control Tower and StackSets can do this for you.

## Rules: is it compliant?

A **Config rule** evaluates resources and marks each one **COMPLIANT** or **NON_COMPLIANT**.

- **Managed rules** are written by AWS. Examples: `s3-bucket-versioning-enabled`, `restricted-ssh`, `required-tags`, `encrypted-volumes`.
- **Custom rules** are your own logic, written as a Lambda function or as a **Guard** policy (a custom policy rule, no Lambda needed).
- **Triggers**: a rule runs on **configuration changes** to resources in scope, **periodically** (for example every 24 hours), or both.

## Conformance packs

A **conformance pack** is a set of Config rules and remediation actions, written as one YAML template and deployed as a single unit. AWS publishes sample packs mapped to frameworks such as CIS benchmarks or operational best practices. You can deploy a pack to one account, or as an **organization conformance pack** to every account from the management account or a delegated administrator. The pack reports one compliance score for the whole set.

Use a single rule for one specific check; use a conformance pack when you need a consistent, versioned set of checks everywhere.

## Aggregators: one view of many accounts

An **aggregator** collects configuration and compliance data from many accounts and Regions into one account, usually a security tooling account. It can include every account in your organization automatically. An aggregator is a **read-only view**: it does not deploy rules or fix anything.

## Remediation

A rule can have a **remediation action**: an **AWS Systems Manager Automation document** that fixes the resource.

- **Manual**: someone chooses **Remediate** in the console.
- **Automatic**: Config runs the document when a resource becomes non-compliant, with a retry limit.
- The document runs with an **automation role** (`AutomationAssumeRole`) that has just the permissions the fix needs.

## Worked example: versioning on every bucket

```bash
aws configservice put-config-rule --config-rule '{
  "ConfigRuleName": "s3-bucket-versioning-enabled",
  "Source": {"Owner": "AWS", "SourceIdentifier": "S3_BUCKET_VERSIONING_ENABLED"},
  "Scope": {"ComplianceResourceTypes": ["AWS::S3::Bucket"]}
}'
```

Then attach automatic remediation with the AWS-owned document `AWS-ConfigureS3BucketVersioning`, saved as `remediation.json`:

```json
[
  {
    "ConfigRuleName": "s3-bucket-versioning-enabled",
    "TargetType": "SSM_DOCUMENT",
    "TargetId": "AWS-ConfigureS3BucketVersioning",
    "Parameters": {
      "AutomationAssumeRole": {"StaticValue": {"Values": ["arn:aws:iam::111122223333:role/config-remediation"]}},
      "BucketName": {"ResourceValue": {"Value": "RESOURCE_ID"}},
      "VersioningState": {"StaticValue": {"Values": ["Enabled"]}}
    },
    "Automatic": true,
    "MaximumAutomaticAttempts": 3,
    "RetryAttemptSeconds": 60
  }
]
```

```bash
aws configservice put-remediation-configurations --remediation-configurations file://remediation.json
```

Someone creates a bucket without versioning. Config records the new bucket, the rule marks it NON_COMPLIANT, the automation turns versioning on, and the next evaluation marks it COMPLIANT. The bucket's timeline shows each step.

## Cost

Config charges per configuration item recorded and per rule evaluation (conformance pack evaluations are charged too). Recording every resource type continuously in a busy account can add up, so record what you need and check the current AWS Config pricing page.

## Try it

Read-only, in CloudShell (us-east-1):

1. See whether a recorder exists: `aws configservice describe-configuration-recorders`. An empty list means Config is off in this Region.
2. If it is on, list rule compliance: `aws configservice describe-compliance-by-config-rule`.
3. Read a bucket's history: `aws configservice get-resource-config-history --resource-type AWS::S3::Bucket --resource-id <bucket-name> --limit 3`.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "What did this resource look like last month?" points to **Config history**; "who made the API call?" points to **CloudTrail**.
- "Deploy the same set of rules and remediations to every account" points to an **organization conformance pack**; "see compliance across all accounts and Regions in one place" points to an **aggregator**.
- Automatic remediation uses **Systems Manager Automation** documents and needs an automation role.
- Config is Regional; it must be on in each account and Region you want covered. Other services, such as Firewall Manager and Security Hub controls, depend on it.

## Key terms

- **Configuration item (CI)**: a point-in-time record of a resource's configuration.
- **Configuration recorder**: the component that records CIs for chosen resource types.
- **Delivery channel**: where Config sends snapshots and history (S3) and notifications (SNS).
- **Config rule**: a check that marks resources compliant or non-compliant.
- **Conformance pack**: rules and remediations deployed as one unit.
- **Aggregator**: a multi-account, multi-Region read-only view of Config data.
