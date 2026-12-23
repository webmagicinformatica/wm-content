# Operational events: AWS Health, CloudTrail and EventBridge with fan-out, queue and workflow patterns

AWS schedules maintenance on the host under one of your production instances next Tuesday. Someone opens a security group to the whole internet on a Friday evening. A deployment pipeline fails at night. Each of these produces an event within seconds, and each needs a different response: tell a person, open a ticket, or fix it automatically. The skill is to capture the right events and route them through patterns that do not lose anything when a consumer is slow or broken.

## Where operational events come from

### AWS Health

**AWS Health** reports events that affect your account's resources: scheduled maintenance, instance retirements, service issues in a Region, and some account notifications. You see them in the **AWS Health Dashboard** under your account health. With AWS Organizations, the **organizational view** shows Health events for every account, and you can register a **delegated administrator** so a dedicated operations account sees them instead of the management account.

Health events also arrive in **Amazon EventBridge** with the source `aws.health` and the detail type `AWS Health Event`, so you can act on them automatically.

### CloudTrail and service events

- **CloudTrail management events** appear in EventBridge with the detail type `AWS API Call via CloudTrail`. A rule can match a specific API call, such as `AuthorizeSecurityGroupIngress`.
- **Service events** describe state changes directly, for example `EC2 Instance State-change Notification`, `CodePipeline Pipeline Execution State Change` and `ECS Task State Change`.

```json
{
  "source": ["aws.health"],
  "detail-type": ["AWS Health Event"],
  "detail": {
    "service": ["EC2"],
    "eventTypeCategory": ["scheduledChange"]
  }
}
```

## Routing patterns

### Fan-out

One event often needs several reactions. An EventBridge rule can have **up to five targets**. For more, or to add subscribers without changing the rule, send the event to an **Amazon SNS topic**, which delivers to email, chat, HTTPS endpoints, Lambda functions and SQS queues.

To collect events from many accounts or Regions, a rule can send them to an **event bus in another account or Region**. The receiving bus needs a resource policy that allows the sender.

### Queueing for reliability

If a consumer is slow, throttled or failing, events can be lost or retried until they expire. Put an **Amazon SQS queue** between EventBridge and the consumer: the queue holds events until the consumer, such as a Lambda function, processes them, and failed messages move to the queue's own dead-letter queue.

On the EventBridge side, every rule target has a **retry policy** (maximum event age and retry attempts) and an optional **dead-letter queue**: events EventBridge could not deliver go there instead of being dropped.

### Streaming

When order matters or volume is high, send events to **Amazon Kinesis Data Streams**. Records with the same partition key keep their order within a shard, and consumers can **replay** records within the stream's retention period.

### Workflows

For a response with several steps, waits or decisions, make an **AWS Step Functions** state machine the rule's target: for example, snapshot an instance, stop it, open a ticket and wait for approval.

### Notifications for people

**AWS User Notifications** gives you one place to configure human-friendly notifications for events, delivered to the console notification center, email, chat channels and the AWS Console Mobile Application.

## Archive and replay

An EventBridge **archive** stores events that match a pattern, for as long as you choose. **Replay** sends archived events back to the bus. Use it to test a new rule against real past events, or to reprocess events after a consumer was broken.

## A worked example

AWS Health, CloudTrail and EC2 events enter the default event bus.

1. Health scheduled-change events go to an SNS topic that emails the operations team and posts to the team's chat channel.
2. EC2 state-change events go to an SQS queue; a Lambda function reads the queue and updates the inventory database. The queue has a dead-letter queue, and the rule target has its own dead-letter queue as well.
3. A CloudTrail event for `AuthorizeSecurityGroupIngress` starts a Step Functions workflow that checks the rule, removes it if it allows the whole internet, and records what it did.

An archive keeps all three kinds of events for 30 days for replay.

## Try it

1. In the EventBridge console, create a rule on the default bus with the event pattern for **EC2 Instance State-change Notification**.
2. Set the target to a new SNS topic with your email subscribed (confirm the subscription).
3. Start and stop a small test instance and check your email.
4. Clean up: delete the rule, the topic and its subscription, and terminate the instance.

## Exam tips

- React to scheduled maintenance or retirement automatically: an EventBridge rule on **AWS Health** events.
- Respond to a specific API call: a rule on **AWS API Call via CloudTrail** events (CloudTrail must be logging management events).
- More than five targets or many subscribers: fan out through **SNS**.
- Events lost when a target fails: add a **dead-letter queue** and retry policy, or an **SQS** buffer.
- Test a new rule with real past events: **archive and replay**.

## Key terms

- **Organizational view**: AWS Health events for every account in an organization.
- **Fan-out**: delivering one event to many subscribers.
- **Dead-letter queue**: a queue for events or messages that could not be processed.
- **Archive**: stored events that EventBridge can replay.
