# Event-driven scaling with KEDA in Azure Container Apps

Orders arrive in an Azure Service Bus queue in bursts. At night the queue is empty; at nine in the morning it holds thousands of messages. A fixed number of workers is either idle and costing money, or far behind. Azure Container Apps uses **KEDA** (Kubernetes Event-driven Autoscaling) to match the number of workers to the work waiting, all the way down to zero.

KEDA is like a shift manager who watches the queue at the counter and calls in more staff when it grows, then sends them home when it's quiet.

## The scale model

- Each **revision** has a **minimum** and a **maximum** number of replicas. Scale rules decide where it sits between them.
- With **min replicas 0**, the app **scales to zero** when there is nothing to do. On the Consumption profile you don't pay for compute while it is scaled to zero.
- KEDA checks each rule's event source on a **polling interval** and waits for a **cool-down period** before it removes the last replicas. Check the current documentation for the defaults.
- **Replicas are not revisions.** In multiple revision mode, each active revision scales on its own, with its own rules.
- With several rules, the app scales to whichever rule asks for the most replicas.

## Built-in rules and custom KEDA rules

| Rule | Scales on | Scale to zero? |
|---|---|---|
| HTTP | Concurrent requests per replica | Yes |
| TCP | Concurrent connections per replica | Yes |
| CPU / memory | Resource use | **No**: a replica must run to report usage |
| Custom (KEDA scaler) | Any KEDA event source | Yes |

A **custom rule** names a KEDA scaler by **type** and passes its **metadata**:

| Scaler type | Typical metadata |
|---|---|
| `azure-servicebus` | `queueName` (or `topicName` and `subscriptionName`), `namespace`, `messageCount` |
| `azure-queue` | `queueName`, `accountName`, `queueLength` |
| `redis` | `address`, `listName`, `listLength` |
| `postgresql` | `query`, `targetQueryValue` |

The metadata names come from the KEDA scaler documentation, so check them there for each scaler.

## Worked example: a Service Bus worker

For an `azure-servicebus` rule, KEDA reads the queue's message count and aims for about one replica per `messageCount` messages. With `messageCount=5` and 40 messages waiting, it asks for 8 replicas, within the min and max you set. As the workers complete messages, the count falls, KEDA removes replicas, and after the cool-down the app returns to zero. Scaling from zero takes a moment, because the first replica must start before the first message is processed.

```bash
az containerapp update --name orders-worker --resource-group rg-aca \
  --min-replicas 0 --max-replicas 10 \
  --scale-rule-name orders-queue --scale-rule-type azure-servicebus \
  --scale-rule-metadata "queueName=orders" "namespace=sb-demo" "messageCount=5" \
  --scale-rule-identity system
```

## Authenticating the scaler

The scaler needs permission to read the event source. There are two ways:

- **A secret:** store a connection string as an app secret and map it to the scaler's parameter, for example `--secrets "sb-conn=<connection-string>" --scale-rule-auth "connection=sb-conn"`.
- **A managed identity:** where the scaler supports it, use `--scale-rule-identity` with `system` or a user-assigned identity's resource ID. Give that identity a role that can read the queue's runtime properties; Microsoft's KEDA workload identity guide uses Azure Service Bus Data Owner on the namespace. Check the current documentation for the least-privileged option. Include the `namespace` in the metadata so KEDA knows where to connect.

The scaler's access and the worker's access are separate. The worker code still needs its own role, such as **Azure Service Bus Data Receiver**, to receive and complete messages.

## Watching it scale

- `az containerapp replica list --name orders-worker --resource-group rg-aca -o table` shows the running replicas.
- `az containerapp logs show --name orders-worker --resource-group rg-aca --type system --follow` streams **system logs**, including scaler errors such as failed authentication.
- In Log Analytics, the **ContainerAppSystemLogs** table (or `ContainerAppSystemLogs_CL`, depending on the environment's logging setup) holds the same events, and the **Replica Count** metric shows the curve over time.

## Try it

You need an Azure subscription and Cloud Shell (Bash). A Basic Service Bus namespace, the Consumption profile and Log Analytics ingestion are billed for use; check the current pricing page. This uses a connection string secret for the scaler to keep the steps short.

1. Create a namespace, a queue and an environment (namespace names are globally unique):
   ```bash
   SB=sb-keda-demo-12345
   az group create --name rg-keda --location eastus
   az servicebus namespace create --resource-group rg-keda --name $SB --sku Basic
   az servicebus queue create --resource-group rg-keda --namespace-name $SB --name orders
   az containerapp env create --name cae-keda --resource-group rg-keda --location eastus
   ```
2. Create a worker that scales on the queue (the sample image doesn't read messages, so the queue won't drain):
   ```bash
   CONN=$(az servicebus namespace authorization-rule keys list --resource-group rg-keda \
     --namespace-name $SB --name RootManageSharedAccessKey --query primaryConnectionString -o tsv)
   az containerapp create --name orders-worker --resource-group rg-keda --environment cae-keda \
     --image mcr.microsoft.com/k8se/quickstart:latest --min-replicas 0 --max-replicas 10 \
     --secrets "sb-conn=$CONN" --scale-rule-name orders-queue --scale-rule-type azure-servicebus \
     --scale-rule-metadata "queueName=orders" "messageCount=5" --scale-rule-auth "connection=sb-conn"
   ```
3. Give yourself Azure Service Bus Data Sender on the namespace:
   ```bash
   SB_ID=$(az servicebus namespace show -g rg-keda -n $SB --query id -o tsv)
   az role assignment create --assignee $(az ad signed-in-user show --query id -o tsv) \
     --role "Azure Service Bus Data Sender" --scope $SB_ID
   ```
   Then run `pip install azure-servicebus azure-identity`, and send 40 messages with this script. If the script returns 401 or 403, wait a few minutes for the role to apply.
   ```python
   from azure.identity import DefaultAzureCredential
   from azure.servicebus import ServiceBusClient, ServiceBusMessage

   NS = "sb-keda-demo-12345.servicebus.windows.net"
   with ServiceBusClient(NS, DefaultAzureCredential()) as client:
       with client.get_queue_sender("orders") as sender:
           sender.send_messages([ServiceBusMessage(f"order {i}") for i in range(40)])
   ```
4. Run `az containerapp replica list --name orders-worker --resource-group rg-keda -o table` a few times. The replica count rises toward 8.
5. Clean up: `az group delete --name rg-keda --yes`.

## Exam tips

- "Scale to zero when idle" rules out **CPU and memory** rules; use HTTP, TCP or a custom KEDA rule with min replicas 0.
- In the exam, a queue-based scale rule is a custom rule with `--scale-rule-type azure-servicebus` and metadata such as `queueName` and `messageCount`.
- "No connection string for the scaler" points to `--scale-rule-identity` with a managed identity.
- `messageCount` is the target per replica, not a total; max replicas still caps the result.
- Scaling problems show up in the **system logs**, not the console logs.

## Key terms

- **KEDA**: Kubernetes Event-driven Autoscaling, the engine behind Container Apps scale rules.
- **Scaler**: a KEDA component that reads one kind of event source.
- **Scale to zero**: running no replicas while there is no work.
- **Cool-down period**: how long KEDA waits before removing the last replicas.
