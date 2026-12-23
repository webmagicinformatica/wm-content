# Amazon EventBridge: event buses, rules, patterns, input transformers and troubleshooting

An instance is stopped by hand at midnight, and nobody notices until morning. AWS knew the moment it happened: it published an event. **Amazon EventBridge** is the service that lets you react to that event, by sending it to a function, a queue, an automation runbook or a person.

## Events and event buses

An **event** is a small JSON document that says something happened. AWS services send events such as `EC2 Instance State-change Notification`, `CloudWatch Alarm State Change` or `AWS Health Event`. Through AWS CloudTrail, most API calls also become events (`AWS API Call via CloudTrail`).

```json
{
  "source": "aws.ec2",
  "detail-type": "EC2 Instance State-change Notification",
  "region": "us-east-1",
  "detail": { "instance-id": "i-0123456789abcdef0", "state": "stopped" }
}
```

Events arrive on an **event bus**:

- the **default** bus receives events from AWS services in that account and Region
- **custom** buses receive events your applications send with `PutEvents`
- **partner** buses receive events from SaaS partners

## Rules and event patterns

A **rule** on a bus matches events with an **event pattern** and sends matches to up to five **targets**. A pattern lists the fields and values that must match:

```json
{
  "source": ["aws.ec2"],
  "detail-type": ["EC2 Instance State-change Notification"],
  "detail": { "state": ["stopped", "terminated"] }
}
```

Values are arrays, and any value in the array matches. Patterns can also use **prefix**, **suffix**, **anything-but**, **numeric** ranges, **exists** and **wildcard** matching. Matching is **case-sensitive**.

For time-based work, use **EventBridge Scheduler**, which runs one-time or recurring schedules (cron or rate) with time zones and many targets. Scheduled rules on a bus still work, but Scheduler is the recommended choice for new schedules.

## Targets and input transformers

Common targets: AWS Lambda, Amazon SNS, Amazon SQS, AWS Step Functions, **Systems Manager Automation** and Run Command, Amazon ECS tasks, another event bus (in the same or another account or Region) and API destinations (HTTP endpoints).

An **input transformer** reshapes the event before it reaches the target. You pick fields with an input path map and write a template:

```
Input path:  {"id": "$.detail.instance-id", "state": "$.detail.state"}
Template:    "Instance <id> is now <state>."
```

## EventBridge Pipes

**EventBridge Pipes** connect one source (such as an SQS queue, a DynamoDB stream or a Kinesis stream) to one target, with optional filtering and **enrichment** by a Lambda function, Step Functions or an API call, without writing glue code.

## Cross-account and cross-Region events

To send events to another account, the receiving bus needs a **resource-based policy** that allows the sender (an account, or the whole organization with `aws:PrincipalOrgID`). The sending rule targets that bus and needs an IAM role that can call `events:PutEvents` on it. This is how teams centralise security or operations events.

## Troubleshooting a rule that doesn't fire

| Check | Why |
|---|---|
| Pattern matches the real event | Use **Test event pattern** in the console with a sample event; case and arrays matter |
| Right bus and Region | AWS service events go to the default bus in the Region where they happen |
| CloudTrail-based events | Need a trail that is logging in that Region; Event history alone doesn't feed EventBridge, and read-only calls need the rule state that includes all management events |
| Target permissions | Lambda, SNS and SQS need a resource policy allowing `events.amazonaws.com`; other targets need the rule's IAM role |
| Metrics | `MatchedEvents` (pattern works), `Invocations`, `FailedInvocations` (target problem) |
| Retries and DLQ | EventBridge retries with backoff for up to 24 hours by default; attach an SQS **dead-letter queue** to keep events that still fail |

## Try it

1. Create an SNS topic with an email subscription and confirm it.
2. In **EventBridge > Rules > Create rule**, use the pattern above for `stopped` instances and the topic as target, with an input transformer that names the instance.
3. Stop and start any test instance and check your email.
4. Clean up: delete the rule and the topic.

## Exam tips

- React to AWS service changes with an EventBridge rule on the default bus.
- If `MatchedEvents` rises but the target does nothing, look at the target's permissions or `FailedInvocations`.
- Use an input transformer to send only the fields a target needs, in the format it expects.
- Cross-account delivery needs a bus policy on the receiving side.

## Key terms

- **Event bus**: the channel that receives events; default, custom or partner.
- **Event pattern**: the JSON filter that decides which events a rule matches.
- **Input transformer**: reshapes an event before delivery.
- **Dead-letter queue**: an SQS queue that keeps events that could not be delivered.
