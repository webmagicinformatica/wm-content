# Event-driven remediation: alarms, EventBridge, Lambda, S3 Event Notifications and Config

A developer opens SSH to the whole internet on a security group "just for a minute" and forgets. A disk fills up on a Sunday. Someone uploads a file that a downstream job must process within seconds. Each case has the same shape: **something happens, something detects it, something fixes it, and someone is told**. On AWS, you build that shape from managed pieces instead of from people watching screens.

## The building blocks

| Detect | Route | Fix | Tell |
|---|---|---|---|
| CloudWatch alarms | Amazon EventBridge | Systems Manager Automation | Amazon SNS |
| AWS Config rules | Alarm actions | AWS Lambda | Chat tools via SNS or Amazon Q Developer in chat applications |
| S3 Event Notifications | Config remediation | Auto Scaling, EC2 actions | OpsCenter OpsItems |
| AWS Health events | | Step Functions for multi-step flows | Chat or paging tools via SNS |

## Pattern 1: metric problem, automatic fix

**CloudWatch alarm** on a metric (for example disk use from the CloudWatch agent above 90%) changes to ALARM. Its state change is an event on the default **EventBridge** bus. A rule matching that alarm's name targets a **Systems Manager Automation** runbook that cleans up old log files with Run Command, and an **SNS** topic tells the team.

Simpler variants: the alarm itself can run an EC2 action (reboot, recover) or an Auto Scaling policy without EventBridge.

## Pattern 2: compliance drift, automatic fix

An **AWS Config** managed rule such as `restricted-ssh` marks a security group non-compliant when it allows port 22 from `0.0.0.0/0`. The rule has **automatic remediation** with the AWS-owned runbook `AWS-DisableIncomingSSHOnPort22`, and retry settings. Config re-evaluates and the resource returns to compliant. A conformance pack can deploy many such rules and remediations together.

## Pattern 3: new data, immediate processing

**S3 Event Notifications** fire on object events (`s3:ObjectCreated:*`, `s3:ObjectRemoved:*` and others), optionally filtered by prefix and suffix, and deliver to:

- an **AWS Lambda** function
- an **Amazon SQS** queue (standard)
- an **Amazon SNS** topic
- **Amazon EventBridge** (turned on per bucket), which then allows advanced filtering, many targets, archive and replay

Send to EventBridge when you need more than one consumer or richer filters; the destination's resource policy must allow S3 (or EventBridge) to deliver.

## Pattern 4: AWS events about your resources

**AWS Health** sends events about scheduled maintenance, retirements and service issues that affect your resources. An EventBridge rule on `aws.health` can open a ticket, notify the owner, or run a runbook that, for example, stops and starts an instance scheduled for retirement so it moves to new hardware. EC2 **state-change** events can trigger checks when instances stop unexpectedly.

## Making remediation safe

- **Idempotent** actions: running twice does no harm.
- **Least-privilege** roles for Lambda functions and runbooks.
- **Rate limits** and concurrency so a bad rule doesn't change everything at once.
- **Human approval** (`aws:approve` in a runbook, or manual Config remediation) for risky changes.
- **Notify as well as fix**, so people learn what keeps breaking.
- **Avoid loops**: a fix that changes a resource can trigger the same rule again; filter carefully.

## Reading exam questions

When a question asks for the **least operational overhead**, prefer the managed integration over custom code: a Config rule with an AWS-owned remediation runbook beats a Lambda function that polls; an alarm action beats a script on a server. Custom Lambda code is right when no managed action exists.

## Try it

1. Create an SNS topic with your email and an EventBridge rule for `CloudWatch Alarm State Change` events with `state.value` of `ALARM`, targeting the topic.
2. Create any alarm that you can push into ALARM (for example a low CPU threshold on a test instance).
3. Check that the email names the alarm.
4. Clean up: delete the alarm, the rule and the topic, and terminate the instance.

## Exam tips

- Config non-compliance fixed automatically: Config remediation with a Systems Manager Automation runbook.
- Alarm state changes are EventBridge events; use a rule for targets alarms can't call.
- S3 Event Notifications go to Lambda, SQS, SNS or EventBridge; EventBridge for many targets and advanced filters.
- "Least operational overhead" usually points to managed integrations, not custom polling code.

## Key terms

- **Remediation**: an action that returns a resource to the desired state.
- **Config remediation**: an Automation runbook attached to a Config rule, run manually or automatically.
- **S3 Event Notifications**: messages S3 sends when objects change.
- **AWS Health event**: a notice about AWS events affecting your resources.
