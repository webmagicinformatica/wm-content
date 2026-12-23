# Event-driven architecture: Azure Event Grid and Azure Event Hubs

A logistics company wants three things to happen automatically. When a delivery photo is uploaded, it should be checked and tagged. When someone creates a virtual machine without the right tags, the security team should hear about it within a minute. And the location of every truck, sent every few seconds, should feed a live map and a daily analytics job. None of these should need a service that polls for changes. That is event-driven architecture.

## Two styles of event processing

- **Simple event processing:** one event arrives, a handler reacts. "A blob was created, so resize it." Each event stands alone.
- **Event stream processing:** a continuous flow of events is read in order, often with state and time windows. "Average speed per truck over the last five minutes."

The first style usually means **Azure Event Grid**; the second usually means **Azure Event Hubs**.

## Azure Event Grid

Event Grid routes discrete events from sources to handlers.

- **System topics:** events from Azure services, such as Blob Storage (BlobCreated), resource groups and subscriptions (resource write succeeded), Key Vault (secret near expiry) and many more.
- **Custom topics** and **domains:** events from your own applications; a domain manages thousands of topics, for example one per customer.
- **Event subscriptions:** say which events go to which handler, with **filters** on event type, subject prefix or suffix, and advanced filters on data fields.
- **Handlers:** Azure Functions, webhooks, Service Bus queues and topics, Storage queues, Event Hubs, and more.
- **Delivery:** push with **retries** and an exponential back-off; undeliverable events go to a **dead-letter** container in storage.
- **Namespaces:** add **pull delivery** (consumers fetch events when ready), an **MQTT broker** for IoT devices, and the **CloudEvents** schema.

## Azure Event Hubs

Event Hubs ingests and stores event streams.

- **Partitions** split a stream for parallel processing; events with the same partition key stay in order within a partition.
- **Consumer groups** give each consuming application its own view and position in the stream.
- **Retention** keeps events for a period so consumers can replay; **Capture** writes the stream to Blob Storage or Data Lake Storage automatically.
- **Kafka compatibility:** existing Kafka producers and consumers connect without code changes.
- **Tiers:** Basic, Standard, Premium and Dedicated, with more isolation and capacity as you go up. Check the current documentation for limits.

## Consumers

- **Azure Functions** with Event Grid or Event Hubs triggers for serverless reactions.
- **Azure Stream Analytics** for SQL-like queries over streams with time windows.
- **Azure Container Apps** scaled by KEDA on Event Hubs lag.
- **Microsoft Fabric Real-Time Intelligence** for live dashboards and KQL analysis.

## Designing it well

- Keep events small: send what happened and an ID; let handlers fetch details.
- Make handlers **idempotent**: delivery is at least once.
- Choose a partition key that spreads load evenly but keeps related events together (truck ID, not region).
- Monitor dead-letters and consumer lag.

## Worked example

1. **Photo uploaded:** an Event Grid **system topic** on the storage account, filtered to the `photos/` container and `.jpg`, pushes `BlobCreated` events to an Azure Function that checks and tags the image.
2. **Untagged VM created:** an Event Grid system topic on the subscription, filtered to `Microsoft.Resources.ResourceWriteSuccess` for virtual machines, triggers a function that checks tags and posts to the security team's channel.
3. **Truck locations:** trucks send to **Event Hubs** with the truck ID as partition key. One consumer group feeds **Stream Analytics** for the live map; another is read by the daily analytics job; **Capture** keeps raw data in Data Lake Storage.

## Try it

1. In Cloud Shell, list the event types a storage account publishes: `az eventgrid topic-type list-event-types --name Microsoft.Storage.StorageAccounts -o table`.
2. List all topic types to see which Azure services publish events: `az eventgrid topic-type list -o table`.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "React when a blob is created or a resource changes, serverless" points to Event Grid with Azure Functions.
- "Replay the last day of events" points to Event Hubs retention.
- "Several independent applications read the same stream" points to Event Hubs consumer groups.
- "IoT devices publish over MQTT" points to Event Grid namespaces with the MQTT broker.

## Key terms

- **System topic:** an Event Grid source for events from an Azure service.
- **Event subscription:** a rule that routes matching events to a handler.
- **Partition key:** the value that decides which partition an event goes to.
- **Consumer group:** an independent view of an Event Hubs stream.
- **Capture:** automatic saving of an Event Hubs stream to storage.
