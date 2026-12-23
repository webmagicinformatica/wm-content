# Operating reliably: Systems Manager, AWS Config, CloudTrail and AWS Health

A workload stays reliable only if its infrastructure stays consistent: patched, configured as intended, and watched. Four services cover most of this work. **AWS Systems Manager** operates the fleet, **AWS Config** records and checks configuration, **AWS CloudTrail** records who did what, and **AWS Health Dashboard** tells you about AWS events that affect you.

## AWS Systems Manager

Systems Manager manages EC2 instances and on-premises servers through the SSM Agent (the instance needs an instance profile that allows Systems Manager, and a network path to the service, such as VPC endpoints in a private subnet).

| Capability | What it does |
|---|---|
| **Session Manager** | Browser or CLI shell access with no inbound ports, no SSH keys and no bastion host; sessions can be logged to S3 or CloudWatch Logs |
| **Patch Manager** | Applies patches from a **patch baseline** during a **maintenance window**; reports patch compliance |
| **Run Command** | Runs a command or script on many instances, selected by tag, without logging in |
| **Automation** | Runbooks for multi-step operations (for example, snapshot then restart); also used for Config remediation |
| **Parameter Store** | Hierarchical configuration values; **SecureString** parameters are encrypted with AWS KMS |

## AWS Config

- The **configuration recorder** records resource configurations and changes over time: the **configuration history** of each resource and how resources relate.
- **Config rules** (AWS managed or custom) evaluate resources, for example `s3-bucket-public-read-prohibited` or `encrypted-volumes`, and mark each one compliant or non-compliant.
- **Remediation**: a rule can trigger a Systems Manager Automation runbook, manually or automatically, to fix a non-compliant resource.
- **Conformance packs** bundle rules and remediations; an **aggregator** shows compliance across accounts and Regions.

Config shows *what* a resource looks like and *when* it changed. It does not stop a change from happening; it detects and can fix it afterwards.

## AWS CloudTrail

- Records API calls (console, CLI, SDK and AWS services): identity, action, time, source IP and parameters.
- **Event history**: the last 90 days of management events per Region, with no setup.
- A **trail** delivers events to an S3 bucket (and optionally CloudWatch Logs) for long-term retention. An **organization trail** records every account in AWS Organizations to one bucket, ideally in a dedicated logging account.
- **Data events** (such as S3 object reads or Lambda invocations) are not logged by default and cost extra.
- **Log file integrity validation** proves the log files weren't changed after delivery.

## AWS Health Dashboard

- **Service health**: the public status of AWS services.
- **Your account health**: events that affect your resources, such as a service issue in your Region or scheduled maintenance on an instance.
- Send AWS Health events to **Amazon EventBridge** to notify a team or start automation.

## Keeping infrastructure integrity automatically

- Config rules with automatic remediation put drifted resources back.
- Auto Scaling health checks replace unhealthy instances.
- Patch Manager keeps the fleet on its baseline.
- Infrastructure as code (CloudFormation) defines the intended state and can detect stack drift.

## Recommendations

- **AWS Trusted Advisor**: checks for cost optimization, security, fault tolerance, performance, service limits and operational excellence. The checks available depend on your AWS Support plan; check the current documentation.
- **AWS Compute Optimizer**: uses utilization metrics to recommend sizes for EC2 instances, Auto Scaling groups, EBS volumes, Lambda functions and more.

## Worked example

Monday morning:

1. **Patch**: Patch Manager patches instances tagged `env = prod` in tonight's maintenance window; Run Command restarts a service on the same tag now.
2. **Public bucket**: the Config rule flags the bucket and its remediation turns Block Public Access back on. CloudTrail shows which role made the change.
3. **Regional errors**: your account health view shows a service event in that Region, already sent through EventBridge to the on-call channel.

## Try it

1. Open **AWS CloudTrail > Event history** and filter by **Event name** `ConsoleLogin` or by a resource you changed recently.
2. Open **AWS Health Dashboard > Your account health** and look at open and scheduled events.
3. Open **Systems Manager > Fleet Manager** to see managed nodes, if you have any.
4. Nothing is created, so there is nothing to clean up. (Turning on AWS Config starts recording, which is charged; only do that in a lab.)

## Exam tips

- SAA-C03 questions about "shell access without opening port 22 or a bastion" point to Session Manager.
- "Who deleted the resource" or "which user made the API call" points to CloudTrail; "what did the configuration look like" or "detect non-compliant resources" points to AWS Config.
- "Automatically fix non-compliant resources" points to Config rules with Systems Manager Automation remediation.
- "Central audit logs for every account" points to an organization trail to a bucket in a logging account.
- "Be notified of AWS events affecting our resources" points to AWS Health with EventBridge.

## Key terms

- **Patch baseline**: the rules for which patches are approved.
- **Runbook**: a Systems Manager Automation document of steps.
- **Configuration item**: Config's record of a resource at a point in time.
- **Trail**: a CloudTrail configuration that delivers events to S3.
- **Drift**: a difference between the intended and the actual configuration.
