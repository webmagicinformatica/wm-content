# Azure Service Bus queues from Python: sending, receiving, peek-lock and settlement

Your web app lets users upload a contract and get a summary back. Summarising takes a minute, and sometimes the worker crashes halfway through. If the web request does the work itself, users wait and failed jobs are lost. With a queue in between, the web app drops a message and returns at once, and a pool of workers takes messages one at a time. If a worker dies, the message comes back for another try.

## Namespaces, queues and tiers

A **namespace** is the container for your entities, reached at `<name>.servicebus.windows.net`. A **queue** holds messages until one receiver takes each one.

| Tier | What you get |
|---|---|
| Basic | Queues only, without sessions, duplicate detection, transactions or auto-forwarding |
| Standard | Queues plus topics and subscriptions |
| Premium | Dedicated resources for isolation, larger messages, private endpoints |

Check the current documentation for exact message sizes and quotas per tier.

## Connect with Microsoft Entra ID

Prefer an identity over connection strings. Give the sender's identity **Azure Service Bus Data Sender** and the worker's identity **Azure Service Bus Data Receiver** (or **Azure Service Bus Data Owner** for full data access) on the namespace or the queue.

```python
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusMessage

client = ServiceBusClient(
    fully_qualified_namespace="sb-demo.servicebus.windows.net",
    credential=DefaultAzureCredential())
```

## Sending

```python
from datetime import datetime, timedelta, timezone

msg = ServiceBusMessage(
    '{"doc": "contract-42.pdf"}',
    content_type="application/json",
    subject="summarise",
    message_id="contract-42",
    application_properties={"priority": "high"},
    time_to_live=timedelta(hours=1))

with client.get_queue_sender(queue_name="jobs") as sender:
    sender.send_messages(msg)
    batch = sender.create_message_batch()
    for n in range(3):
        batch.add_message(ServiceBusMessage(f"item {n}"))
    sender.send_messages(batch)
```

- `application_properties` are custom key-values that filters and handlers can read without parsing the body.
- `message_id` identifies the message for duplicate detection.
- `session_id` groups related messages (see sessions below).
- `scheduled_enqueue_time_utc` (or `sender.schedule_messages`) makes a message visible only at a later time, for example `datetime.now(timezone.utc) + timedelta(minutes=10)`.
- A **batch** sends many messages in one call; `add_message` raises an error when the batch is full.

## Receiving: peek-lock and settlement

In the default **peek-lock** mode, a receiver gets the message and a lock. Nobody else sees it until the receiver **settles** it or the lock expires.

```python
with client.get_queue_receiver(queue_name="jobs", max_wait_time=5) as receiver:
    for msg in receiver:
        try:
            summarise(str(msg))
            receiver.complete_message(msg)
        except TransientError:
            receiver.abandon_message(msg)
```

| Settlement | Effect |
|---|---|
| `complete_message` | Removes the message: work done |
| `abandon_message` | Releases the lock; the message is available again and its delivery count goes up |
| `defer_message` | Sets it aside; read it later by sequence number with `receive_deferred_messages` |
| `dead_letter_message` | Moves it to the dead-letter queue, with a reason and description |

In **receive-and-delete** mode (`receive_mode=ServiceBusReceiveMode.RECEIVE_AND_DELETE`) the message is removed as soon as it is delivered. It is faster, but a crash loses the message, so use it only when losing one is acceptable.

The lock lasts for the queue's **lock duration**. For long work, renew it: pass an `AutoLockRenewer` to the receiver.

```python
from azure.servicebus import AutoLockRenewer
renewer = AutoLockRenewer(max_lock_renewal_duration=600)
receiver = client.get_queue_receiver(queue_name="jobs", auto_lock_renewer=renewer)
```

## Delivery count, duplicates and sessions

- Every abandon or lock expiry raises the **delivery count**. When it passes the queue's **max delivery count** (default 10), the message is dead-lettered with reason `MaxDeliveryCountExceeded`. This stops a poison message from looping for ever.
- **Duplicate detection**, enabled when you create the queue, drops a message whose `message_id` was already seen inside the detection window. A sender that retries after a timeout then does no harm.
- **Sessions**, also enabled at creation, give first-in, first-out order **per session**. All messages with the same `session_id` go to one receiver at a time, which accepts a session with `get_queue_receiver(queue_name="jobs", session_id=NEXT_AVAILABLE_SESSION)`.

## Competing consumers and idempotent handlers

Run several workers on one queue and each message goes to only one of them: the **competing consumers** pattern. Add workers to scale out. Delivery is at least once, so a message can be processed twice, for example when a lock expires just before `complete_message`. Make handlers **idempotent**: record processed message ids, or write results with an upsert keyed on the job.

## Try it

1. In Azure Cloud Shell, create a namespace and a queue:
   ```bash
   az group create -n rg-sb-demo -l eastus
   SB=sb-demo-$RANDOM
   az servicebus namespace create -g rg-sb-demo -n $SB --sku Standard
   az servicebus queue create -g rg-sb-demo --namespace-name $SB -n jobs
   ```
2. Assign yourself **Azure Service Bus Data Owner** on the namespace.
3. Run the send and receive code above with your namespace name (`echo $SB`) in place of `sb-demo`, once completing and once abandoning, and watch the delivery count.
4. Clean up: `az group delete -n rg-sb-demo --yes`.

## Exam tips

- Basic has queues only; topics need Standard or Premium.
- Sessions and duplicate detection also need Standard or Premium.
- Peek-lock plus `complete_message` is the safe default; receive-and-delete can lose messages.
- Long processing: renew the lock with `AutoLockRenewer`.
- Ordered processing per customer or order: sessions with `session_id`. Retried sends: duplicate detection with `message_id`.

## Key terms

- **Peek-lock**: receive with a lock, then settle explicitly.
- **Settlement**: complete, abandon, defer or dead-letter.
- **Competing consumers**: several receivers sharing one queue.
