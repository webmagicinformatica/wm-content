# Azure Cosmos DB for NoSQL with the Python SDK: accounts, containers, items and queries

A product catalogue API gets thousands of requests a minute. Most of them fetch one product by its id, and a few list every product in a category. In Azure Cosmos DB for NoSQL, these two requests can differ a lot in cost and speed. The difference comes from the partition key and from how you call the SDK. This page shows the resource model, the Python calls, and the choices that keep requests cheap.

## The resource model

| Level | What it is |
|---|---|
| **Account** | The endpoint (`https://<account>.documents.azure.com`), regions, consistency default, capacity mode |
| **Database** | A namespace for containers; can share throughput between them |
| **Container** | Holds items; has the **partition key**, indexing policy and throughput |
| **Item** | One JSON document with an `id` |

The **partition key** is a property path, such as `/category`, chosen when you create the container. You can't change it later without moving the data to a new container. Items with the same key value form a **logical partition**, which has a storage limit (check the current documentation). Cosmos DB spreads logical partitions across **physical partitions**, which it manages for you. A good key has many distinct values, spreads requests evenly, and appears in your most common filters.

The `id` is unique only within a logical partition, so an item's full address is its **id plus its partition key value**.

## Connect with Microsoft Entra ID

```python
from azure.identity import DefaultAzureCredential
from azure.cosmos import CosmosClient

client = CosmosClient("https://my-account.documents.azure.com:443/",
                      credential=DefaultAzureCredential())
container = client.get_database_client("shop").get_container_client("products")
```

Install `azure-cosmos` and `azure-identity`. Create one client and reuse it for the life of the process.

Reading and writing items is a **data-plane** operation, so the identity needs a Cosmos DB data-plane role, such as **Cosmos DB Built-in Data Contributor**. Control-plane roles like Contributor manage the account but can't read or write items. Data-plane roles are assigned with their own command:

```bash
az cosmosdb sql role assignment create --account-name my-account \
  --resource-group rg-data --scope "/" \
  --role-definition-name "Cosmos DB Built-in Data Contributor" \
  --principal-id <object-id-of-your-identity>
```

With Entra ID, the data-plane roles also don't cover creating databases and containers. Create those with the Azure CLI, Bicep or the portal. Account keys still work as a fallback, but they grant full access and must be rotated, so prefer Entra ID and consider disabling key access.

## Item operations

```python
item = {"id": "p1", "category": "books", "name": "Cloud Patterns", "stock": 12}
container.create_item(item)                       # fails if the id exists
container.upsert_item(item)                       # create or replace
doc = container.read_item(item="p1", partition_key="books")
container.patch_item(item="p1", partition_key="books",
    patch_operations=[{"op": "incr", "path": "/stock", "value": -1}])
container.delete_item(item="p1", partition_key="books")
```

- `read_item` is a **point read**: id plus partition key. It goes straight to one partition and is the cheapest way to fetch one item.
- `replace_item` sends the whole document; `patch_item` changes only some properties.
- Missing items raise `CosmosResourceNotFoundError`.

## Queries

```python
for p in container.query_items(
        query="SELECT c.id, c.name FROM c WHERE c.category = @cat",
        parameters=[{"name": "@cat", "value": "books"}],
        partition_key="books"):
    print(p["name"])
```

Always pass values as **parameters**, never by joining strings. With `partition_key`, the query runs in **one partition**. Without it, a filter that doesn't include the key becomes a **cross-partition query** that fans out to every physical partition, which costs more as data grows. Pass `enable_cross_partition_query=True` when you really need that.

For pagination, set `max_item_count` and read page by page. The pager's `continuation_token` lets a later request, for example the next page of an API, continue where the last one stopped:

```python
pager = container.query_items(query="SELECT * FROM c", partition_key="books",
                              max_item_count=20).by_page(token)
page = list(next(pager))
token = pager.continuation_token
```

## Concurrency, TTL and system properties

Every item carries system properties: `_ts` (last change time, in seconds) and `_etag` (a version that changes on every write). For **optimistic concurrency**, send the ETag back on update:

```python
from azure.core import MatchConditions
container.replace_item(item=doc["id"], body=doc,
    etag=doc["_etag"], match_condition=MatchConditions.IfNotModified)
```

If someone else changed the item first, the call fails with HTTP 412 and you re-read and retry.

**Time to live (TTL)** deletes items automatically. Turn it on for the container (a default TTL, or `-1` for "on, no default"), then set `ttl` in seconds on items that should expire.

## Batches and capacity

A **transactional batch** runs several operations on **one logical partition** as a unit: all succeed or none do. In Python, use `container.execute_item_batch(batch_operations=..., partition_key="cart-42")`. **Bulk** execution, for loading many items fast, is not transactional; check which SDKs support it.

- **Provisioned throughput**: you reserve request units per second, set manually or with **autoscale**, which scales between a tenth of the maximum and the maximum.
- **Serverless**: pay per request; suits low or spiky traffic.
- **Free tier**: one account per subscription gets some throughput and storage free; check the current pricing page.

## Try it

1. Create a free-tier or serverless account, a database `shop` and a container `products` with partition key `/category` in the portal.
2. Assign yourself Cosmos DB Built-in Data Contributor with the command above, then `az login`.
3. Run the connect and item code. Read the item back with `read_item`.
4. Run the query with and without `partition_key`.
5. Clean up: delete the resource group.

## Exam tips

- A **point read** (id plus partition key) is the cheapest read; prefer it to a query by id.
- Identities need a **data-plane** role such as Cosmos DB Built-in Data Contributor to work with items.
- Use parameters (`@name`) in queries, and include the partition key to avoid cross-partition fan-out.
- Optimistic concurrency uses the `_etag` with an if-match condition; a conflict returns 412.
- Transactional batches only work inside one logical partition.

## Key terms

- **Logical partition**: all items with the same partition key value.
- **Point read**: fetching one item by id and partition key.
- **Continuation token**: a marker to resume a paged query.
- **ETag**: an item version used for optimistic concurrency.
