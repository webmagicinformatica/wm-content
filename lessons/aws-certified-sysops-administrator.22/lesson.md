# Compliance guardrails: Region and service restrictions, Control Tower, Trusted Advisor and AWS Health

Your company must keep customer data in two Regions, and an auditor asks how you know nobody launched anything elsewhere. "We told people not to" is not an answer. You need guardrails that prevent the wrong action, checks that find what is already wrong, and notices that tell you about changes before they surprise you.

## Restricting Regions and services with SCPs

A **service control policy (SCP)** in AWS Organizations sets the maximum permissions for every account under the root or organizational unit (OU) it is attached to. SCPs never grant anything: an action still needs an IAM allow. They do not affect the management account.

To keep work in approved Regions, deny requests whose `aws:RequestedRegion` is not on your list. Some services are global and their API calls go to US East (N. Virginia), so exempt them with `NotAction`, or you will break IAM, Organizations, Route 53, CloudFront and support:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyOutsideApprovedRegions",
    "Effect": "Deny",
    "NotAction": ["iam:*", "organizations:*", "route53:*", "cloudfront:*", "sts:*", "support:*", "budgets:*"],
    "Resource": "*",
    "Condition": {"StringNotEquals": {"aws:RequestedRegion": ["eu-west-1", "eu-central-1"]}}
  }]
}
```

Check the current AWS example policy for the full list of global services before you use it. Test a new SCP on a test OU first. To block a whole service, deny its actions (for example `"Action": "sagemaker:*"`) in an SCP on the OU.

**Tag policies** in Organizations standardise tag keys and values, which helps when compliance depends on tags such as `data-classification`.

## AWS Control Tower

**AWS Control Tower** sets up and governs a multi-account **landing zone**: an organization with a Security OU (log archive and audit accounts), centralised CloudTrail and AWS Config, and an account factory for new accounts. It applies **controls** (once called guardrails):

| Control type | How it works | Example |
|---|---|---|
| Preventive | Blocks the action, implemented with SCPs or resource control policies | Disallow changes to the log archive bucket |
| Detective | Finds non-compliant resources, implemented with AWS Config rules | Detect EBS volumes that are not encrypted |
| Proactive | Checks resources before CloudFormation creates them, with hooks | Require encryption on new S3 buckets |

Controls are mandatory, strongly recommended or elective. The **Region deny control** denies access to services in Regions that your landing zone does not govern, with exemptions for global services: the managed version of the SCP above.

## AWS Config conformance packs

A **conformance pack** is a set of AWS Config rules, and optional remediation actions, deployed as one unit to an account or across an organization. AWS publishes templates such as Operational Best Practices for CIS AWS Foundations, PCI DSS and NIST. The pack reports a single compliance score and keeps evaluating continuously as resources change, which is what "continuous compliance monitoring" means on the exam.

## AWS Trusted Advisor

**AWS Trusted Advisor** inspects your account and recommends improvements in six categories: cost optimization, performance, security, fault tolerance, service limits (quotas) and operational excellence.

What you get depends on your support plan:

- **Basic Support** (and Developer Support until it ends on 1 January 2027): all service limits (quota) checks plus a few core checks: S3 bucket permissions, security groups with unrestricted ports, MFA on the root account, public EBS and RDS snapshots, and AWS STS global endpoint usage.
- **Business Support+ or higher** (Enterprise Support, Unified Operations): the full set of checks, the Trusted Advisor API, EventBridge notifications and organization-wide views. Plan names change; check the current support plans page.

Act on findings like any other alert. An open security group: remove the `0.0.0.0/0` rule for SSH and use Session Manager. Root without MFA: turn MFA on. Exposed access keys: deactivate and rotate the key, then check CloudTrail for misuse. You can refresh checks, exclude resources you accept, and on Business Support+ or higher, route check status changes to Amazon EventBridge for automation.

## AWS Health

The **AWS Health Dashboard** has two views. **Service health** shows the public status of AWS services. **Your account health** shows events that affect your resources: an EC2 instance scheduled for retirement, RDS maintenance, an expiring certificate, or an issue in an Availability Zone you use. With AWS Organizations you can turn on an **organizational view** to see events for every account.

AWS Health sends events to **Amazon EventBridge** with source `aws.health`. A rule can notify a team through Amazon SNS or start a Systems Manager Automation runbook, for example to stop and start an instance before its scheduled retirement:

```json
{
  "source": ["aws.health"],
  "detail-type": ["AWS Health Event"],
  "detail": {"service": ["EC2"], "eventTypeCategory": ["scheduledChange"]}
}
```

## Worked example

A bank needs all workloads in eu-west-1 and eu-central-1 and continuous proof of CIS controls. You enable the Region deny control in Control Tower with those two Regions, deploy the CIS conformance pack to every account, and add an EventBridge rule on AWS Health scheduled changes that opens an OpsItem. Trusted Advisor findings for open security groups are reviewed each week.

## Try it

1. Open **AWS Trusted Advisor** in the console and choose **Security**. Note which checks you can see on your support plan.
2. Open the **AWS Health Dashboard** and choose **Your account health**. Look at open and scheduled events.
3. In **Amazon EventBridge > Rules**, start creating a rule, choose AWS events, service **AWS Health**, and read the sample event. Cancel without creating it.
4. Nothing to clean up.

## Exam tips

- Restrict Regions with an SCP on `aws:RequestedRegion`, exempting global services, or with the Control Tower Region deny control.
- SCPs set limits and never grant permissions; they do not apply to the management account.
- Conformance packs give continuous compliance checks across accounts.
- Basic Support sees only the core Trusted Advisor checks; the full set needs Business Support+ or higher.
- AWS Health events reach EventBridge with source `aws.health`, ready for notifications or automation.

## Key terms

- **Landing zone**: a governed multi-account setup created by Control Tower.
- **Preventive, detective, proactive controls**: block, detect, or check before creation.
- **Conformance pack**: a deployable bundle of Config rules and remediations.
- **Trusted Advisor check**: an automated best-practice test on your account.
- **Account health**: AWS Health events that affect your own resources.
