# Tags for security and governance: tag policies, grouping and cost centres

An alert fires on an EC2 instance at two in the morning. Who owns it? Is it production? Does it hold customer data? If the answers are in the instance's tags, the on-call engineer knows in seconds. If one team writes `env=prod`, another `Environment=Production` and a third nothing at all, nobody knows. Tags are labels, but in a large AWS estate they drive ownership, access control, compliance checks and cost reports, so they need a standard and enforcement.

## A tagging strategy

A **tag** is a key and a value attached to a resource. Agree a small set of required keys and the allowed values:

| Key | Example values | Used for |
|---|---|---|
| `Owner` | `team-payments` | Who to call about an alert |
| `Environment` | `prod`, `nonprod`, `sandbox` | Different rules and alerts per environment |
| `CostCenter` | `CC-1001` | Cost allocation and chargeback |
| `DataClassification` | `public`, `internal`, `confidential` | Which data protection controls apply |

Write the standard down, including exact spelling and capitalisation. Tag keys and values are case-sensitive, so `Environment` and `environment` are different keys.

## Tag policies

A **tag policy** is an AWS Organizations management policy that standardises tags across accounts. For each key it can set:

- The exact capitalisation of the key.
- The allowed values.
- **Enforcement** for chosen resource types: tagging operations on those types that don't follow the policy are blocked.

```json
{
  "tags": {
    "costcenter": {
      "tag_key": { "@@assign": "CostCenter" },
      "tag_value": { "@@assign": ["CC-1001", "CC-1002"] },
      "enforced_for": { "@@assign": ["ec2:instance"] }
    }
  }
}
```

The important limit: a tag policy checks tags that are **used**. It does **not** stop a resource being created without the tag. A newer setting, `report_required_tag_for`, marks a key as required for chosen resource types, so compliance reports show missing tags and CloudFormation, Terraform or Pulumi checks can warn or fail a deployment. A direct API or console call with no `CostCenter` tag still succeeds.

## Require tags at creation with an SCP

To make a tag mandatory, use an SCP with the `aws:RequestTag` condition key. This denies launching an instance unless the request includes a `CostCenter` tag:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "RequireCostCenterOnInstances",
      "Effect": "Deny",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": { "Null": { "aws:RequestTag/CostCenter": "true" } }
    }
  ]
}
```

`Null` set to `true` means "the tag is missing from the request". A developer who launches an instance without the tag gets an access denied error. Test SCPs like this on a test OU first, because each service supports tag-on-create differently.

## Where tags work for you

- **ABAC (attribute-based access control)**: IAM policies compare `aws:PrincipalTag` with `aws:ResourceTag`, so a developer tagged `Project=blue` can manage only resources tagged `Project=blue`. Protect those tags: deny `ec2:CreateTags` and `ec2:DeleteTags` on them for everyone but administrators, or users can change a tag to gain access.
- **AWS Config**: the managed rule **required-tags** finds resources missing required tags, after they exist.
- **Resource Groups**: tag-based groups let you see and operate on everything tagged `Environment=prod`, for example with Systems Manager.
- **Cost allocation**: activate tags such as `CostCenter` as cost allocation tags in the Billing console to see costs by team.

## Tags are not secrets

Tags are visible to many people and tools: anyone with read or describe permissions, billing reports and many logs. They aren't encrypted as secrets. **Never put sensitive data in tags**, such as passwords, personal data or customer names. Use a classification (`confidential`), not the data itself.

## Worked example

A company wants every new EC2 instance to carry a valid `CostCenter`:

1. A tag policy on the root sets the key spelling `CostCenter`, the list of valid values, and enforcement for `ec2:instance`, so a wrong value is rejected.
2. An SCP on the Workloads OU denies `ec2:RunInstances` when `aws:RequestTag/CostCenter` is missing, so the tag is required.
3. The Config rule required-tags reports older instances that were created before the rules.
4. Finance activates `CostCenter` as a cost allocation tag.

## Try it

In CloudShell (us-east-1). SNS topics cost nothing to create.

1. Create a tagged topic:
   ```bash
   aws sns create-topic --name tag-demo --tags Key=Owner,Value=team-a Key=Environment,Value=dev
   ```
2. Find it by tag:
   ```bash
   aws resourcegroupstaggingapi get-resources --tag-filters Key=Environment,Values=dev --query 'ResourceTagMappingList[].ResourceARN'
   ```
3. Clean up, using the ARN from step 1: `aws sns delete-topic --topic-arn arn:aws:sns:us-east-1:111122223333:tag-demo`.

## Exam tips

- Tag policies standardise keys and values and can block non-compliant tagging, but they **don't require** a tag. To require one at creation, use an SCP (or IAM policy) with `aws:RequestTag` and a `Null` condition.
- "Find existing resources without required tags" points to the AWS Config **required-tags** rule.
- In ABAC, protect the tags that grant access, or users can retag resources to reach them.
- Never store secrets or personal data in tags.

## Key terms

- **Tag**: a key-value label on a resource.
- **Tag policy**: an Organizations policy that standardises tag keys and values.
- **`aws:RequestTag`**: the condition key for tags sent in a request.
- **`aws:ResourceTag`**: the condition key for tags already on a resource.
- **Cost allocation tag**: a tag activated so costs can be reported by its value.
