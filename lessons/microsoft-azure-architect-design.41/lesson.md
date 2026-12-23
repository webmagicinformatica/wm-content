# Messaging architecture: Azure Service Bus queues, topics and reliable processing

On a sale day, an online shop takes five times its normal number of orders in an hour. The checkout API can accept them, but the warehouse system can only process a few per second, and the billing system goes down for ten minutes in the middle. A messaging architecture keeps every order safe through all of that.

## Patterns Service Bus supports

- **Queue-based load levelling:** producers write to a queue at any rate; consumers process at the rate they can. Spikes become a backlog instead of failures.
- **Competing consumers:** several instances read the same queue, so you scale processing by adding consumers.
- **Publish-subscribe:** a **topic** sends a copy of each message to every **subscription**; **filters and rules** on each subscription choose which messages it gets.
- **Request-reply:** a reply queue and a correlation ID let a sender wait for an answer.

## Choosing a tier

| Tier | What it adds |
|---|---|
| **Basic** | Queues only |
| **Standard** | Topics and subscriptions, transactions, duplicate detection, sessions; shared capacity |
| **Premium** | Dedicated messaging units, predictable performance, VNet integration and private endpoints, larger messages, geo-replication |

Production workloads with steady performance needs, private networking or regional resilience usually need **Premium**. Check the current documentation for message size limits and pricing.

## Reliable processing

- **Peek-lock:** a receiver locks a message, processes it and then **completes** it. If the receiver crashes or abandons it, the lock expires and the message becomes available again.
- **Maximum delivery count:** after a message has been delivered this many times without completion, it moves to the **dead-letter queue**, so one poison message can't block the others.
- **Dead-letter queue:** a sub-queue you monitor and drain, with the reason each message was moved.
- **Sessions:** messages with the same session ID are processed in order by one receiver at a time. Use them for first-in, first-out per customer or per order.
- **Duplicate detection:** within a time window, a message with a message ID already seen is dropped, which protects against senders that retry.
- **Scheduled messages** and **deferral** for work that should happen later.

## Design for "at least once"

Even with these features, a consumer can see a message more than once, for example if it processes the message but crashes before completing it. So:

- make consumers **idempotent**: processing the same order twice must not charge twice (check an order ID against a store first);
- use the **transactional outbox** pattern when a service must both update its database and send a message: write the message to an outbox table in the same database transaction, then a separate process sends it.

## Resilience and security

- **Availability zones** protect a namespace against a datacentre failure; in Premium they come with dedicated capacity, so performance stays predictable during a zone failure.
- **Geo-replication** (Premium) replicates messages and metadata to a secondary region; the older **geo-disaster recovery** feature replicates metadata only. Check the current documentation for which fits your RPO.
- Use **managed identities** with the **Azure Service Bus Data Sender** and **Azure Service Bus Data Receiver** roles instead of connection strings, and **private endpoints** to keep traffic off the internet.

## Worked example

The sale-day shop:

1. Checkout sends each order to a **topic** `orders` with the order ID as the message ID; **duplicate detection** is on.
2. Subscriptions `billing`, `warehouse` and `email` each get a copy; the `email` subscription filters to orders that need a receipt.
3. Warehouse consumers scale out as **competing consumers**; the queue absorbs the spike.
4. While billing is down, its subscription simply fills up; when it returns, it catches up.
5. A malformed order fails three times and goes to the **dead-letter queue**, where an alert fires.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-sb -l <region>`, then `az servicebus namespace create -n <unique> -g rg-az305-sb --sku Standard`.
2. Create a topic and two subscriptions: `az servicebus topic create -n orders --namespace-name <unique> -g rg-az305-sb`, `az servicebus topic subscription create -n billing --topic-name orders --namespace-name <unique> -g rg-az305-sb`, and the same for `warehouse`.
3. Open the namespace in the portal and use **Service Bus Explorer** to send a message to the topic and peek it in each subscription.
4. Clean up: `az group delete -n rg-az305-sb --yes`.

## Exam tips

- "Absorb spikes so the back end isn't overwhelmed" points to queue-based load levelling.
- "Several systems each need every order" points to a topic with subscriptions; "only some orders" adds filters.
- "Process in order per customer" points to sessions; "senders may retry" points to duplicate detection.
- "Private network access, dedicated capacity, predictable performance" points to Premium.

## Key terms

- **Peek-lock:** a receive mode where a message is locked, then completed or released.
- **Dead-letter queue:** a sub-queue for messages that can't be delivered or processed.
- **Session:** a group of related messages processed in order.
- **Idempotent consumer:** a consumer that gives the same result when it processes a message twice.
- **Transactional outbox:** saving outgoing messages in the same transaction as the data change.
