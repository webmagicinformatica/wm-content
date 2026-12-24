# Lab: Send, receive and dead-letter Service Bus messages from Python

**Goal:** create a Service Bus namespace with a queue and a filtered topic subscription, send and receive messages from Python with your Microsoft Entra identity, push a bad message to the dead-letter queue and read why it is there.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 25 minutes. The Standard tier has a base charge per hour plus operations (check the current pricing page); delete the namespace at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Register the provider once: `az provider register -n Microsoft.ServiceBus --wait`
- Choose a unique namespace name: `SB=sb-ai200-$RANDOM; echo $SB`

## 1. Create the namespace, queue, topic and subscriptions

```bash
az servicebus namespace create -g rg-ai200-labs -n $SB --sku Standard --location eastus
az servicebus queue create -g rg-ai200-labs --namespace-name $SB -n jobs --max-delivery-count 3
az servicebus topic create -g rg-ai200-labs --namespace-name $SB -n orders
az servicebus topic subscription create -g rg-ai200-labs --namespace-name $SB --topic-name orders -n all
az servicebus topic subscription create -g rg-ai200-labs --namespace-name $SB --topic-name orders -n eu
az servicebus topic subscription rule delete -g rg-ai200-labs --namespace-name $SB --topic-name orders --subscription-name eu -n '$Default'
az servicebus topic subscription rule create -g rg-ai200-labs --namespace-name $SB --topic-name orders --subscription-name eu \
  -n eu-only --filter-sql-expression "region = 'eu'"
```

The `eu` subscription's default rule (which accepts everything) is replaced by a SQL filter on the `region` application property. `all` keeps its default rule.

## 2. Give yourself data access

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
SB_ID=$(az servicebus namespace show -g rg-ai200-labs -n $SB --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User \
  --role "Azure Service Bus Data Owner" --scope $SB_ID
export SB_HOST=$SB.servicebus.windows.net
pip install --quiet azure-servicebus
```

Data Owner lets you send, receive and manage messages for this lab. An app would get only **Data Sender** or **Data Receiver**. Role assignments can take a minute or two to apply.

## 3. Send messages

```bash
cat > send.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusMessage

with ServiceBusClient(os.environ["SB_HOST"], DefaultAzureCredential()) as client:
    with client.get_queue_sender("jobs") as sender:
        sender.send_messages([ServiceBusMessage(f"job {i}", message_id=f"job-{i}") for i in range(1, 5)])
        sender.send_messages(ServiceBusMessage("bad job", message_id="job-bad", application_properties={"bad": True}))
    with client.get_topic_sender("orders") as sender:
        for i, region in enumerate(["eu", "us", "eu"], start=1):
            sender.send_messages(ServiceBusMessage(f"order {i}", application_properties={"region": region}))
print("sent")
PY
python send.py
```

If you see an authorization error, wait a minute for the role assignment and run it again.

## 4. Receive with peek-lock and dead-letter the bad message

```bash
cat > receive.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient

with ServiceBusClient(os.environ["SB_HOST"], DefaultAzureCredential()) as client:
    for attempt in range(1, 10):
        with client.get_queue_receiver("jobs", max_wait_time=5) as receiver:
            msgs = receiver.receive_messages(max_message_count=10, max_wait_time=5)
            if not msgs:
                if attempt > 3:
                    break
                continue
            for msg in msgs:
                if (msg.application_properties or {}).get(b"bad"):
                    print(f"attempt {attempt}: abandon {msg.message_id} (delivery count {msg.delivery_count})")
                    receiver.abandon_message(msg)
                else:
                    print(f"attempt {attempt}: complete {msg.message_id}")
                    receiver.complete_message(msg)
PY
python receive.py
```

The default receive mode is peek-lock. Good messages are completed and leave the queue. The bad one is abandoned, so it comes back with a higher delivery count; after the queue's maximum of 3 deliveries Service Bus moves it to the dead-letter queue. Application property keys come back as bytes, hence `b"bad"`.

## 5. Read the dead-letter queue and the filtered subscription

```bash
cat > inspect.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusSubQueue

with ServiceBusClient(os.environ["SB_HOST"], DefaultAzureCredential()) as client:
    with client.get_queue_receiver("jobs", sub_queue=ServiceBusSubQueue.DEAD_LETTER, max_wait_time=5) as dlq:
        for msg in dlq.receive_messages(max_message_count=10, max_wait_time=5):
            print("dead-lettered:", msg.message_id, "| reason:", msg.dead_letter_reason)
            dlq.complete_message(msg)
    for sub in ("eu", "all"):
        with client.get_subscription_receiver("orders", sub, max_wait_time=5) as receiver:
            bodies = [str(m) for m in receiver.receive_messages(max_message_count=10, max_wait_time=5)]
            print(sub, "received:", bodies)
PY
python inspect.py
```

The dead-lettered message shows the reason `MaxDeliveryCountExceeded`. The `eu` subscription received only orders 1 and 3; `all` received all three. These receivers don't complete the orders, so they return to their subscriptions when the locks expire.

## Check your work

- `inspect.py` prints `job-bad` with the reason `MaxDeliveryCountExceeded`.
- `eu` received only the two orders with `region = 'eu'`, and `all` received three.

## Clean up

Delete the namespace (the Standard tier has a base charge):

```bash
az servicebus namespace delete -g rg-ai200-labs -n $SB
```
