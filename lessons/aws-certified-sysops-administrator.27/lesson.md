# Amazon Inspector and AWS Security Agent: vulnerability findings and remediation

A new critical vulnerability is announced in a common library on a Monday morning. Your manager asks two questions: which of our instances, container images and functions use it, and when will they be fixed? Amazon Inspector answers the first question continuously. Patch Manager, image pipelines and automation answer the second. AWS Security Agent adds AI-driven security reviews and penetration tests of your own applications.

## Amazon Inspector

**Amazon Inspector** scans your workloads for known software vulnerabilities (CVEs) and unintended network exposure. Once activated, it scans continuously and rescans when a new vulnerability is published or the workload changes.

| Resource | How Inspector scans it |
|---|---|
| **Amazon EC2** | Agent-based, using the SSM Agent on managed instances, or agentless, by scanning EBS snapshots of instances that are not managed |
| **Amazon ECR** images | Enhanced scanning on push and continuously while the image is in use |
| **AWS Lambda** functions | Standard scanning of package dependencies; code scanning of your own function code |

Each finding includes the affected resource, the package and the fixed version, and an **Inspector risk score** that adjusts the CVSS base score for your environment, for example lower when the instance is not reachable from the internet. Network reachability findings show ports open to the internet through security groups, route tables and gateways.

For an organization, choose a **delegated administrator** account, activate Inspector for all members and turn on automatic activation for new accounts. **Suppression rules** hide findings you have accepted, such as a vulnerability in a package that a test image never runs.

## Remediating Inspector findings

| Finding on | Fix |
|---|---|
| EC2 operating system package | Run **Patch Manager** (`AWS-RunPatchBaseline`) on the instances, or bake a patched AMI with EC2 Image Builder and roll it out with an instance refresh |
| ECR container image | Rebuild the image from an updated base image, push it, and redeploy the service; delete or stop using the old image |
| Lambda dependency | Update the package version or layer, then deploy a new function version |

Inspector closes a finding automatically when a rescan shows the fixed version.

## AWS Security Agent

**AWS Security Agent** (now part of AWS Continuum; penetration testing generally available since March 2026) is an AI agent for application security. It can review designs and code against your organization's security requirements, build threat models, and run **on-demand penetration testing** of your applications, then report what it found with steps to fix it. Use it on applications you own and are allowed to test, review its findings like any other, and keep a person in charge of changes. The product is new and its name and features may change; check the current documentation for setup and supported targets.

Inspector and Security Agent complement each other: Inspector finds known vulnerabilities in the software you run, and Security Agent looks for weaknesses in how your own application is designed and built.

## Routing findings to one place

You do not want to watch five consoles. **AWS Security Hub** collects findings from Amazon Inspector, Amazon GuardDuty, Amazon Macie, AWS Config, IAM Access Analyzer and partner tools in a standard format, with severity and workflow status.

Every finding also reaches **Amazon EventBridge**, either from the service itself or from Security Hub, which lets you react automatically:

```json
{
  "source": ["aws.inspector2"],
  "detail-type": ["Inspector2 Finding"],
  "detail": {"severity": ["CRITICAL"], "status": ["ACTIVE"]}
}
```

Targets for such a rule can be an Amazon SNS topic for the on-call team, a Systems Manager Automation runbook that runs `AWS-RunPatchBaseline` on the instance, or a Lambda function that opens a ticket.

## Prioritising

Not every finding is urgent. Work in this order:

1. Critical and high findings on resources reachable from the internet.
2. Findings with a known exploit or a fix available.
3. The rest, through regular patching and image rebuilds.

Use the Inspector risk score rather than the raw CVSS score, and suppress what you have deliberately accepted so the real problems stand out.

## Worked example

Inspector reports a critical finding in an OpenSSL package on 40 instances tagged `Patch=web`. An EventBridge rule matches critical Inspector findings and starts a Systems Manager Automation that runs `AWS-RunPatchBaseline` with the Install operation on targets tagged `Patch=web`, 10 percent at a time. A notification goes to the team's SNS topic. When Inspector rescans, the findings close.

## Try it

1. Open **Amazon Inspector** in the console and choose **Get started** to see the free trial (check the current pricing page), or open **Dashboard** if it is already active.
2. Open **Findings > By vulnerability** and sort by **Inspector score**.
3. In **Amazon EventBridge > Rules > Create rule**, choose AWS events, service **Inspector**, and read the sample event. Cancel without creating it.
4. Clean up: if you activated Inspector only to look, choose **General settings > Deactivate Inspector**.

## Exam tips

- Inspector scans EC2 (agent-based through SSM or agentless), ECR images and Lambda functions for vulnerabilities.
- Remediate EC2 findings with Patch Manager or a rebuilt AMI; container findings by rebuilding the image.
- Route findings through Security Hub and EventBridge to SNS, Lambda or Systems Manager Automation.
- GuardDuty detects threats; Inspector finds vulnerabilities; Macie finds sensitive data.
- AWS Security Agent provides AI security reviews and on-demand penetration testing.

## Key terms

- **CVE**: a publicly listed software vulnerability.
- **Inspector risk score**: a severity score adjusted for your environment.
- **Enhanced scanning**: Inspector's continuous scanning of ECR images.
- **Suppression rule**: a filter that hides accepted findings.
- **Penetration test**: an authorised, simulated attack on your own application.
