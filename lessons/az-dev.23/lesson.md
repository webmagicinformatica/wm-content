# Azure Event Grid: system topics, custom topics, event schemas and filters

A team wants two things to happen automatically. When someone uploads a PDF to a storage container, a function should extract its text. When their own order app records a large order, a message should go to a review queue. Polling the container and the database every minute is slow and wasteful. **Azure Event Grid** pushes a small notification the moment each thing happens, to exactly the handlers that asked for it.

## Events, not messages

An **event** is a small notice that something happened ("blob created", "order created"). The publisher doesn't know or care who reacts. A **message**, as in Azure Service Bus, is a request or a piece of work that a receiver is expected to process. Event Grid is built for events: lightweight, pushed, and fanned out to many subscribers.

The parts:

- **Publisher**: the source of the event, an Azure service or your app.
- **Topic**: the endpoint events are sent to.
- **Event subscription**: says which events go to which handler, with filters.
- **Handler**: the destination that receives the event.

## System topics and custom topics

| | System topic | Custom topic |
|---|---|---|
| Publisher | An Azure service | Your application |
| Examples | Blob Storage (BlobCreated), Azure Key Vault (SecretNearExpiry), resource groups (resource changes), Azure Container Registry (image pushed) | `com.example.order.created` |
| You create | The subscription (the system topic is created with it, or ahead of time) | The topic and the subscriptions |

Event Grid **namespaces** are a newer resource. They add an MQTT broker for devices and **pull delivery**, where your app fetches events from a namespace topic when it is ready, instead of receiving pushes. For the push scenarios here, custom and system topics are enough.

## Event schemas

**CloudEvents 1.0** is an open standard from the CNCF and the recommended schema. The required attributes are `id`, `source`, `type` and `specversion`; `subject`, `time` and `data` are optional. The older **Event Grid schema** uses `id`, `topic`, `subject`, `eventType`, `eventTime`, `data` and `dataVersion`. You pick the input schema when you create a custom topic, and the delivery schema per subscription.

```json
{
  "specversion": "1.0",
  "id": "8f2d1c3e-0001",
  "source": "/apps/orders",
  "type": "com.example.order.created",
  "subject": "orders/42",
  "time": "2026-12-01T10:15:00Z",
  "data": { "total": 1250, "region": "eu" }
}
```

## Publishing custom events from Python

```python
from azure.identity import DefaultAzureCredential
from azure.eventgrid import EventGridPublisherClient
from azure.core.messaging import CloudEvent

client = EventGridPublisherClient(
    "https://orders-topic.eastus-1.eventgrid.azure.net/api/events",
    DefaultAzureCredential())

client.send([CloudEvent(
    source="/apps/orders",
    type="com.example.order.created",
    subject="orders/42",
    data={"total": 1250, "region": "eu"})])
```

The identity needs the **EventGrid Data Sender** role on the topic. You can also authenticate with a topic access key through `AzureKeyCredential`, but Microsoft Entra ID avoids storing a key. `CloudEvent` fills in `id`, `time` and `specversion` for you.

## Subscription filters

Filters live on the event subscription, so the publisher sends everything once and each subscription takes only what it needs.

- **Included event types**: for example only `Microsoft.Storage.BlobCreated`.
- **Subject begins with / ends with**: for example begins with `/blobServices/default/containers/uploads/` and ends with `.pdf`.
- **Advanced filters**: operators on event fields, including `data`, such as `StringIn`, `StringContains`, `NumberGreaterThan`, `BoolEquals` and `IsNotNull`.

```bash
az eventgrid event-subscription create \
  --name large-orders \
  --source-resource-id <custom-topic-resource-id> \
  --endpoint-type servicebusqueue \
  --endpoint <service-bus-queue-resource-id> \
  --event-delivery-schema cloudeventschemav1_0 \
  --included-event-types com.example.order.created \
  --advanced-filter data.total NumberGreaterThan 1000
```

## Handlers

Event handlers include **Azure Functions** (the Event Grid trigger), **webhooks** (any HTTPS endpoint), **Azure Service Bus** queues and topics, Storage queues, and **Azure Event Hubs**. Sending events into a Service Bus queue is a common pattern when the work needs reliable, paced processing. For Azure destinations, Event Grid can deliver with a **managed identity**: give the topic an identity and assign it a role on the destination, such as Azure Service Bus Data Sender.

## Try it

1. Create a resource group, a custom topic with the CloudEvents input schema, and a Standard Service Bus namespace with a queue.
2. Assign yourself **EventGrid Data Sender** on the topic.
3. Create the event subscription above, pointing at the queue.
4. Run the Python publisher twice, with totals 250 and 1,250, and check that only the large order reaches the queue.
5. Clean up: delete the resource group.

## Exam tips

- Reacting to something that happened, with fan-out: Event Grid. Work that must be processed reliably: Service Bus.
- Azure service sources use system topics; your app publishes to a custom topic.
- CloudEvents required attributes: `id`, `source`, `type`, `specversion`.
- Filters belong to the event subscription: event types, subject prefix and suffix, advanced filters on `data`.

## Key terms

- **System topic**: a topic for events from an Azure service.
- **Event subscription**: routing from a topic to a handler, with filters.
- **CloudEvents**: an open, vendor-neutral event format.
