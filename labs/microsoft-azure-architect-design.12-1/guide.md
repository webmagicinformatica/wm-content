# Lab: React to blob uploads with Azure Event Grid and a Service Bus queue

**Goal:** route blob-created events from a storage account through Azure Event Grid into a Service Bus queue, filter them by container and file type, and process one message with peek-lock.

**Where and cost:** your own Azure subscription: the Azure portal and the Azure CLI in Azure Cloud Shell (Bash). About 15 minutes. Service Bus Standard bills by the hour, so finish and clean up the same day; the lab costs well under one US dollar.

**Before you start:** sign in to the Azure portal as Owner or Contributor of the practice subscription and open **Cloud Shell** (Bash). Use one region throughout, for example `westeurope`.

## 1. Create the storage account and the queue

```bash
RG=rg-az305-events
LOC=westeurope
SA=staz305evt$RANDOM
SB=sb-az305-$RANDOM
az provider register --namespace Microsoft.EventGrid --wait
az group create -n $RG -l $LOC
az storage account create -n $SA -g $RG -l $LOC --sku Standard_LRS --kind StorageV2
az storage container create --account-name $SA -n uploads --auth-mode key
az servicebus namespace create -g $RG -n $SB -l $LOC --sku Standard
az servicebus queue create -g $RG --namespace-name $SB -n new-files
```

## 2. Create the system topic and the event subscription

A system topic represents the events an Azure service publishes. The event subscription decides which events go where.

```bash
SA_ID=$(az storage account show -g $RG -n $SA --query id -o tsv)
Q_ID=$(az servicebus queue show -g $RG --namespace-name $SB -n new-files --query id -o tsv)
az eventgrid system-topic create -g $RG -n st-uploads -l $LOC \
  --topic-type Microsoft.Storage.StorageAccounts --source $SA_ID
az eventgrid system-topic event-subscription create -g $RG --system-topic-name st-uploads -n to-queue \
  --endpoint-type servicebusqueue --endpoint $Q_ID \
  --included-event-types Microsoft.Storage.BlobCreated \
  --subject-begins-with /blobServices/default/containers/uploads/
```

In the portal, open the storage account and select **Events**: the subscription `to-queue` is listed with the endpoint type **Service Bus Queue**.

## 3. Upload blobs and peek the messages

1. Upload three files:

   ```bash
   for f in one two three; do
     echo "file $f" > $f.json
     az storage blob upload --account-name $SA --auth-mode key -c uploads -f $f.json -n $f.json
   done
   ```

2. In the portal, open the Service Bus namespace, then **Entities** > **Queues** > **new-files**. The **Active message count** shows 3 (refresh after a few seconds).
3. Select **Service Bus Explorer**. Keep **Peek Mode** and select **Peek from start**.
4. Select a message and read its body. It's an Event Grid event in JSON: find `eventType` (`Microsoft.Storage.BlobCreated`), `subject` and `data.url`, the full blob URL. Peeking doesn't remove or lock the messages.

## 4. Filter to CSV files only

1. Add a suffix filter to the subscription:

   ```bash
   az eventgrid system-topic event-subscription update -g $RG --system-topic-name st-uploads -n to-queue \
     --subject-begins-with /blobServices/default/containers/uploads/ --subject-ends-with .csv
   ```

   In the portal the same setting is in the storage account's **Events** > **Event Subscriptions** > **to-queue** > **Filters** > **Subject Filters**.

2. Upload one text file and one CSV file:

   ```bash
   echo "note" > note.txt; echo "id,name" > data.csv
   az storage blob upload --account-name $SA --auth-mode key -c uploads -f note.txt -n note.txt
   az storage blob upload --account-name $SA --auth-mode key -c uploads -f data.csv -n data.csv
   ```

3. Refresh the queue. The active message count goes from 3 to 4: only `data.csv` produced an event. Filtering happens in Event Grid, so the handler never sees events it doesn't need.

## 5. Receive and complete a message

1. In **Service Bus Explorer**, switch to **Receive Mode** and select **Receive messages**.
2. Set **Number of messages** to 1 and **Receive Mode** to **PeekLock**, then select **Receive**.
3. Select the received message and then **Complete**. The active message count drops by one. If you select **Abandon** instead, the lock is released and the message is delivered again.
4. Open the queue's **Overview** and **Properties**. Note **Max delivery count** (10 by default): a message delivered that many times without being completed moves to the **dead-letter queue**. The **Dead-letter message count** is 0.
5. Check the same from the CLI:

   ```bash
   az servicebus queue show -g $RG --namespace-name $SB -n new-files \
     --query "{active:countDetails.activeMessageCount, deadLetter:countDetails.deadLetterMessageCount, maxDelivery:maxDeliveryCount}"
   ```

## Check your work

- Each matching upload created one queue message containing the blob URL.
- The `.txt` upload produced no message after the filter change; the `.csv` upload produced one.
- The message you completed left the queue, and the dead-letter count stayed at 0.

## Clean up

Nothing from this lab is needed by the next one. Delete everything the same day, because the Service Bus namespace bills by the hour:

```bash
az group delete -n $RG --yes
```

This removes the storage account, the system topic with its subscription, and the Service Bus namespace. The lab costs well under one US dollar.
