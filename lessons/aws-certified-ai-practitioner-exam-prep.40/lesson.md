# Governance and compliance services: Config, Inspector, Artifact, CloudTrail and Trusted Advisor

A security reviewer looks at your company's new AI help-desk assistant and asks: Who changed the guardrail last week? Is the document bucket encrypted? Is any code running with a known vulnerability? Can you prove the cloud provider meets our standards? How would you know if usage suddenly spiked?

Each question has its own AWS service. This lesson matches the governance and compliance services to the job each one does for an AI workload.

## What governance services are for

Governance means you can show that your systems are under control, with evidence, not only good intentions. For an AI workload, that evidence comes from:

- **Records of activity**: what people and applications did.
- **Records of configuration**: how resources are set up, and how that changed.
- **Scans**: weak or outdated software in your workloads.
- **Reports about the provider**: AWS's own compliance evidence.
- **Advice and alarms**: recommendations, and alerts when something drifts.

## The services one by one

### AWS CloudTrail: who called which API, when

CloudTrail records API calls made in your account. Every console click, command line call and SDK call becomes an event with the identity that made it, the action, the time and the source IP address.

- **Event history** shows the last 90 days of management events in a Region, at no charge.
- A **trail** delivers events to an Amazon S3 bucket so you can keep them longer.
- CloudTrail shows *that* someone invoked a model, but not the prompt or the answer. For prompts and responses, you turn on Amazon Bedrock model invocation logging.

### AWS Config: how resources are set up over time

Config records the configuration of your resources as a history, and how resources relate to each other.

- **Config rules** evaluate those settings and mark each resource as compliant or noncompliant. AWS provides managed rules, for example `s3-bucket-server-side-encryption-enabled`, and you can write custom rules.
- **Conformance packs** bundle several rules together.
- Config bills for recorded configuration items and rule evaluations: check the current pricing page before you turn on recording.

### Amazon Inspector: known software vulnerabilities

Inspector scans workloads for software with known vulnerabilities. It covers Amazon EC2 instances, container images in Amazon ECR and AWS Lambda functions, and for EC2 it also looks for unintended network exposure. Each finding has a severity, so you know what to patch first. If the code behind your AI app uses an outdated library with a published security flaw, Inspector is the service that finds it.

### AWS Artifact: AWS's compliance reports and agreements

Artifact is about the provider's side of the shared responsibility model. It is a self-service portal in the console where you download AWS security and compliance reports, such as SOC reports, and review and accept agreements, such as a Business Associate Addendum. Artifact does not check your resources at all. It gives your auditors evidence that the infrastructure under your application meets recognised standards.

### AWS Trusted Advisor and the AWS Well-Architected Tool: advice

Trusted Advisor inspects your account and makes recommendations in categories such as cost optimisation, security, performance, fault tolerance, service limits and operational excellence. It might flag a root user without MFA, or a resource you pay for but don't use. The full set of checks depends on your AWS Support plan; check the current documentation.

The AWS Well-Architected Tool works differently. You answer questions about one workload, and it compares your answers with the Well-Architected Framework's best practices. You can apply lenses, including generative AI guidance; check the current list of lenses in the documentation.

### Amazon CloudWatch: metrics, logs and alarms

CloudWatch collects metrics and logs and raises alarms. Amazon Bedrock sends it metrics such as the number of invocations, latency and token counts, so an alarm can warn you when usage jumps.

## Telling them apart

| Question | Service |
|---|---|
| Who did this, and when? | AWS CloudTrail |
| How is this resource set up, and does it follow our rules? | AWS Config |
| Is any software in our workloads vulnerable? | Amazon Inspector |
| Can AWS prove it meets a standard? | AWS Artifact |
| What should we fix for cost, security or limits? | AWS Trusted Advisor |
| Does this workload follow best practice? | AWS Well-Architected Tool |
| Is usage or latency out of range right now? | Amazon CloudWatch |

A short way to remember the most-confused pair: **CloudTrail answers who, Config answers what**. Together, they let you trace a bad setting back to the person who made it.

## Worked example: auditing an AI help-desk assistant

Your assistant uses an S3 bucket of help-desk documents, a Bedrock knowledge base, a guardrail and a Lambda function that calls Bedrock.

1. **Who changed the guardrail?** CloudTrail event history, filtered by event source `bedrock.amazonaws.com`, shows the user, the action and the time.
2. **Is the document bucket encrypted?** Config, with an encryption rule, shows the bucket as compliant, along with its configuration history.
3. **Is any code vulnerable?** Inspector lists findings for the Lambda function, with severities.
4. **Can you prove the provider is compliant?** Artifact gives you the SOC reports.
5. **Would you notice a usage spike?** A CloudWatch alarm on token counts warns the team if usage jumps overnight.

## Try it

These steps only view pages and create nothing.

1. Sign in to the AWS console and set the Region to US East (N. Virginia) us-east-1.
2. Open **CloudTrail > Event history**. Under **Lookup attributes**, choose **Event source** and enter `bedrock.amazonaws.com`. Open one event and note the user name, event time and source IP address.
3. Open **Trusted Advisor > Recommendations**. Look at the categories and open one security check, such as MFA on the root account.
4. Open **AWS Artifact > Reports**. Search for `SOC` and read a report's description. Do not accept any agreement.
5. Open the **AWS Config** console and read the dashboard. If Config is not set up, do not start setup: recording costs money.
6. Clean up: nothing to clean up, because you only viewed pages.

## Exam tips

- "Who made the call" or "audit trail of API activity" points to **CloudTrail**. "Configuration history" or "evaluate resources against rules" points to **Config**.
- "Known vulnerabilities", "software flaws" or "what to patch" points to **Inspector**. Config checks settings, not the software inside a workload.
- "Download AWS compliance reports" or "SOC report" points to **Artifact**. It never assesses your own resources.
- "Recommendations on cost, security and service limits" points to **Trusted Advisor**; "review a workload against best practice" points to the **Well-Architected Tool**.
- Prompts and responses are captured by Bedrock model invocation logging, not CloudTrail; metrics and alarms are **CloudWatch**.

## Key terms

- **Governance**: showing, with evidence, that systems are under control.
- **Event history**: CloudTrail's free view of the last 90 days of management events.
- **Trail**: a CloudTrail configuration that delivers events to S3 for longer retention.
- **Config rule**: a check that marks a resource compliant or noncompliant.
- **Finding**: an Inspector result describing a vulnerability and its severity.
- **Compliance report**: a third-party audit report about AWS, downloaded from Artifact.
- **Lens**: an extra set of best-practice questions in the Well-Architected Tool.
- **Alarm**: a CloudWatch rule that notifies you when a metric crosses a threshold.
