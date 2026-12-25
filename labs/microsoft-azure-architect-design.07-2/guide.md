# Lab: Choose a Cosmos DB partition key and consistency level, and measure the cost in request units

**Goal:** see why the partition key decides cost and scale in Azure Cosmos DB: load the same orders into a container, compare the request units (RU) of a single-partition query and a cross-partition query, and look at the consistency levels you can choose.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash) and the Azure portal's Data Explorer. About 30 minutes. Free with the Cosmos DB free tier (the first 1,000 RU/s and 25 GB of an account, one free-tier account per subscription). If you've already used free tier in this subscription, the 400 RU/s container costs a few US cents an hour: delete it the same day.

**Before you start:** sign in as Owner or Contributor of the practice subscription and open Cloud Shell (Bash). Watch the lessons on semi-structured data and Cosmos DB in this section.

## 1. Create a free-tier account

```bash
RG=rg-az305-cosmos
LOC=westeurope
ACC=cosmos-az305-$RANDOM
az group create -n $RG -l $LOC
az cosmosdb create -g $RG -n $ACC --locations regionName=$LOC failoverPriority=0 isZoneRedundant=false \
  --enable-free-tier true --default-consistency-level Session
az cosmosdb sql database create -g $RG -a $ACC -n shop
az cosmosdb sql container create -g $RG -a $ACC -d shop -n orders --partition-key-path /customerId --throughput 400
```

Account creation takes about five minutes. If it fails with a message that free tier is already used in the subscription, run it again without `--enable-free-tier true`.

## 2. Load sample orders

1. In the portal, open the account > **Data Explorer** > `shop` > `orders` > **Items** > **New Item**.
2. Add these items one at a time (**Save** after each):

   ```json
   { "id": "o1", "customerId": "c-asha", "total": 40, "status": "shipped" }
   ```
   ```json
   { "id": "o2", "customerId": "c-asha", "total": 15, "status": "open" }
   ```
   ```json
   { "id": "o3", "customerId": "c-ben", "total": 99, "status": "open" }
   ```
   ```json
   { "id": "o4", "customerId": "c-chen", "total": 23, "status": "shipped" }
   ```

## 3. Compare query costs

In **Data Explorer**, select `orders` > **New SQL Query** and run each query. After each, open **Query Stats** and note **Request Charge**.

1. Point read: open item `o1` from the **Items** list. Reading one item by its `id` and partition key is the cheapest operation, about 1 RU for a small item.
2. Single-partition query:

   ```sql
   SELECT * FROM c WHERE c.customerId = "c-asha"
   ```

3. Cross-partition query:

   ```sql
   SELECT * FROM c WHERE c.status = "open"
   ```

With four items the numbers are small (a few RU each), but the cross-partition query costs more and its cost grows with the number of physical partitions, because it fans out to all of them. A query that includes the partition key goes to one partition only.

Design rule: pick a partition key with many distinct values that appears in most queries (here `customerId` for "my orders"). A key like `status` would put most items in a few hot partitions.

## 4. Look at consistency

1. Open the account > **Settings > Default consistency**. The account uses **Session** (what you set).
2. Read the five levels shown: **Strong**, **Bounded staleness**, **Session**, **Consistent prefix** and **Eventual**. Stronger levels cost more RU for reads and add latency across regions; Session gives read-your-own-writes to each client, which most apps need.
3. Note that a client can request a weaker level than the account default per request, never a stronger one.

## 5. See the throughput settings

1. Open `orders` > **Scale & Settings**. Throughput is **Manual** 400 RU/s. Read the **Autoscale** option: it scales between 10% and 100% of a maximum you set, and you pay for the highest RU/s reached each hour.
2. Note the alternative for spiky, low-traffic workloads: a **serverless** account (no provisioned throughput, billed per RU consumed), chosen when you create the account.

## Check your work

- `orders` has partition key `/customerId` and four items.
- You noted the request charge of the single-partition and cross-partition queries.
- You can say when you'd choose Session over Strong, and autoscale or serverless over manual throughput.

## Clean up

```bash
az group delete -n $RG --yes
```

Deleting the account also frees its free-tier slot for another account in the subscription.

## Troubleshooting

- **`Free tier has already been applied`:** another account in the subscription uses free tier. Create the account without it and delete it the same day.
- **Query Stats are missing:** select **Query Stats** next to **Results** after the query finishes.
- **`--throughput` is rejected:** the account was created as serverless, which has no provisioned throughput. Recreate it with the command in step 1.
