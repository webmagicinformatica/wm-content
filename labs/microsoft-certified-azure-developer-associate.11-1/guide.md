# Lab: Publish custom events and route them to a Service Bus queue with filters

**Goal:** create an Event Grid custom topic that accepts CloudEvents, subscribe a Service Bus queue to it with an event-type filter and a subject filter, publish events from Python with your Microsoft Entra identity, and check that only the matching events arrive.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 25 minutes. Event Grid bills per million operations (this lab uses a handful); the Service Bus Standard namespace has a base charge per hour. Delete both at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Register the providers once:

```bash
az provider register -n Microsoft.EventGrid --wait
az provider register -n Microsoft.ServiceBus --wait
```

- Choose unique names: `SB=sb-evt-$RANDOM; TOPIC=egt-ai200-$RANDOM; echo $SB $TOPIC`

## 1. Create the queue that will receive events

```bash
az servicebus namespace create -g rg-ai200-labs -n $SB --sku Standard --location eastus
az servicebus queue create -g rg-ai200-labs --namespace-name $SB -n events
QUEUE_ID=$(az servicebus queue show -g rg-ai200-labs --namespace-name $SB -n events --query id -o tsv)
```

## 2. Create a custom topic for CloudEvents

```bash
az eventgrid topic create -g rg-ai200-labs -n $TOPIC -l eastus --input-schema cloudeventschemav1_0
TOPIC_ID=$(az eventgrid topic show -g rg-ai200-labs -n $TOPIC --query id -o tsv)
export TOPIC_ENDPOINT=$(az eventgrid topic show -g rg-ai200-labs -n $TOPIC --query endpoint -o tsv)
```

## 3. Subscribe the queue with filters

```bash
az eventgrid event-subscription create -n eu-orders --source-resource-id $TOPIC_ID \
  --endpoint-type servicebusqueue --endpoint $QUEUE_ID \
  --event-delivery-schema cloudeventschemav1_0 \
  --included-event-types com.contoso.order.created \
  --subject-begins-with /orders/eu
```

Only events of type `com.contoso.order.created` whose subject starts with `/orders/eu` are delivered to the queue. Everything else is filtered out.

## 4. Give yourself rights to publish and read

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User --role "EventGrid Data Sender" --scope $TOPIC_ID
az role assignment create --assignee-object-id $ME --assignee-principal-type User --role "Azure Service Bus Data Receiver" \
  --scope $(az servicebus namespace show -g rg-ai200-labs -n $SB --query id -o tsv)
export SB_HOST=$SB.servicebus.windows.net
pip install --quiet azure-eventgrid azure-servicebus
```

Publishing an event is a data-plane action, so you need **EventGrid Data Sender** even as the subscription's Owner. Allow a minute or two for the roles to apply.

## 5. Publish four events

```bash
cat > publish.py <<'PY'
import os
from azure.core.messaging import CloudEvent
from azure.eventgrid import EventGridPublisherClient
from azure.identity import DefaultAzureCredential

client = EventGridPublisherClient(os.environ["TOPIC_ENDPOINT"], DefaultAzureCredential())
events = [
    CloudEvent(source="/shop", type="com.contoso.order.created", subject="/orders/eu/1001", data={"orderId": 1001}),
    CloudEvent(source="/shop", type="com.contoso.order.created", subject="/orders/us/1002", data={"orderId": 1002}),
    CloudEvent(source="/shop", type="com.contoso.order.cancelled", subject="/orders/eu/1003", data={"orderId": 1003}),
    CloudEvent(source="/shop", type="com.contoso.order.created", subject="/orders/eu/1004", data={"orderId": 1004}),
]
client.send(events)
print("published", len(events))
PY
python publish.py
```

## 6. Read the queue

```bash
cat > read.py <<'PY'
import json
import os
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient

with ServiceBusClient(os.environ["SB_HOST"], DefaultAzureCredential()) as client:
    with client.get_queue_receiver("events", max_wait_time=10) as receiver:
        for msg in receiver.receive_messages(max_message_count=10, max_wait_time=10):
            event = json.loads(str(msg))
            print(event["type"], event["subject"], event["data"])
            receiver.complete_message(msg)
PY
python read.py
```

Event Grid delivers each event as one Service Bus message whose body is the CloudEvent. If nothing prints, wait a few seconds and run it again.

## Check your work

- `read.py` prints exactly two events: `/orders/eu/1001` and `/orders/eu/1004`, both `com.contoso.order.created`.
- The US order and the cancelled order never reach the queue.

## Clean up

```bash
az eventgrid topic delete -g rg-ai200-labs -n $TOPIC
az servicebus namespace delete -g rg-ai200-labs -n $SB
```
