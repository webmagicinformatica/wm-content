# Lab: Scale a container app on Service Bus queue length with a KEDA rule and a managed identity

**Goal:** use event-driven scaling in Azure Container Apps: give a container app a system-assigned managed identity, add a KEDA `azure-servicebus` scale rule that authenticates with that identity, then fill and drain a queue and watch replicas scale out and back to zero.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 30 minutes. Container Apps on the Consumption plan bills per second while replicas run (a few minutes of small replicas cost a fraction of a cent); a Basic Service Bus namespace bills per operation, a fraction of a cent for this lab. Delete everything at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`). You did the Container Apps lab and the Service Bus lab of this course.
- Choose a unique namespace name: `SB=sb-ai200k-$RANDOM; echo $SB`

## 1. Create the queue and the environment

```bash
az provider register -n Microsoft.ServiceBus --wait
az servicebus namespace create -g rg-ai200-labs -n $SB --sku Basic --location eastus
az servicebus queue create -g rg-ai200-labs --namespace-name $SB -n jobs
az extension add --name containerapp --upgrade
az containerapp env create -g rg-ai200-labs -n cae-ai200k --location eastus
```

## 2. Create the app with a managed identity

The app here is the quickstart image: it doesn't read the queue, which makes the scaling easy to see (a real worker would receive and complete messages).

```bash
az containerapp create -g rg-ai200-labs -n worker-ca --environment cae-ai200k \
  --image mcr.microsoft.com/k8se/quickstart:latest --cpu 0.25 --memory 0.5Gi \
  --min-replicas 0 --max-replicas 5 --system-assigned
PRINCIPAL=$(az containerapp show -g rg-ai200-labs -n worker-ca --query identity.principalId -o tsv)
SB_ID=$(az servicebus namespace show -g rg-ai200-labs -n $SB --query id -o tsv)
az role assignment create --assignee-object-id $PRINCIPAL --assignee-principal-type ServicePrincipal \
  --role "Azure Service Bus Data Owner" --scope $SB_ID
```

The KEDA scaler reads the queue's message count through the namespace's management data, which needs **Azure Service Bus Data Owner** for the identity. No connection string is stored in the app.

## 3. Add the KEDA scale rule

```bash
az containerapp update -g rg-ai200-labs -n worker-ca \
  --scale-rule-name queue-length --scale-rule-type azure-servicebus \
  --scale-rule-metadata "queueName=jobs" "namespace=$SB" "messageCount=10" \
  --scale-rule-identity system
az containerapp show -g rg-ai200-labs -n worker-ca --query properties.template.scale -o json
```

Expected: a rule `queue-length` of type `azure-servicebus` with your metadata and `"identity": "system"`, `minReplicas` 0 and `maxReplicas` 5. KEDA aims for one replica per 10 messages waiting.

## 4. Fill the queue and watch it scale out

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User \
  --role "Azure Service Bus Data Owner" --scope $SB_ID
pip install --quiet azure-servicebus
export SB_HOST=$SB.servicebus.windows.net
cat > fill.py <<'PY'
import os, sys
from azure.identity import DefaultAzureCredential
from azure.servicebus import ServiceBusClient, ServiceBusMessage

with ServiceBusClient(os.environ["SB_HOST"], DefaultAzureCredential()) as client:
    if sys.argv[1] == "send":
        with client.get_queue_sender("jobs") as sender:
            sender.send_messages([ServiceBusMessage(f"job {i}") for i in range(50)])
        print("sent 50 messages")
    else:
        with client.get_queue_receiver("jobs", max_wait_time=5) as receiver:
            total = 0
            while batch := receiver.receive_messages(max_message_count=50):
                for m in batch:
                    receiver.complete_message(m)
                total += len(batch)
        print("drained", total, "messages")
PY
sleep 60
python fill.py send
for i in 1 2 3 4 5 6; do sleep 30; az containerapp replica list -g rg-ai200-labs -n worker-ca --query "length(@)"; done
```

Expected: the replica count rises from `0` to `5` within a minute or two (50 messages ÷ 10 per replica). KEDA polls the queue every 30 seconds by default.

## 5. Drain the queue and watch it scale in

```bash
python fill.py drain
for i in $(seq 1 16); do sleep 30; az containerapp replica list -g rg-ai200-labs -n worker-ca --query "length(@)"; done
```

Expected: `drained 50 messages`, then the replica count falls back to `0` after the cool-down period (5 minutes by default). In the portal, the app's **Monitoring > Metrics** chart **Replica Count** shows the rise and fall.

## Check your work

- The scale rule uses `azure-servicebus` with `"identity": "system"` and no secret.
- Replicas went from 0 to 5 with 50 messages queued and back to 0 after draining.

## Clean up

```bash
az containerapp delete -g rg-ai200-labs -n worker-ca --yes
az containerapp env delete -g rg-ai200-labs -n cae-ai200k --yes
az servicebus namespace delete -g rg-ai200-labs -n $SB
az monitor log-analytics workspace list -g rg-ai200-labs --query "[?starts_with(name,'workspace-')].name" -o tsv
```

Delete the workspace the environment created today (the last command lists it; skip any left from earlier labs you still use) with `az monitor log-analytics workspace delete -g rg-ai200-labs -n <name> --yes`. Keep `rg-ai200-labs`.

## Troubleshooting

- **Replicas stay at 0:** the identity's role hasn't applied, or the metadata is wrong. Check the system logs: `az containerapp logs show -g rg-ai200-labs -n worker-ca --type system --tail 50` and look for KEDA scaler errors.
- **A preview warning for `--scale-rule-identity`:** expected; the flag is in preview in the CLI extension.
- **`unrecognized arguments: --scale-rule-identity`:** update the extension with `az extension update --name containerapp`.
- **`fill.py` fails with `Unauthorized`:** your own role assignment hasn't applied yet; wait a minute and run it again.
