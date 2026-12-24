# Request units, indexing policies and consistency levels in Azure Cosmos DB

Your Cosmos DB container is throttling at lunchtime. Writes return status 429, and a product listing that sorts by price costs far more than you expected. You don't need more throughput yet. You need to see what each request costs, and then change the indexing policy, the query shape or the consistency level. Think of request units as the fare a request pays, and a good index as the express lane.

## Request units

Every operation costs **request units (RUs)**, a single measure of CPU, memory and IO. A **point read** of a 1 KB item costs about 1 RU. Writes cost more than reads, larger items cost more than small ones, and queries cost whatever their work takes.

Provisioned throughput is a budget of RUs per second. When requests in a second need more than the budget, Cosmos DB answers **429 Too Many Requests** with a `x-ms-retry-after-ms` header. The SDKs retry 429s for you a few times; if they still fail, you need cheaper requests, better key distribution, or more throughput.

Every response reports its charge in the `x-ms-request-charge` header. In Python:

```python
items = list(container.query_items(query=q, parameters=p, partition_key="books"))
charge = container.client_connection.last_response_headers["x-ms-request-charge"]
print(f"query cost {charge} RUs")
```

Measure the requests your app runs most, before and after each change.

## Indexing policies

By default, Cosmos DB **indexes every property** of every item (the path `/*`). Reads with any filter are efficient, but every write pays to update the index for every property. If you never filter on most properties, exclude them:

```json
{
  "indexingMode": "consistent",
  "includedPaths": [ {"path": "/category/?"}, {"path": "/price/?"}, {"path": "/tenantId/?"} ],
  "excludedPaths": [ {"path": "/*"} ],
  "compositeIndexes": [
    [ {"path": "/category", "order": "ascending"}, {"path": "/price", "order": "descending"} ]
  ]
}
```

- `/?` means the scalar value at that path; `/*` means everything below it.
- **Excluding paths** cuts the RU cost of writes and the index size. A query that filters on an excluded path still works but scans more, so it costs more.
- **Composite indexes** serve `ORDER BY` on two or more properties, which needs one, and help queries that filter on one property and sort on another.
- **Range** indexes (the default) serve equality, range and `ORDER BY` on strings and numbers. **Spatial** indexes serve GeoJSON points and shapes.
- **Indexing mode**: `consistent` updates the index with each write. `none` turns indexing off, for a container used only as a key-value store with point reads.

Change a policy with the SDK (`database.replace_container(..., indexing_policy=policy)`) or `az cosmosdb sql container update --idx @policy.json`. The index is rebuilt online in the background, and queries may return incomplete results until it finishes, so check the transformation progress before relying on it.

## Shape the query

- **Filter on the partition key** so the query runs in one partition, not across all of them.
- **Project only the properties you need**: `SELECT c.id, c.name` returns less data than `SELECT *`.
- Prefer a **point read** to `SELECT * FROM c WHERE c.id = @id`.
- Turn on **query metrics** and **index metrics** while you tune (`populate_query_metrics=True`, `populate_index_metrics=True` in Python). Index metrics tell you which indexes the query used and which ones it would have liked, such as a missing composite index.

## Consistency levels

Consistency decides how fresh a read is when data is replicated. The five levels, strongest first:

| Level | A read sees | Trade-off |
|---|---|---|
| **Strong** | The latest committed write | Highest latency; reads cost about twice the RUs; not with multi-region writes |
| **Bounded staleness** | At most K versions or T seconds behind | Reads cost about twice the RUs |
| **Session** (default) | Your own writes, in order, within a session | Low latency; the usual choice |
| **Consistent prefix** | Writes in order, possibly late | Lower latency |
| **Eventual** | Any replica's value; order not guaranteed | Lowest latency and cost |

Moving from strong towards eventual lowers latency and RU cost and raises availability, but reads may be stale. The account sets the default. A client can choose a **weaker** level, never a stronger one:

```python
client = CosmosClient(url, credential=DefaultAzureCredential(), consistency_level="Eventual")
```

Some SDKs also allow a weaker level per request; check the documentation for yours.

**Session tokens** give read-your-writes. One client is a session, so it sees its own writes automatically. If a write happens in one service instance and the read in another, pass the session token from the write response (`x-ms-session-token`) to the read with the `session_token` argument.

## Try it

1. In a test container, run a point read and a query filtered by id, and print both charges.
2. Run `SELECT * FROM c ORDER BY c.category, c.price DESC` (with `enable_cross_partition_query=True`). It fails without a composite index.
3. Add the composite index from the policy above and run it again.
4. Exclude a large property you never filter on, upsert an item, and compare the write charge.
5. Clean up: delete the test container or the resource group.

## Exam tips

- A 1 KB point read is about 1 RU; the charge of any request is in `x-ms-request-charge`. Status 429 means the RU budget is exhausted.
- `ORDER BY` on several properties needs a **composite index**.
- Excluding unused paths from the index lowers **write** RUs.
- **Session** is the default consistency; strong and bounded staleness reads cost about twice as much.
- Clients can relax consistency, not strengthen it beyond the account default.

## Key terms

- **Request unit**: the normalized cost of a database operation.
- **Indexing policy**: the rules for which paths are indexed, and how.
- **Composite index**: an index over several properties, with sort orders.
- **Session token**: a value that lets a read see a session's earlier writes.
