# Amazon SQS for developers: standard and FIFO queues, visibility timeout, long polling and DLQs

An order is processed twice and the customer is charged twice. Another order fails, comes back, fails again, forever. Both are classic Amazon SQS bugs, and both come from not knowing a message's lifecycle. This lesson walks through that lifecycle and the settings that control it.

## Standard and FIFO queues

| | Standard queue | FIFO queue |
|---|---|---|
| Throughput | Nearly unlimited | High, per message group; check the current quotas |
| Delivery | At least once (a message can arrive twice) | Exactly-once processing within the deduplication window |
| Order | Best effort | Strict order within a **message group ID** |
| Name | any | must end in `.fifo` |

FIFO queues remove duplicates sent within a five-minute window, using a **message deduplication ID** (or content-based deduplication, a hash of the body). Messages with the same **message group ID** are delivered in order; different groups are processed in parallel.

Because standard queues can deliver a message more than once, consumers should be **idempotent**.

## The message lifecycle

1. A producer calls `SendMessage` (or `SendMessageBatch`, up to 10 messages).
2. A consumer calls `ReceiveMessage`. The message stays in the queue but becomes **invisible** to other consumers.
3. The consumer processes it and calls `DeleteMessage` with the **receipt handle** from the receive.
4. If it isn't deleted before the **visibility timeout** ends, it becomes visible again and another consumer can receive it.

SQS never deletes a message because it was received. Your code must delete it.

## Visibility timeout

The default is 30 seconds (it can be set from 0 seconds to 12 hours). Set it longer than your processing time. If a job sometimes runs long, the consumer can call `ChangeMessageVisibility` to extend it. When AWS Lambda reads the queue, AWS recommends a visibility timeout of at least **six times** the function's timeout, so retries of a throttled batch don't make messages reappear too early.

A visibility timeout that is too short is the usual cause of duplicate processing.

## Long polling

With **short polling**, `ReceiveMessage` returns immediately, often empty, and you pay for every empty call. **Long polling** waits up to 20 seconds for a message to arrive. Set `WaitTimeSeconds` on the call or `ReceiveMessageWaitTimeSeconds` on the queue. Fewer empty responses, lower cost, faster delivery.

## Delays, retention and size

- **Delay queues** hide every new message for up to 15 minutes; **message timers** do it per message (standard queues).
- **Retention** is from 1 minute to 14 days (default 4 days).
- A message is up to **1 MiB** (it was 256 KiB until August 2025). For bigger payloads, store the payload in Amazon S3 and send a pointer: the **Amazon SQS Extended Client Library** (Java and Python) does this for you.
- **Message attributes** carry metadata (type, tenant) without parsing the body.

## Dead-letter queues

A **poison message** fails every time. Without a limit it loops forever. A **redrive policy** on the source queue moves a message to a **dead-letter queue (DLQ)** after `maxReceiveCount` receives. The DLQ must be the same type as the source (FIFO for FIFO). Inspect failures there, fix the bug, then use **DLQ redrive** to send them back to the source queue.

## Scaling consumers

`ApproximateNumberOfMessagesVisible` (queue depth) and `ApproximateAgeOfOldestMessage` (how stale the backlog is) are the metrics to watch and to scale on. Lambda scales its pollers automatically; for EC2 or ECS consumers, use target tracking on backlog per instance.

## Worked example

```python
import boto3, json
sqs = boto3.client("sqs")
url = sqs.get_queue_url(QueueName="orders")["QueueUrl"]

sqs.send_message(QueueUrl=url, MessageBody=json.dumps({"orderId": "o-1001"}))

resp = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=20)
for msg in resp.get("Messages", []):
    process(json.loads(msg["Body"]))          # your code
    sqs.delete_message(QueueUrl=url, ReceiptHandle=msg["ReceiptHandle"])
```

`process` must finish within the visibility timeout, and the delete comes only after success.

## Try it

1. Create a standard queue `try-orders` and a second queue `try-orders-dlq`; set the DLQ as the redrive target with `maxReceiveCount` 2.
2. Send a message, receive it twice without deleting (wait for the visibility timeout between receives), then receive again: it's now in the DLQ.
3. Clean up: delete both queues.

## Exam tips

- Duplicate processing usually means the **visibility timeout** is shorter than the processing time.
- **Long polling** (`WaitTimeSeconds` up to 20) reduces empty receives and cost.
- Strict ordering and deduplication need a **FIFO queue** with message group IDs.
- Payloads over 1 MiB: **S3 plus the Extended Client Library**.
- Messages that keep failing go to a **DLQ** via a redrive policy and `maxReceiveCount`.

## Key terms

- **Visibility timeout**: how long a received message stays hidden from other consumers.
- **Receipt handle**: the token from a receive that you need to delete or change that message.
- **Redrive policy**: the rule that moves repeatedly failing messages to a DLQ.
- **Message group ID**: the FIFO key that keeps related messages in order.
