# Service Bus topics, subscriptions, filters and dead-letter queues

An online shop publishes every new order once. The billing service needs all of them, the shipping team in Europe needs only European orders, and the fraud check needs only large ones. A queue gives each message to one receiver, so it can't do this. A **topic** with filtered **subscriptions** can. And when one malformed order keeps failing, it should end up somewhere you can inspect it, not loop for ever: the **dead-letter queue**.

## Topics and subscriptions

A topic accepts messages like a queue. Each **subscription** on the topic gets its own copy of every message that passes its filter, and receivers read from a subscription exactly as they read from a queue, with peek-lock and settlement. Topics need the Standard or Premium tier. Standard allows up to 2,000 subscriptions per topic; check the current documentation for other quotas.

```python
with client.get_topic_sender(topic_name="orders") as sender:
    sender.send_messages(ServiceBusMessage(
        body, subject="order.created",
        application_properties={"region": "eu", "total": 250}))

receiver = client.get_subscription_receiver(
    topic_name="orders", subscription_name="shipping-eu")
```

## Rules, filters and actions

Each subscription has one or more **rules**. A rule has a **filter** and an optional **action**. A new subscription gets a rule called `$Default` with a **TrueFilter**, which matches everything, so delete it when you add your own.

| Filter | Matches on | Notes |
|---|---|---|
| SQL filter | An expression over application properties and system properties, such as `region = 'eu' AND total > 100` | Flexible; costs more to evaluate |
| Correlation filter | Exact matches on properties such as `subject`, `correlation_id` or application properties | Cheaper and faster; prefer it when you only need equality |
| True / False filter | Everything / nothing | `$Default` uses the true filter |

An **action** written in SQL-like syntax can change properties of the copy that enters the subscription, for example `SET priority = 'high'`.

```python
from azure.servicebus.management import (ServiceBusAdministrationClient,
    SqlRuleFilter, CorrelationRuleFilter)

admin = ServiceBusAdministrationClient(
    "sb-demo.servicebus.windows.net", DefaultAzureCredential())
admin.create_rule("orders", "fraud", "large",
                  filter=SqlRuleFilter("total > 1000"))
admin.create_rule("orders", "shipping-eu", "eu",
                  filter=CorrelationRuleFilter(properties={"region": "eu"}))
admin.delete_rule("orders", "fraud", "$Default")
admin.delete_rule("orders", "shipping-eu", "$Default")
```

Managing rules needs a management role, such as **Azure Service Bus Data Owner**.

## Dead-letter queues

Every queue and every subscription has a **dead-letter queue** (DLQ), a sub-queue at the path `<entity>/$deadletterqueue`. Messages arrive there in these cases:

| `DeadLetterReason` | Why |
|---|---|
| `MaxDeliveryCountExceeded` | Delivered more times than the max delivery count (default 10) |
| `TTLExpiredException` | The time to live ran out, and dead-lettering on expiration is enabled for the entity |
| Filter evaluation errors | A rule failed to evaluate, when dead-lettering on filter evaluation exceptions is enabled |
| Your own reason | Your code called `dead_letter_message` with a reason and description |

Messages stay in the dead-letter queue until something reads and settles them. Nothing cleans them up automatically.

## Reading and repairing

```python
from azure.servicebus import ServiceBusSubQueue

dlq = client.get_subscription_receiver(
    topic_name="orders", subscription_name="fraud",
    sub_queue=ServiceBusSubQueue.DEAD_LETTER)
with dlq, client.get_topic_sender(topic_name="orders") as sender:
    for msg in dlq.receive_messages(max_message_count=20, max_wait_time=5):
        print(msg.dead_letter_reason, msg.dead_letter_error_description)
        region = msg.application_properties.get(b"region")  # keys come back as bytes
        if can_fix(msg):
            sender.send_messages(ServiceBusMessage(fix(msg)))  # resubmit to the topic
        dlq.complete_message(msg)
```

For a queue, use `get_queue_receiver(queue_name=..., sub_queue=ServiceBusSubQueue.DEAD_LETTER)`. Fix the cause first (a bug, a missing record), then resubmit a corrected copy and complete the dead-lettered one. Note that in Python, application property keys and string values come back as **bytes**.

## Auto-forwarding

A queue or subscription can **auto-forward** its messages to another queue or topic in the same namespace (`forward_to`). A separate setting, `forward_dead_lettered_messages_to`, sends dead-lettered messages to a central queue, so one tool can watch failures from many subscriptions.

## Monitoring

Azure Monitor metrics show **active**, **dead-lettered** and **scheduled** message counts per entity. A dead-letter count that grows is a signal to alert on. In code, `admin.get_subscription_runtime_properties("orders", "fraud")` returns `active_message_count` and `dead_letter_message_count`.

## Try it

1. In a Standard namespace, create a topic `orders` with subscriptions `all`, `shipping-eu` and `fraud`.
2. Add the correlation and SQL rules above, and delete `$Default` on the two filtered subscriptions.
3. Send three orders with different `region` and `total` values, and check which subscription received each.
4. In a receiver on `fraud`, call `abandon_message` repeatedly until the message moves to the dead-letter queue, then read its reason.
5. Clean up: delete the resource group.

## Exam tips

- Fan-out to several consumers: a topic with subscriptions, which needs Standard or Premium.
- Equality on properties: a correlation filter; ranges or expressions: a SQL filter.
- Read a DLQ with `sub_queue=ServiceBusSubQueue.DEAD_LETTER`; check `dead_letter_reason`.
- Expired messages are dead-lettered only when dead-lettering on expiration is enabled.

## Key terms

- **Subscription**: a named copy of a topic's stream, with its own rules and DLQ.
- **Correlation filter**: a rule that matches exact property values.
- **Dead-letter queue**: a sub-queue that holds messages that couldn't be processed.
