# Security controls across accounts and Regions: Security Hub central configuration, Control Tower controls and automated response

Your organization creates a new AWS account every week. Each one should block public S3 buckets, turn on threat detection in every Region, report its security findings to one place, and fix the most common problems without anyone opening a ticket. Doing that by hand in each account and Region does not scale and always misses something. The answer is to layer controls at the organization level so every account, including next week's, inherits them.

## Four layers of control

| Layer | Purpose | Examples |
|---|---|---|
| **Preventive** | Stop a bad action before it happens | Service control policies (SCPs), resource control policies (RCPs), declarative policies |
| **Proactive** | Check a resource before it is deployed | CloudFormation Hooks, Control Tower proactive controls |
| **Detective** | Find problems that already exist | AWS Config rules, Security Hub controls |
| **Responsive** | Fix or contain what was found | EventBridge rules, Lambda, Step Functions, Systems Manager Automation |

- **SCPs** limit what principals in member accounts can do. **RCPs** limit what can be done to resources, such as S3 buckets or KMS keys, from any principal. **Declarative policies** enforce a service configuration, such as blocking public sharing of AMIs, across accounts.
- **Proactive** controls catch non-compliant resources in a template before they exist.
- **Detective** controls are the safety net for everything the first two missed.

## AWS Security Hub with central configuration

In AWS Organizations, register a **delegated administrator** account for Security Hub, usually a security tooling account. With **central configuration**, the administrator creates **configuration policies** that say whether Security Hub is on, which **standards** are enabled (for example AWS Foundational Security Best Practices) and which controls are turned off or customised. Each policy is associated with the root, an **OU** or a specific account.

- Policies apply to the home Region and the **linked Regions** you choose.
- **Cross-Region aggregation** brings findings from linked Regions into the home Region.
- **New accounts** that join an OU get that OU's policy automatically.

In the console, the standards-and-controls features described here may appear under **Security Hub CSPM**; check the current documentation for naming.

## AWS Control Tower controls

AWS Control Tower applies controls to OUs in a landing zone:

- **Mandatory** controls are always on.
- **Strongly recommended** controls follow AWS best practice.
- **Elective** controls are for specific needs.

Each control is implemented as an SCP or RCP (preventive), a Config rule (detective) or a CloudFormation Hook (proactive). The **AWS Control Catalog** lists available controls across these services with their objectives and frameworks.

## Automated response

- **Security Hub automation rules** update or suppress findings automatically when they match criteria, for example lowering the severity of a finding on a test account or suppressing a known, accepted risk.
- **EventBridge rules** on Security Hub findings (and on GuardDuty and other services) start a Lambda function, a Step Functions workflow or a **Systems Manager Automation** runbook.
- **Automated Security Response on AWS** is an AWS solution with ready-made remediations for common Security Hub controls, deployed across accounts.

```json
{
  "source": ["aws.securityhub"],
  "detail-type": ["Security Hub Findings - Imported"],
  "detail": {
    "findings": {
      "Severity": { "Label": ["CRITICAL", "HIGH"] },
      "Workflow": { "Status": ["NEW"] }
    }
  }
}
```

## Systems Manager across accounts

**Quick Setup** configures Systems Manager features, such as patching and the agent, across an organization's accounts and Regions. **Automation** runbooks can run in multiple accounts and Regions at once, with concurrency and error limits, to apply a fix everywhere.

## Threat detection everywhere

**Amazon GuardDuty**, **Amazon Inspector**, **Amazon Macie** and **Amazon Detective** each support a delegated administrator in AWS Organizations and **auto-enable** for new member accounts. Turn them on per Region from the administrator so no account is left out.

## Defense in depth for a workload

No single control is enough. In front of a public web application, combine:

- **AWS Certificate Manager** certificates for TLS on the load balancer or CloudFront;
- **AWS WAF** to filter web requests and **AWS Shield** for DDoS protection;
- **security groups** on each resource and **network ACLs** on subnets;
- **AWS Network Firewall** for stateful inspection of VPC traffic.

## A worked example

The security team owns a tooling account that is the delegated administrator for Security Hub, GuardDuty and Inspector. A Security Hub configuration policy on the Workloads OU enables the foundational best practices standard in every linked Region. Control Tower applies strongly recommended controls to the same OU, and an RCP blocks access to S3 buckets from outside the organization. An EventBridge rule on new high and critical findings for public S3 buckets runs an Automation runbook that turns on Block Public Access for the bucket and notifies the account owner.

## Try it

1. In a single test account, open AWS Security Hub and turn it on with the **AWS Foundational Security Best Practices** standard.
2. After the first checks run, open **Controls** and pick one failed control to read its remediation guidance.
3. Create an **automation rule** that suppresses findings for a resource tag such as `env=sandbox`.
4. Clean up: delete the automation rule and disable Security Hub if you turned it on only for this test.

## Exam tips

- Turn on standards and controls in every account and Region, including new ones: Security Hub **central configuration** from a delegated administrator.
- Stop an action before it happens: **SCPs, RCPs or declarative policies**; check templates before deployment: **proactive controls**.
- Change or suppress findings automatically: **Security Hub automation rules**; fix them: **EventBridge to Automation or Lambda**.
- GuardDuty, Inspector, Macie and Detective in all accounts: **delegated administrator with auto-enable**.

## Key terms

- **Configuration policy**: a Security Hub policy that sets standards and controls for OUs or accounts.
- **Delegated administrator**: a member account trusted to manage a service for the organization.
- **Resource control policy (RCP)**: an Organizations policy limiting access to resources.
- **Defense in depth**: several independent layers of security controls.
