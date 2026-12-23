# Alerting on what matters: metric filters, alarms, EventBridge, SNS and User Notifications

Someone signs in with the root user on a Saturday night. CloudTrail records it within minutes. But a record nobody reads is not detection. You need the event to reach a person, quickly, and you need to avoid burying that person under hundreds of alerts that don't matter. AWS gives you two main paths to do that.

## Path one: CloudWatch metric filters and alarms

This path counts matching log lines.

1. A CloudTrail trail delivers events to a **CloudWatch Logs log group** (the trail needs an IAM role to write there).
2. A **metric filter** on the log group matches a pattern and adds 1 to a custom metric each time it matches.
3. A **CloudWatch alarm** watches the metric and changes to `ALARM` when it crosses a threshold.
4. The alarm action publishes to an **Amazon SNS topic**, which emails or pages people.

Common security filters (from the CIS AWS Foundations Benchmark):

| Alert on | Filter pattern |
|---|---|
| Root user activity | `{ $.userIdentity.type = "Root" && $.userIdentity.invokedBy NOT EXISTS && $.eventType != "AwsServiceEvent" }` |
| Failed console sign-ins | `{ ($.eventName = ConsoleLogin) && ($.errorMessage = "Failed authentication") }` |
| Security group changes | `{ ($.eventName = AuthorizeSecurityGroupIngress) || ($.eventName = RevokeSecurityGroupIngress) || ($.eventName = CreateSecurityGroup) || ($.eventName = DeleteSecurityGroup) }` |
| IAM policy changes | `{ ($.eventName = PutUserPolicy) || ($.eventName = AttachRolePolicy) || ($.eventName = CreatePolicy) || ($.eventName = DeletePolicy) }` (the full CIS pattern lists more events) |

Alarms can use a fixed threshold, or **anomaly detection**, which learns a band of normal values and alarms outside it. That suits metrics like API call volume, where "normal" changes by hour and day. Put the alarms on a **CloudWatch dashboard** so the team can see state at a glance.

## Path two: EventBridge rules

This path reacts to individual events.

- Amazon GuardDuty sends every finding to **Amazon EventBridge** as a `GuardDuty Finding` event. Security Hub, Macie, Inspector and many others do the same.
- API calls recorded by CloudTrail appear as `AWS API Call via CloudTrail` events. Events from global services such as IAM appear in US East (N. Virginia).
- A **rule** with an **event pattern** selects the events you care about and sends them to a **target**: SNS, a Lambda function, an SQS queue, Systems Manager Automation and more.
- An **input transformer** reshapes the event before it reaches the target. Instead of a page of JSON, the email says "GuardDuty finding Recon:EC2/PortProbeUnprotectedPort, severity 8, in account 111122223333".

Use metric filters when you want to **count** something over time ("more than five failed sign-ins in five minutes"). Use EventBridge when **each event** matters on its own, or when you want automated response.

## SNS topics, done securely

- **Encryption**: SNS topics can be encrypted with AWS KMS. If CloudWatch or EventBridge publishes to an encrypted topic, use a **customer managed key** whose key policy lets that service (`cloudwatch.amazonaws.com` or `events.amazonaws.com`) use the key. The AWS managed key for SNS can't be used for this, because you can't change its key policy.
- **Access policy**: the topic's resource policy must allow the publishing service to call `sns:Publish`. The console adds this for you when you pick a topic as a target; with the CLI you add it yourself. Restrict it with `aws:SourceArn` to your rule or alarm.
- **Subscriptions**: email subscriptions must be confirmed before any message is delivered.

## AWS User Notifications

**AWS User Notifications** is a central place to set up notifications about AWS events, without building each EventBridge rule and SNS topic yourself. You choose the event (for example, GuardDuty findings, CloudWatch alarm state changes or AWS Health events), optional filters, and the delivery channels: the **Console Notifications Center**, **email**, the AWS Console Mobile App or chat channels. It creates and manages the EventBridge rules behind the scenes, across the Regions you choose.

## Tuning: avoiding alert fatigue

If everything alerts, nothing does. Practical rules:

- Page people only for high and critical severity. Send medium findings to a ticket queue or a daily summary.
- Suppress or archive known, accepted findings at the source (GuardDuty suppression rules, Security Hub automation rules) rather than ignoring emails.
- Use `treat missing data` settings and evaluation periods so alarms don't flap.
- Give every alert an owner and a runbook link in its message.

## Worked example

Email GuardDuty findings with severity 7 or more. The event pattern:

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}
```

The input transformer:

```json
{
  "InputPathsMap": { "type": "$.detail.type", "sev": "$.detail.severity", "acct": "$.account" },
  "InputTemplate": "\"GuardDuty finding <type> with severity <sev> in account <acct>\""
}
```

The target is the SNS topic `security-alerts`, with a confirmed email subscription.

## Try it

1. In AWS CloudShell (us-east-1), create a topic: `aws sns create-topic --name security-alerts-demo`.
2. Add an email subscription: `aws sns subscribe --topic-arn arn:aws:sns:us-east-1:111122223333:security-alerts-demo --protocol email --notification-endpoint you@example.com` (use your own account ID and email), then confirm the email.
3. In the EventBridge console, create a rule with the pattern above and the topic as target, using an input transformer.
4. Clean up: delete the rule, then `aws sns delete-topic --topic-arn <topic-arn>`.

## Exam tips

- "Alert when the root user is used" is the classic **metric filter plus alarm** on a trail's log group, or an **EventBridge rule**; the trail must deliver to CloudWatch Logs for the first.
- An encrypted SNS topic that never receives alarms or events usually has a **key policy** that doesn't allow the publishing service.
- A metric filter only creates data when something matches. Choose the missing data treatment on purpose.
- IAM and other global service events arrive in **us-east-1**; a rule in another Region won't see them.
- Notifications with the least operational overhead: **AWS User Notifications**.

## Key terms

- **Metric filter**: a pattern that turns matching log events into a metric.
- **Event pattern**: JSON that selects which events a rule matches.
- **Input transformer**: reshapes an event before it reaches a target.
- **Anomaly detection**: an alarm band learned from the metric's history.
- **AWS User Notifications**: managed notification setup across channels.
