# Amazon SQS: queues, visibility timeout and dead-letter queues

An online shop sends each order straight to its payment service. On a sale day, orders arrive far faster than payments can be processed, requests time out and orders are lost. **Amazon Simple Queue Service (SQS)** puts a durable queue between the two so each side works at its own pace.

## Why a queue helps

A queue is like the order rail in a restaurant kitchen: waiters pin tickets as fast as customers order, and cooks take them when they are ready.

- **Producers** send messages as fast as they like.
- The **queue** stores them durably, spread across several Availability Zones.
- **Consumers** poll the queue and process messages at their own speed.
- If a consumer fails, the messages wait for the next one. The producer never notices.

This is **decoupling**: the producer and consumer no longer need to be up, or fast, at the same time.

## Standard vs FIFO queues

| | Standard queue | FIFO queue |
|---|---|---|
| Throughput | Nearly unlimited | Lower; a high throughput mode raises it (check the current quotas) |
| Delivery | At least once (occasionally twice) | Exactly-once processing |
| Order | Best effort | Strict order within a **message group** |
| Duplicates | Possible | Removed with a deduplication ID or content-based deduplication |
| Name | Any | Must end in `.fifo` |

Choose standard unless order or exactly-once processing is a stated requirement, for example the transactions of one bank account (use the account ID as the message group ID).

## The life of a message

1. A producer calls `SendMessage`. The message is kept for the **retention period**: 4 days by default, configurable from 1 minute to **14 days**.
2. A consumer calls `ReceiveMessage`. **Long polling** (a wait time of up to 20 seconds) returns as soon as a message arrives and cuts the number of empty responses, and so cost. Short polling returns at once, often empty.
3. The received message is not deleted. It becomes invisible for the **visibility timeout** (30 seconds by default, up to 12 hours).
4. When the work is done, the consumer calls `DeleteMessage`.
5. If the consumer crashes, the timeout expires and the message becomes visible again for another try.

Set the visibility timeout longer than the processing time. If it is shorter, a second consumer receives the message while the first is still working on it. A consumer can also extend the timeout for one message with `ChangeMessageVisibility`.

## Dead-letter queues and redrive

A **poison message** (malformed data, or one that triggers a bug) would otherwise fail and reappear forever. A **dead-letter queue (DLQ)** is an ordinary queue named in the source queue's **redrive policy** with a **maximum receive count**. Once a message has been received that many times without being deleted, SQS moves it to the DLQ.

- You inspect failed messages there and alarm on its depth in Amazon CloudWatch.
- After fixing the bug, **DLQ redrive** sends the messages back to the source queue (or another queue).
- A FIFO queue's DLQ must also be FIFO; a standard queue's DLQ must be standard.
- Set the DLQ's retention longer than the source queue's, so messages do not expire before you look.

## Message size

A message can be up to **1 MiB** (AWS raised the limit from 256 KB in 2025; check the current documentation). For larger payloads, use the **claim-check pattern**: store the payload in Amazon S3 and send a small message that points to it. The Amazon SQS Extended Client Library (for Java and Python) does this automatically.

## Scaling consumers

- **EC2 Auto Scaling:** use the queue's `ApproximateNumberOfMessagesVisible` metric. A target tracking policy on **backlog per instance** (visible messages divided by running instances) scales the group to the work waiting.
- **AWS Lambda:** an event source mapping polls the queue for you, processes messages in batches and adds concurrent functions as the backlog grows. Successful batches are deleted automatically.

## Idempotent consumers

Standard queues deliver at least once, and any consumer can crash after doing the work but before deleting the message. So write consumers to be **idempotent**: processing the same message twice gives the same result. A common way is to store each processed order ID (for example in Amazon DynamoDB with a conditional write) and skip IDs already seen.

## Worked example

The shop's web tier sends each order to a standard queue `orders`. A worker Auto Scaling group processes payments, scaling on backlog per instance. Payment takes up to 40 seconds, so the visibility timeout is 120 seconds. A DLQ `orders-dlq` with a maximum receive count of 5 catches orders that fail repeatedly, and a CloudWatch alarm fires when it holds any messages. Workers record each order ID so a repeated message does not charge twice.

## Try it

1. Open the Amazon SQS console and create a standard queue `demo-dlq`, then a standard queue `demo-queue` with `demo-dlq` as its dead-letter queue and a maximum receive count of 2.
2. In `demo-queue`, choose **Send and receive messages**, send a message, and poll for it three times without deleting it, waiting at least 30 seconds (the visibility timeout) between polls.
3. Open `demo-dlq` and poll: the message has moved there.
4. Clean up: delete both queues.

## Exam tips

- Architecture questions about absorbing bursts or "decoupling" components usually point to SQS between them.
- "Messages must be processed in order" or "no duplicates" points to a FIFO queue; "maximum throughput" to a standard queue.
- Messages processed more than once while work is still running suggests a visibility timeout shorter than the processing time.
- "Scale workers on the number of messages waiting" points to `ApproximateNumberOfMessagesVisible` or backlog per instance.
- Payloads bigger than the message limit go to S3 with a pointer in the message.

## Key terms

- **Visibility timeout**: how long a received message stays hidden from other consumers.
- **Long polling**: a receive call that waits up to 20 seconds for a message.
- **Dead-letter queue**: a queue for messages that failed too many times.
- **Maximum receive count**: receives allowed before a message moves to the DLQ.
- **Message group ID**: the key that FIFO ordering applies within.
- **Idempotent**: safe to run more than once with the same result.
