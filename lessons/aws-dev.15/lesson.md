# Amazon EventBridge for developers: event buses, rules, patterns, Pipes and Scheduler

Your order service should tell the rest of the system that an order was placed, without knowing who cares. Next month the analytics team wants those events too, and the month after, a partner integration. **Amazon EventBridge** lets producers emit events once and lets each consumer subscribe with a rule, routed by the event's content.

## Event buses

An **event bus** receives events and evaluates rules against them.

- The **default event bus** in each account and Region receives events from AWS services automatically: an EC2 instance changing state, a CodePipeline execution finishing, an object created in Amazon S3 (when the bucket sends to EventBridge).
- **Custom event buses** hold your application's events, keeping them separate and controllable with a resource policy (for example, to accept events from other accounts).
- **Partner event buses** receive events from SaaS partners.

## The shape of an event

Every event has the same envelope, with your data in `detail`:

```json
{
  "source": "com.example.orders",
  "detail-type": "OrderPlaced",
  "account": "111122223333",
  "region": "us-east-1",
  "time": "2026-12-23T10:00:00Z",
  "detail": {"orderId": "o-1001", "total": 150, "country": "IN"}
}
```

## Rules and event patterns

A **rule** on a bus has an **event pattern** and up to **five targets**. A pattern is JSON that an event must match:

```json
{
  "source": ["com.example.orders"],
  "detail-type": ["OrderPlaced"],
  "detail": {"total": [{"numeric": [">", 100]}]}
}
```

Patterns support exact values, `prefix`, `suffix`, numeric ranges, `anything-but`, `exists` and wildcards. Fields you leave out match anything. Targets include AWS Lambda, Amazon SQS, Amazon SNS, AWS Step Functions, Amazon Kinesis, API destinations (any HTTPS API) and another event bus. An **input transformer** reshapes the event before it reaches a target.

## Sending events from code

```python
import boto3, json
events = boto3.client("events")
resp = events.put_events(Entries=[{
    "EventBusName": "orders",
    "Source": "com.example.orders",
    "DetailType": "OrderPlaced",
    "Detail": json.dumps({"orderId": "o-1001", "total": 150}),
}])
if resp["FailedEntryCount"]:
    print(resp["Entries"])   # each entry has its own ErrorCode on failure
```

`PutEvents` accepts up to 10 entries per call, and each entry can fail on its own. Always check `FailedEntryCount` and retry only the failed entries.

## Reliability: retries, DLQs, archive and replay

If a target can't be reached, EventBridge retries with backoff for up to 24 hours by default (you can set the maximum age and attempts per target). Add a **dead-letter queue** (an SQS queue) to the target so events that still fail aren't lost. **Archives** keep events from a bus, and **replay** sends them through the rules again, which helps after a bug fix.

## EventBridge Pipes

**Pipes** connect one **source** to one **target** with optional **filtering** and **enrichment** in between, with no glue code. Sources include Amazon SQS, Amazon Kinesis, DynamoDB Streams and Amazon MSK. Example: new items in a DynamoDB stream, filtered to `INSERT` events, enriched by a Lambda function, delivered to a Step Functions workflow.

## EventBridge Scheduler

**EventBridge Scheduler** runs one-time or recurring schedules (cron or rate expressions, with time zones) that invoke a target, at large scale. Use it for "send a reminder 24 hours after sign-up" or "run the report every weekday at 09:00 India time". It replaces the older scheduled rules for most new work.

## Schema registry

EventBridge can **discover schemas** from events on a bus and generate **code bindings** (Java, Python, TypeScript, Go), so producers and consumers share typed event classes.

## Worked example

The order service puts `OrderPlaced` events on a custom bus `orders`. Rule one (all orders) targets an SQS queue for the email service. Rule two (total over 100) targets a Step Functions fraud-check workflow. Rule three (all orders) targets a Kinesis stream for analytics. The order service never changes as consumers come and go.

## Try it

1. Create a custom bus `try-orders` and a rule with the pattern above, targeting a new SQS queue.
2. Send two events with `aws events put-events`, totals 50 and 150; receive from the queue (one message).
3. Clean up: delete the rule (remove its target first), the bus and the queue.

## Exam tips

- "Route events by content to different targets" and "react to AWS service events" point to **EventBridge rules**.
- `PutEvents` can partially fail: check **FailedEntryCount**.
- Lost events at a failing target: add a **DLQ** to the target; reprocess history with **archive and replay**.
- Point-to-point source-to-target with filtering and enrichment, no code: **EventBridge Pipes**.
- Time-based invocation at scale: **EventBridge Scheduler**.

## Key terms

- **Event bus**: the router that receives events and applies rules.
- **Event pattern**: JSON that decides which events a rule matches.
- **Target**: where a matched event is sent.
- **Pipe**: a source-to-target connection with filter and enrichment.
