# Messaging and events compared: Azure Service Bus, Queue Storage, Event Hubs and Event Grid

An order service must hand each order to a payment service exactly once and in the right order. A fleet of delivery vans sends its location every few seconds. A storage account should start an image resize whenever a photo is uploaded. Azure has four services that move data between components, and each of these three needs a different one.

## Messages versus events

The first question is what is being sent.

- A **message** is a command or a piece of work. The sender expects someone to process it: "charge this order". The message itself is the value, and losing it is a problem.
- An **event** is a notification that something happened: "a blob was created", "the temperature is 31 degrees". The sender doesn't care who reacts, or whether anyone does.
- Events come in two shapes: **discrete events** (one fact, react to it) and **event streams** (a continuous series, analysed over time).

## Azure Queue Storage

Part of an Azure Storage account. Simple queues over HTTP, very large capacity, low cost, at-least-once delivery. No ordering guarantee, no topics, no duplicate detection. A good fit when you need a basic, cheap work queue between two components of one app.

## Azure Service Bus

An enterprise message broker:

- **Queues** for point-to-point and **topics with subscriptions** for publish-subscribe, with filters on each subscription.
- **Sessions** for first-in, first-out processing of related messages.
- **Duplicate detection**, **transactions**, **scheduled messages** and **dead-letter queues** for messages that can't be processed.
- Peek-lock receive, so a message is only removed once it is completed.

A good fit for business transactions between services: orders, payments, workflows.

## Azure Event Hubs

A big-data streaming platform:

- Ingests millions of events per second from devices, apps and logs.
- **Partitions** spread the load; **consumer groups** let several independent readers process the same stream.
- **Retention** lets consumers replay the stream from an earlier point.
- A **Kafka-compatible endpoint**, and **Capture** to write the stream to storage.

A good fit for telemetry, clickstreams and log pipelines.

## Azure Event Grid

An event routing service:

- Delivers **discrete events** from Azure services (system topics), your own apps (custom topics) and partners, with filtering by event type and subject.
- **Push delivery** to handlers such as Azure Functions, webhooks, queues and Event Hubs, with retries and dead-lettering; **namespaces** add **pull delivery** and an **MQTT** broker.

A good fit for reacting to changes: a file uploaded, a resource created, a status changed.

## Side by side

| Need | Service |
|---|---|
| Simple, cheap work queue | Azure Queue Storage |
| Ordered, exactly-once-style business messages, pub-sub with filters | Azure Service Bus |
| Millions of telemetry events, replay, Kafka clients | Azure Event Hubs |
| React to discrete events from Azure services or apps | Azure Event Grid |

The services combine well: Event Grid can deliver events into a Service Bus queue, and Event Hubs can feed Azure Stream Analytics.

## Worked example

- **Order to payment, once and in order:** Azure Service Bus queue with **sessions** keyed on the order ID and **duplicate detection**, so retries don't charge twice.
- **Van locations every few seconds:** Azure Event Hubs with partitions keyed on van ID, one consumer group for live tracking and another for analytics.
- **Resize on upload:** an Event Grid system topic on the storage account, filtered to the photos container, triggering an Azure Function.

## Try it

1. In the portal, open **Create a resource** and search for each of the four services.
2. On each overview page, note one feature from this lesson (sessions, partitions, system topics, queue size).
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Ordered processing" and "detect duplicates" point to Service Bus sessions and duplicate detection.
- "Millions of events per second", "telemetry" or "Kafka" point to Event Hubs.
- "React when a blob is created or a resource changes" points to Event Grid.
- "Simple queue, lowest cost, very large backlog" points to Queue Storage.

## Key terms

- **Message:** a unit of work the sender expects to be processed.
- **Event:** a notification that something happened.
- **Topic and subscription:** a Service Bus publish-subscribe channel and one receiver's filtered copy.
- **Partition:** an ordered slice of an Event Hubs stream.
- **System topic:** an Event Grid topic for events from an Azure service.
