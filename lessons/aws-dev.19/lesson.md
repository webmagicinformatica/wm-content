# DynamoDB queries: Query vs Scan, read consistency and secondary indexes

An admin page lists "all shipped orders", and it gets slower and more expensive every week. The code uses `Scan` with a filter on `status`. It works, but it reads the whole table every time. In Amazon DynamoDB, how you read matters as much as how you store, and **indexes** let one table answer several kinds of question efficiently.

## Query

`Query` reads items that share **one partition key value**, optionally narrowed by a **sort key condition**:

- `=`, `<`, `<=`, `>`, `>=`
- `BETWEEN a AND b`
- `begins_with(sk, "2026-12")`

Results come back sorted by the sort key; `ScanIndexForward=False` reverses the order (newest first), and `Limit` caps how many items are evaluated.

```python
from boto3.dynamodb.conditions import Key
resp = table.query(
    KeyConditionExpression=Key("customerId").eq("c-42") & Key("orderId").begins_with("2026-12"),
    ScanIndexForward=False,
)
```

Query reads only the matching items, so it is fast and cheap at any table size.

## Scan

`Scan` reads **every item** in the table (or index), page by page. A **filter expression** removes items from the results **after** they are read, so you still pay for reading all of them. Scans suit occasional exports and small tables, not hot paths.

To speed up a big scan, a **parallel scan** splits the table into segments (`Segment`, `TotalSegments`) that workers read at the same time. It's faster, but it uses more capacity at once.

## Pagination

Both operations return at most **1 MB** of data per call. If there is more, the response includes `LastEvaluatedKey`; pass it as `ExclusiveStartKey` in the next call, or use a paginator. A filter can return an empty page with a `LastEvaluatedKey`, so always check for it.

## Read consistency

- **Eventually consistent** (default): might not reflect a write made in the last moment; costs **half** the read capacity.
- **Strongly consistent** (`ConsistentRead=True`): reflects all successful writes before the read; full cost. Supported on the base table and local secondary indexes, **not on global secondary indexes**.

## Global secondary indexes (GSIs)

A **GSI** has its **own partition key and sort key**, different from the table's. It's like a second copy of the table, kept up to date for you, organised for another access pattern:

- add or remove it **any time**;
- it has **its own capacity** (provisioned mode) and is updated **asynchronously**, so reads are **eventually consistent** only;
- if a GSI's write capacity is too low, writes to the **base table** can be throttled.

Example: table key `customerId` + `orderId`; GSI `status-index` with partition key `status` and sort key `orderDate` answers "shipped orders, newest first" with a Query.

## Local secondary indexes (LSIs)

An **LSI** keeps the **same partition key** with a **different sort key**:

- created **only when the table is created**;
- shares the table's capacity; supports **strongly consistent** reads;
- per partition key value, the table and its LSIs together are limited to 10 GB.

Example: key `customerId` + `orderId`; LSI on `customerId` + `total` answers "this customer's biggest orders".

## Projections and sparse indexes

An index stores a **projection** of attributes: `KEYS_ONLY`, `INCLUDE` (listed attributes) or `ALL`. Smaller projections cost less storage and write capacity, but a query that needs an attribute not projected has to fetch it from the table.

A **sparse index** only contains items that have the index key attribute. Give only "open" orders an `openSince` attribute, and a GSI on it lists open orders without the closed ones.

## PartiQL

DynamoDB also supports **PartiQL**, a SQL-compatible syntax (`SELECT * FROM orders WHERE customerId = 'c-42'`). It doesn't change the rules: a statement without the partition key becomes a scan.

## Worked example

The admin page's "shipped orders" scan is replaced by a Query on a GSI keyed by `status` and `orderDate`. Read cost drops from the whole table to only the shipped orders of the requested month. Because `status` has few values, the GSI key adds the month (`SHIPPED#2026-12`) to spread writes.

## Try it

1. Create an on-demand table with keys `customerId` and `orderId`, and a GSI on `status`.
2. Put a few items, run a Query on the GSI and a Scan with a filter, both with `--return-consumed-capacity TOTAL`, and compare.
3. Clean up: delete the table.

## Exam tips

- "Slow and expensive reads with a filter" means a **Scan**: replace it with a **Query**, often on a **GSI**.
- Filter expressions don't reduce consumed read capacity.
- Need strongly consistent reads on an alternate sort key: **LSI** (decided at table creation). Need a different partition key or to add it later: **GSI**.
- GSIs are eventually consistent only, and a throttled GSI can throttle base-table writes.

## Key terms

- **Query**: reads items with one partition key value.
- **Scan**: reads every item, then filters.
- **GSI / LSI**: global (different partition key) and local (same partition key) secondary indexes.
- **Projection**: the attributes copied into an index.
