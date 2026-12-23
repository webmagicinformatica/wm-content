# Amazon SNS for developers: topics, fan-out and message filtering

When an order is placed, the warehouse needs it, the email service needs it, and the fraud team only needs the big ones. Calling three services from your code couples you to all three. **Amazon SNS** lets you publish the order once and have it delivered to everyone who needs it, filtered per subscriber.

## Topics, publishers and subscriptions

An SNS **topic** is a named channel. **Publishers** send messages to it with `Publish` (or `PublishBatch`, up to 10 messages). Each **subscription** says where copies go:

- **Amazon SQS** queues
- **AWS Lambda** functions
- **HTTP/HTTPS** endpoints
- **email**, **SMS** and mobile push
- **Amazon Data Firehose** delivery streams

SNS pushes each message to every matching subscription. It doesn't store messages for later reading: if nobody is subscribed, the message is simply not delivered.

## The fan-out pattern

The most common design is **SNS to several SQS queues**. Each consumer gets its own queue:

- each queue buffers its own copy, so a slow consumer doesn't affect the others;
- each consumer retries independently and has its own dead-letter queue;
- adding a consumer means adding a queue and a subscription, with no change to the publisher.

The queue needs an **access policy** that allows the topic to send to it (`sqs:SendMessage` with a condition on the topic's ARN). The console adds this for you when you subscribe a queue from the SQS side.

## Filter policies

By default every subscriber gets every message. A **subscription filter policy** is a JSON document that decides which messages a subscription receives. It can match **message attributes** (the default scope) or the **message body** (`FilterPolicyScope: MessageBody`).

```json
{
  "event_type": ["order_placed"],
  "total": [{"numeric": [">", 100]}]
}
```

Filters support exact values, prefixes, numeric ranges, `anything-but` and `exists`. Filtering in SNS means consumers don't receive, pay for and discard messages they don't need.

## FIFO topics

A **FIFO topic** (name ending in `.fifo`) keeps order within a message group and removes duplicates, and delivers to **SQS FIFO queues**. Use it when downstream consumers need ordered, deduplicated copies, for example account balance updates. Standard topics are best effort for order and can deliver a message more than once.

## Delivery, retries and dead-letter queues

SNS retries failed deliveries with a policy that depends on the protocol; HTTP/S retry behaviour can be customised. You can attach a **dead-letter queue** (an SQS queue) to a **subscription**, so messages SNS couldn't deliver are kept for inspection rather than lost.

**Raw message delivery** sends just the body to SQS and HTTP/S subscribers, instead of wrapping it in SNS's JSON envelope.

## SNS or EventBridge?

| Amazon SNS | Amazon EventBridge |
|---|---|
| High-throughput pub/sub fan-out | Event routing with rich content-based patterns |
| Many subscriber types, including SMS, email and mobile push | Many AWS service and SaaS partner event sources |
| Filter policies per subscription | Rules with patterns, input transformation, archive and replay |

Both are valid. Many systems use EventBridge for routing between services and SNS for high-volume fan-out or notifications to people.

## Worked example

```python
import boto3, json
sns = boto3.client("sns")
sns.publish(
    TopicArn="arn:aws:sns:us-east-1:111122223333:orders",
    Message=json.dumps({"orderId": "o-1001", "total": 150}),
    MessageAttributes={
        "event_type": {"DataType": "String", "StringValue": "order_placed"},
        "total": {"DataType": "Number", "StringValue": "150"},
    },
)
```

The warehouse and email queues have no filter, so both get the message. The fraud queue's filter requires `total` greater than 100, so it gets this one too, but not a 20-rupee order.

## Try it

1. Create a topic and two SQS queues; subscribe both queues with raw message delivery on.
2. Add a filter policy on one queue: `total` numeric greater than 100.
3. Publish two messages with `total` attributes of 20 and 150, and receive from each queue.
4. Clean up: delete the subscriptions, the queues and the topic.

## Exam tips

- "One event, many independent consumers that each need reliable processing" is **SNS fan-out to SQS queues**.
- To send each consumer only relevant messages, use a **subscription filter policy**, not filtering code in every consumer.
- Ordered, deduplicated fan-out needs an **SNS FIFO topic with SQS FIFO queues**.
- The queue's **access policy** must allow the topic to send; a missing policy is a common reason messages never arrive.

## Key terms

- **Topic**: a named channel that publishers send to.
- **Subscription**: one destination for a topic's messages.
- **Fan-out**: delivering one message to many subscriptions.
- **Filter policy**: JSON rules that decide which messages a subscription receives.
