# AWS Config remediation at scale: custom rules, automatic remediation and organization conformance packs

A developer in one of your sixty accounts makes an S3 bucket publicly readable to share a file quickly. AWS Config notices within minutes and marks the bucket non-compliant, but nothing else happens until someone reads a report next week. Detection without action leaves the risk open. With remediation, the same rule calls an automation that closes the bucket again, and an organization conformance pack makes that happen in every account.

## Rule types and when they run

- **Managed rules**: rules AWS writes and maintains, such as `s3-bucket-public-read-prohibited`. Start here.
- **Custom Lambda rules**: your own Lambda function evaluates the resource and reports compliance. Use them for logic that needs code or other API calls.
- **Custom policy rules**: written in **AWS CloudFormation Guard**, a policy language, with no function to maintain.

A rule is evaluated in one or both of these ways:

- **Configuration change**: when a resource in scope is created, changed or deleted.
- **Periodic**: on a schedule, such as every 24 hours, for checks that do not depend on a change.

Some rules also support **proactive evaluation**: you check a resource configuration before it is deployed, for example from a pipeline or a CloudFormation hook, instead of only after it exists.

## Remediation with Systems Manager Automation

A **remediation action** attaches a **Systems Manager Automation document** (a runbook) to a rule. AWS provides many, such as `AWS-DisableS3BucketPublicReadWrite` and `AWS-EnableS3BucketEncryption`, and you can write your own.

- **Parameters**: pass the non-compliant resource's ID with `RESOURCE_ID`, and fixed values as static parameters.
- **Automation assume role**: an IAM role the runbook uses to make the change. It needs only the permissions the fix requires, and a trust policy for Systems Manager.
- **Retries**: how many automatic attempts, and how many seconds apart.
- **Rate limits**: execution controls that cap how many remediations run at once and stop when too many fail.

```json
[{
  "ConfigRuleName": "s3-bucket-public-read-prohibited",
  "TargetType": "SSM_DOCUMENT",
  "TargetId": "AWS-DisableS3BucketPublicReadWrite",

  "Automatic": true,
  "MaximumAutomaticAttempts": 3,
  "RetryAttemptSeconds": 60,

  "Parameters": {
    "S3BucketName": { "ResourceValue": { "Value": "RESOURCE_ID" } },
    "AutomationAssumeRole": { "StaticValue": { "Values": ["arn:aws:iam::111122223333:role/ConfigRemediationRole"] } }
  }
}]
```

Save it as `remediation.json` and apply it with `aws configservice put-remediation-configurations --remediation-configurations file://remediation.json`.

## Manual or automatic

- **Manual remediation**: someone chooses **Remediate** on a non-compliant resource in the console. Good for changes that could break things.
- **Automatic remediation**: Config runs the runbook as soon as the resource is non-compliant.

Automatic remediation changes production resources without a person looking. Before turning it on widely, test it in a few accounts, check that the role has only the permissions it needs, and confirm that no legitimate resource will be "fixed" by mistake. Some buckets, such as a public website bucket, may need an exception.

## Across an organization

From the management account or a **delegated administrator** account for Config, you can deploy:

- **Organization Config rules**: one rule deployed to every account (or all but some).
- **Organization conformance packs**: a set of rules and remediation actions, written as a YAML template, deployed to every account in the organization. Accounts that join later get them too.

An **aggregator** collects configuration and compliance data from many accounts and Regions into one view, so the security team can see which accounts are non-compliant without signing in to each.

## Events and other kinds of drift

Config sends a **Config Rules Compliance Change** event to **Amazon EventBridge** whenever a resource's compliance changes. A rule on that event can notify a chat channel, open an OpsItem or start a custom fix that a runbook cannot do.

Config is not the only way to restore a desired state:

- **Systems Manager State Manager** re-applies a configuration, such as an agent's settings, on a schedule.
- **Auto Scaling** replaces instances that fail health checks rather than repairing them.

## Keeping Config costs under control

Config charges per configuration item recorded and per rule evaluation. Record **only the resource types you need**, and use **periodic recording** (once a day) instead of continuous recording for resource types that change often but do not need instant detection. Check the current pricing page for the details.

## A worked example

The security team uses a delegated administrator account to deploy an organization conformance pack with `s3-bucket-public-read-prohibited` and an automatic remediation that runs `AWS-DisableS3BucketPublicReadWrite`. A developer makes a bucket public; within minutes it turns non-compliant, the runbook removes public access, and a later evaluation marks it compliant. An EventBridge rule posts each compliance change to the team's chat channel, and the aggregator shows the history across all accounts.

## Try it

1. In AWS Config (with recording turned on), add the managed rule **s3-bucket-public-read-prohibited**.
2. Open the rule, choose **Actions > Manage remediation**, pick **AWS-DisableS3BucketPublicReadWrite**, keep **Manual remediation**, and set the bucket name parameter to the resource ID.
3. View the rule's results and, for a test bucket you own, run the remediation.
4. Clean up: delete the remediation action, the rule and the test bucket.

## Exam tips

- Fix non-compliant resources automatically: a Config rule with an **SSM Automation remediation** and an **automation assume role**.
- The same rules and fixes in every account, including new ones: an **organization conformance pack** from a delegated administrator.
- One central view of compliance: a Config **aggregator**.
- Custom logic without managing Lambda: a **Guard custom policy rule**.
- Reduce Config cost: record fewer resource types or use **periodic recording**.

## Key terms

- **Remediation action**: an Automation runbook attached to a Config rule.
- **Conformance pack**: a deployable set of Config rules and remediations.
- **Aggregator**: a Config resource that collects data from many accounts and Regions.
- **Proactive evaluation**: checking a configuration before the resource is deployed.
