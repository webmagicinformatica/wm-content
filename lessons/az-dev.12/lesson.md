# The Azure Cosmos DB change feed and the change feed processor

Every time an editor saves a help article in Azure Cosmos DB, its embedding must be refreshed, the cache entry dropped and the search index updated. You could add all of that to the save code, but then one slow step slows every save, and one failure loses the update. The **change feed** gives you a better place for that work: a durable log of changes that other code reads at its own pace.

## What the change feed is

The change feed is a persistent record of **inserts and updates** in a container, in the order they happened **within each partition key value**. There is no order guarantee across different partition keys. It is on for every container, and reading it uses request units like any other read.

There are two modes:

| Mode | What you get |
|---|---|
| **Latest version** (default) | The latest version of each changed item. **Deletes are not included**, and several quick updates to one item may appear as one change |
| **All versions and deletes** | Every change, including deletes and intermediate versions, kept for a retention window. Needs continuous backup on the account; check the current documentation for its status and limits |

In latest-version mode, handle deletes with a **soft delete**: set a flag such as `"deleted": true`, which is an update the feed delivers, and set a `ttl` on the item so Cosmos DB removes it later.

## Ways to read it

- **Azure Functions Cosmos DB trigger**: the simplest option. The Functions host reads the feed and calls your function with batches of changed items. Works in Python.
- **Change feed processor**: a library in the **.NET and Java SDKs** that runs inside your own service and spreads the work across instances.
- **Pull model**: you ask for changes and keep the **continuation token** yourself. This is how Python code reads the feed directly.

## How the change feed processor works

The processor has four parts:

1. The **monitored container**: the data whose changes you want.
2. The **lease container**: a small container where each **lease** records one range of partitions and a checkpoint, the position read so far.
3. The **compute instances**: each one starts the processor with its own **instance name** (host name).
4. The **delegate**: your code that handles each batch of changes.

Instances share the leases. Start a second instance and the leases are rebalanced, so each instance reads some of the partitions. If one stops, the others take over its leases from their last checkpoints. The Functions trigger uses the same lease mechanism, which is why it also needs a lease container.

You choose where to start: **now** (the default for a new processor), **the beginning** of the container's history, or **a point in time**. After the first run, the checkpoints in the leases decide.

Delivery is **at least once**. If a handler fails after doing part of its work, the batch can be delivered again. Make handlers **idempotent**: upserting by id, or checking the item's `_etag` or `_ts` against what you processed, makes a repeat harmless.

## The Functions trigger in Python

```python
import logging
import azure.functions as func

app = func.FunctionApp()

@app.cosmos_db_trigger(arg_name="docs", connection="CosmosDb",
                       database_name="content", container_name="articles",
                       lease_container_name="leases",
                       create_lease_container_if_not_exists=True)
def on_article_change(docs: func.DocumentList):
    for doc in docs:
        logging.info("changed: %s", doc["id"])
        # create the embedding, update the cache, write to the search index
```

For an identity-based connection, set the app setting `CosmosDb__accountEndpoint` to `https://my-account.documents.azure.com:443/` instead of a connection string, and give the function app's managed identity **Cosmos DB Built-in Data Contributor**. It needs write access because the trigger updates leases. With a data-plane role alone, the trigger can't create the lease container, so create `leases` (partition key `/id`) ahead of time.

## The pull model in Python

```python
feed = container.query_items_change_feed(start_time="Beginning")
for item in feed:
    handle(item)
token = container.client_connection.last_response_headers["etag"]
# later: continue from where you stopped
feed = container.query_items_change_feed(continuation=token)
```

Store the token somewhere durable, such as a Cosmos DB item or blob, so a restart resumes instead of starting again. To spread work across workers yourself, read per **feed range** (`container.read_feed_ranges()`); check the SDK documentation for the exact options in your version.

## Typical uses

- Generate **embeddings** for new or changed documents, for vector search.
- Update or invalidate a **cache**, such as Azure Managed Redis.
- Write to a **search index** or an analytics store.
- Publish **events** for downstream services, for example to Azure Service Bus or Azure Event Grid.

One caution: if the handler writes back to the same container, that write is a change too. Guard against loops, for example by skipping items whose text hasn't changed.

## Try it

1. Create a function app (Python, Flex Consumption) and a Cosmos DB account with a `content` database, an `articles` container, and a `leases` container with partition key `/id`.
2. Add the trigger above, and deploy. Grant the function app's identity Cosmos DB Built-in Data Contributor and set `CosmosDb__accountEndpoint`.
3. Insert two items in Data Explorer and watch the function's logs.
4. Delete one item and notice that no change arrives.
5. Clean up: delete the resource group.

## Exam tips

- Latest-version mode delivers inserts and updates, **not deletes**; use a soft-delete flag with TTL.
- The change feed processor and the Functions trigger both need a **lease container**.
- Order is guaranteed only within a partition key value.
- Delivery is at least once, so handlers must be **idempotent**.
- Python reads the feed through the **Functions trigger** or the **pull model**.

## Key terms

- **Lease**: a record of which instance owns a range of partitions, and how far it has read.
- **Monitored container**: the container whose changes are processed.
- **Pull model**: reading the change feed on demand with a continuation token.
- **Soft delete**: marking an item as deleted with an update instead of removing it.
