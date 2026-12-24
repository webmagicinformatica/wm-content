# Event Grid delivery: retries, dead-lettering, validation and idempotent handlers

Your webhook that handles "order created" events was down for an hour during a deployment. What happened to the events published in that hour? With **Azure Event Grid**, the answer depends on settings you choose: they were probably retried and delivered late, possibly more than once, and if the outage had lasted long enough, they would either be lost or waiting for you in a dead-letter container.

## At-least-once delivery

Event Grid delivers each event to each subscription **at least once**. A handler that answers with a success status code (such as 200 OK) has accepted the event. Anything else, or a timeout, counts as a failure, and Event Grid tries again.

## The retry policy

Retries use **exponential back-off**: the wait between attempts grows. By default Event Grid keeps trying for up to **24 hours** or **30 attempts**, whichever comes first. You can change both per event subscription:

| Setting | Range | Effect |
|---|---|---|
| Max delivery attempts | 1 to 30 | Stop after this many tries |
| Event time-to-live | 1 to 1,440 minutes | Stop when the event is this old |

Some errors are **not retried**, because trying again can't help: for example **400 Bad Request** and **413 Request Entity Too Large**. Those events go straight to dead-letter, or are dropped if no dead-letter destination is set. Check the current documentation for the full list per handler type.

## Dead-lettering

Without a dead-letter destination, an event that runs out of attempts or time is **dropped**. To keep it, point the subscription at a **Blob Storage container**. After the last failed attempt, Event Grid writes the event to a blob there, with fields that describe the failure, such as the dead-letter reason and the number of delivery attempts.

Event Grid can write to the container with a **managed identity**: enable an identity on the topic and give it **Storage Blob Data Contributor** on the storage account (add `--deadletter-identity systemassigned` to the command below).

```bash
az eventgrid event-subscription create \
  --name orders-webhook \
  --source-resource-id <topic-resource-id> \
  --endpoint https://api.example.com/events \
  --max-delivery-attempts 10 \
  --event-ttl 120 \
  --deadletter-endpoint <storage-account-resource-id>/blobServices/default/containers/deadletters
```

Read dead-lettered events like any other blobs, for example with `ContainerClient.list_blobs()` in the `azure-storage-blob` package. Fix the handler, then republish the events you still need. Set an alert on the container or on the subscription's dead-lettered event metric so failures don't go unnoticed.

## Webhook validation

Event Grid won't push events to an endpoint that hasn't proved it wants them. This stops anyone from using Event Grid to flood someone else's URL.

- **Event Grid schema**: when you create the subscription, Event Grid posts a `Microsoft.EventGrid.SubscriptionValidationEvent`. Its `data.validationCode` must be echoed back in a 200 response as `{"validationResponse": "<code>"}`. A `validationUrl` is also included, for a manual GET if your code can't answer.
- **CloudEvents schema**: Event Grid sends an HTTP **OPTIONS** request with a `WebHook-Request-Origin` header (the abuse-protection handshake). Reply with 200 and a `WebHook-Allowed-Origin` header that names that origin.

The **Azure Functions** Event Grid trigger answers the handshake for you, which is one reason to prefer it over a plain HTTP function.

## Batching and delivery properties

For high volume, a subscription can deliver events in **batches**: set the maximum events per batch and a preferred batch size in kilobytes. The handler then receives an array and must accept or reject the batch as a whole. **Delivery properties** add custom HTTP headers to each delivery, either fixed values (for example a secret header the webhook checks, which you can mark as secret) or values taken from the event.

## Idempotent handlers

At-least-once delivery means **duplicates**: an event can arrive again if your handler succeeded but its response was lost. Delivery **order isn't guaranteed** either. So:

```python
def handle(event: dict) -> None:
    if seen.exists(event["id"]):        # for example a table or cache keyed by event id
        return
    process(event)
    seen.add(event["id"])
```

- Use the event `id` to skip events already processed.
- Make the work itself safe to repeat: upserts, not inserts.
- Don't rely on order; compare timestamps or versions in the data when order matters.
- Return a success code quickly, and hand slow work to a queue.

## Try it

1. Create a custom topic and a storage account with a container named `deadletters`.
2. Create a subscription to a webhook URL that returns an error, with `--max-delivery-attempts 1` and the dead-letter endpoint.
3. Publish one event, wait a few minutes, and find the blob in `deadletters`.
4. Open it and read the dead-letter reason.
5. Clean up: delete the resource group.

## Exam tips

- Defaults: retries with exponential back-off for up to 24 hours or 30 attempts.
- To keep failed events, configure dead-lettering to a Blob Storage container; otherwise they are dropped.
- Webhooks must pass validation; the Functions Event Grid trigger handles it.
- Handlers must be idempotent and must not depend on order.

## Key terms

- **Dead-lettering**: saving undeliverable events to a storage container.
- **Validation handshake**: proof that an endpoint agrees to receive events.
- **Idempotent**: safe to run more than once with the same result.
