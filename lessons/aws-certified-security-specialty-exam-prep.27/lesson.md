# Continuous assessment: conformance packs, Systems Manager State Manager and Trusted Advisor

A yearly audit finds that a security group has allowed SSH from anywhere for eight months, and that half the servers never got the logging agent. The audit was correct, but it came far too late. Continuous assessment means the same checks run all the time, so a problem shows up within hours of appearing, and some problems are fixed before anyone has to look.

## Regular checks versus one-off audits

| | One-off audit | Continuous assessment |
|---|---|---|
| When | Once, or once a year | On every change, or on a schedule |
| Finds problems | Weeks or months later | Within minutes or hours |
| Evidence | A report at a point in time | A history of compliance over time |
| Fixes | Manual, after the report | Can be automatic |

On AWS, four tools share this work: AWS Config conformance packs, AWS Security Hub standards, AWS Systems Manager State Manager and AWS Trusted Advisor. Health checks add a signal about whether the workload itself is up.

## AWS Config conformance packs

An **AWS Config rule** evaluates whether a resource's configuration is compliant, for example "S3 buckets must block public access". Rules run when a resource changes (**change-triggered**) or on a fixed **periodic** schedule.

A **conformance pack** is a collection of Config rules, and optional **remediation actions**, deployed as one unit from a YAML template. AWS publishes sample templates such as "Operational Best Practices for CIS" or "for PCI DSS". You can deploy a pack to one account or, from the management account or a delegated administrator, to a whole organization. Each pack shows a **compliance score**, and Config keeps the history, which is the evidence auditors ask for.

Remediation actions run Systems Manager Automation documents, either manually or automatically, to fix a non-compliant resource, for example turning Block Public Access back on.

## Security Hub standards

AWS Security Hub CSPM runs standards such as AWS Foundational Security Best Practices and the CIS AWS Foundations Benchmark all the time. Its controls are Config rules managed for you, so you get continuous checks and a security score without writing rules. Conformance packs suit custom rule sets and remediation; Security Hub suits ready-made standards and a single view across accounts.

## Systems Manager State Manager

Config and Security Hub tell you whether a resource is configured correctly. **State Manager** keeps your instances in the state you defined, and puts them back if they drift.

A **State Manager association** joins three things:

- a **document** (what to do), such as `AWS-ConfigureAWSPackage` to install the CloudWatch agent, `AWS-UpdateSSMAgent`, `AWS-GatherSoftwareInventory` or `AWS-RunPatchBaseline`;
- **targets** (which managed nodes), usually by tag, so new instances are included automatically;
- a **schedule**, a cron or rate expression.

On each run, the association applies the document and reports **compliance**. If someone uninstalls the agent or changes a setting, the next run fixes it. Instances must be **managed nodes**: running the SSM Agent, with an instance profile that allows Systems Manager, and a network path to the Systems Manager endpoints.

## Trusted Advisor security checks

AWS Trusted Advisor inspects your account against best practices in several categories, including **security**. Every account gets a core set of security checks, such as:

- S3 bucket permissions (open access);
- security groups with unrestricted access to specific ports;
- IAM use, and MFA on the root account;
- public EBS and RDS snapshots.

Accounts on **Business** support and higher (such as Enterprise On-Ramp and Enterprise) get the full set of checks, plus programmatic access through the AWS Support API and refresh events in EventBridge. Support plan names and features change, so check the current support plans page. Trusted Advisor also shows many AWS Security Hub controls, so the two views agree.

## Health checks as monitoring signals

Security includes availability. Two health signals are worth alarming on:

- **Amazon Route 53 health checks** test an endpoint from many locations, or combine other checks and CloudWatch alarms. Their status is a CloudWatch metric (in US East, N. Virginia) you can alarm on, and DNS failover can route away from an unhealthy endpoint.
- **Elastic Load Balancing target health**: the load balancer checks each target, and the `UnHealthyHostCount` and `HealthyHostCount` metrics show when targets fail. A sudden drop can mean an attack, a bad deployment or a changed security group.

## Worked example

A team wants every production instance to run the CloudWatch agent and an up-to-date SSM Agent, and wants proof for auditors. They:

1. Create a State Manager association with `AWS-UpdateSSMAgent`, targeting `tag:Environment = prod`, every day.
2. Create a second association with `AWS-ConfigureAWSPackage` (name `AmazonCloudWatchAgent`, action `Install`), on the same targets.
3. Deploy a conformance pack with rules such as `ec2-instance-managed-by-systems-manager` and `restricted-ssh`.
4. Watch the Security Hub standard score across all accounts.

```bash
aws ssm create-association \
  --association-name keep-ssm-agent-current \
  --name AWS-UpdateSSMAgent \
  --targets Key=tag:Environment,Values=prod \
  --schedule-expression "rate(1 day)"
```

## Try it

1. Open the Trusted Advisor console and choose **Security**. Read which checks are green, yellow or red.
2. In the AWS Config console (us-east-1, with recording on), choose **Conformance packs**, **Deploy conformance pack**, and look at the sample templates without deploying.
3. In the Systems Manager console, open **State Manager** and choose **Create association** to see the document, targets and schedule fields. Cancel before creating.
4. Nothing to clean up, because nothing was created.

## Exam tips

- "Continuously evaluate and keep evidence of compliance" points to **AWS Config** rules or conformance packs, with history.
- "Keep the agent installed on every instance, even new ones" is a **State Manager association** targeted by tag, not a one-time Run Command.
- Automatic fixes for non-compliant resources: **Config remediation** with Systems Manager Automation.
- Full Trusted Advisor checks and API access need **Business support or higher**.
- State Manager only works on **managed nodes**: SSM Agent, instance profile and a path to the endpoints.

## Key terms

- **Conformance pack**: a deployable set of Config rules and remediations.
- **Association**: a State Manager binding of a document, targets and a schedule.
- **Managed node**: a machine that Systems Manager can manage.
- **Remediation action**: an Automation document that fixes a non-compliant resource.
