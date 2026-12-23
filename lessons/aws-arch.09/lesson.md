# Messaging guarantees: delivery, ordering and idempotency with SQS, SNS, EventBridge and Kinesis

A customer clicks **Pay** once. A few seconds later, the payment service charges the card twice. Nothing crashed and no one made a mistake: a message was simply delivered twice, and the consumer processed it twice. In event-driven systems this is normal behaviour, not a bug in AWS. Your design has to expect it.

This lesson covers the three guarantees you must reason about in any message-based design: **delivery** (how many times a message arrives), **ordering** (in what order) and **idempotency** (what your consumer does about duplicates).

## Delivery: at least once is the norm

Most AWS messaging services promise **at-least-once delivery**. A message is never silently lost, but it can arrive more than once.

- **Amazon SQS standard queues** can deliver a message more than once and out of order.
- **Amazon SNS** and **Amazon EventBridge** retry deliveries to targets that fail or time out, so a target can see the same event twice.
- **AWS Lambda** retries asynchronous invocations that fail, and an event source mapping retries a batch if the function returns an error.

The safe assumption is simple: every consumer will, sooner or later, see a duplicate.

## Ordering: where order is kept, and where it isn't

| Service | Ordering |
|---|---|
| SQS standard queue | Best effort only |
| SQS FIFO queue | Strict order **within a message group ID** |
| SNS FIFO topic | Strict order within a message group, delivered to SQS FIFO subscribers |
| Kinesis Data Streams | Strict order **within a shard**; the partition key picks the shard |
| EventBridge | Classic buses: no ordering guarantee. Enhanced custom event bus: strict order within an event group for FIFO subscribers |

The important detail is the *scope* of the order. A FIFO queue does not order every message globally in a useful way: it orders the messages that share a **message group ID**. If you use the customer ID as the group ID, each customer's orders are processed in sequence, while different customers are processed in parallel. Kinesis works the same way with the **partition key**: records with the same key land on the same shard and stay in order.

## Deduplication is not the same as idempotency

SQS FIFO queues can drop duplicates for you. Each message has a **deduplication ID**, either one you set or a hash of the body when **content-based deduplication** is on. A second message with the same ID inside the **5-minute deduplication interval** is accepted but not delivered.

That helps with a producer that retries a send. It does not protect you from everything:

- a duplicate that arrives after the 5-minute window;
- a consumer that processes a message, then fails before deleting it, so the message becomes visible again;
- services with no deduplication at all, such as SNS standard topics or EventBridge classic buses.

So the real protection lives in the consumer. An **idempotent** consumer gives the same result whether it handles a message once or five times.

## Building an idempotent consumer

The usual pattern is an **idempotency key** plus a conditional write:

1. Take a stable key from the message, for example the order ID (not the message ID, which can change on a re-send).
2. Try to write the key to an Amazon DynamoDB table with a condition that the key does not exist yet.
3. If the write succeeds, do the work. If the condition fails, the work was already done, so skip it and return the stored result.
4. Expire old keys with a DynamoDB time to live (TTL) attribute.

```python
table.put_item(
    Item={"pk": order_id, "status": "IN_PROGRESS"},
    ConditionExpression="attribute_not_exists(pk)",
)
```

**Powertools for AWS Lambda** includes an idempotency utility that implements this pattern with DynamoDB, so you don't have to write it yourself.

## Throughput trade-offs

Ordering costs throughput. FIFO queues have lower request limits than standard queues; **high throughput mode** for FIFO raises them, and spreading messages across **many message groups** lets consumers work in parallel. With Kinesis, you add shards for throughput, and order is only kept per shard. Check the current quotas in the documentation before you size a design.

## Choosing the service

- **A command for one worker** (resize this image): Amazon SQS.
- **Fan-out to many subscribers** (an order was placed): Amazon SNS, often SNS to several SQS queues.
- **Routing by content and integrating SaaS or AWS service events**: Amazon EventBridge.
- **An ordered, replayable stream** that several consumers read at their own pace: Amazon Kinesis Data Streams.
- **Strict order per entity**: SQS FIFO or SNS FIFO with a message group per entity, or Kinesis with a partition key.

## Try it

1. In the Amazon SQS console, create a FIFO queue named `demo.fifo` with content-based deduplication on.
2. In AWS CloudShell, send the same body twice within a minute:
   `aws sqs send-message --queue-url <url> --message-body '{"orderId":"A1"}' --message-group-id customer-1` (run it twice).
3. Receive messages and see that only one arrived.
4. Clean up: delete the queue.

## Exam tips

- "Must not process a payment twice" points to an **idempotent consumer**, not only to a FIFO queue.
- Order per customer, account or device: **SQS FIFO with that ID as the message group ID**, or Kinesis with it as the partition key.
- SQS standard queues and EventBridge classic buses give no ordering guarantee; for ordered events on EventBridge, use an enhanced custom event bus with a FIFO subscriber and an event group ID.
- FIFO deduplication covers **5 minutes**; longer protection needs your own idempotency store.

## Key terms

- **At-least-once delivery:** a message is delivered one or more times.
- **Message group ID:** the SQS FIFO field that defines which messages are ordered together.
- **Partition key:** the Kinesis value that decides the shard, and so the ordering scope.
- **Deduplication ID:** the SQS FIFO value used to drop repeats within 5 minutes.
- **Idempotency:** handling the same request several times has the same effect as handling it once.
