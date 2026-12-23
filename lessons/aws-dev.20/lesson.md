# DynamoDB features for applications: conditions, transactions, TTL, Streams and DAX

Two support agents open the same order at the same moment. One changes the address, the other adds a discount, and both press **Save**. With a plain `PutItem`, the second save silently overwrites the first. Amazon DynamoDB gives you the tools to stop that, to group writes safely, to expire old data for free, to react to every change and to cache hot reads.

## Condition expressions

Every write (`PutItem`, `UpdateItem`, `DeleteItem`) can carry a **condition expression**. DynamoDB checks it against the current item and only writes if it is true. If it is false, the write fails with `ConditionalCheckFailedException` and nothing changes.

- **Create only**: `attribute_not_exists(orderId)` stops a put from overwriting an existing item.
- **Guard a state change**: `#s = :pending` lets you ship only orders that are still pending.
- **Version check**: `version = :expected` is the basis of optimistic locking.

A failed condition still consumes write capacity, but that is far cheaper than a lost update.

## Optimistic locking

Give each item a `version` number. A writer reads the item, remembers the version, and writes back with a condition that the version is unchanged, while adding one to it:

```python
table.update_item(
    Key={"orderId": "o-1001"},
    UpdateExpression="SET address = :a, version = version + :one",
    ConditionExpression="version = :v",
    ExpressionAttributeValues={":a": "12 Park Street", ":v": 7, ":one": 1},
)
```

If someone else saved first, the version is now 8, the condition fails, and your code re-reads the item and tries again (or tells the user). No locks are held while people think.

## Atomic counters

`UpdateItem` with `ADD #v :one` and `ExpressionAttributeNames={"#v": "views"}` (`views` is a reserved word) increments a number on the server, so concurrent callers never lose an increment. Retries can count twice, so use counters where a small overcount is acceptable, such as page views.

## Batch operations

- `BatchGetItem` reads up to 100 items across tables in one call.
- `BatchWriteItem` puts or deletes up to **25 items** in one call (no updates, no conditions).

Batches are **not atomic**. Some requests may be returned in `UnprocessedItems` (or `UnprocessedKeys` for reads), usually because of throttling. Retry those with exponential backoff; the SDKs' batch writers do this for you.

## Transactions

`TransactWriteItems` groups up to **100 actions** (put, update, delete and `ConditionCheck`) across one or more tables in the same account and Region. Either **all succeed or none do**. `TransactGetItems` reads up to 100 items as one consistent snapshot.

- A transaction consumes **twice** the capacity of the same writes done separately (DynamoDB does a prepare and a commit).
- If any condition fails or another transaction touches the same item, you get `TransactionCanceledException` with a reason for each action.
- A `ClientRequestToken` makes a retried transaction idempotent for a short window.

Use transactions for "move money from A to B" or "create the order and decrement stock", not for bulk loading.

## Time to Live (TTL)

Turn on **TTL** for a table and name a number attribute holding a **Unix epoch time in seconds** (for example `expiresAt`). After that time, DynamoDB deletes the item in the background, **without consuming write capacity**. Deletion is not instant: expired items can still be read for a while (typically within a few days), so filter them out on reads if that matters. TTL deletes appear in DynamoDB Streams as `REMOVE` records made by the DynamoDB service, so you can archive them.

## DynamoDB Streams

A **stream** is an ordered log of item changes, kept for **24 hours**. You choose what each record holds:

| View type | Record contains |
|---|---|
| `KEYS_ONLY` | the key attributes |
| `NEW_IMAGE` | the item after the change |
| `OLD_IMAGE` | the item before the change |
| `NEW_AND_OLD_IMAGES` | both |

An AWS Lambda **event source mapping** polls the stream and invokes your function with batches of records, in order for each item. **Kinesis Data Streams for DynamoDB** is the alternative when you need longer retention or more consumers; records can arrive out of order or more than once there, so deduplicate.

## DynamoDB Accelerator (DAX)

**DAX** is an in-memory cache built for DynamoDB. It runs as a cluster in your VPC and serves reads in **microseconds**. It is **write-through**: writes go through DAX to the table. The DAX client is API-compatible with DynamoDB, so you mostly swap the client. DAX caches **eventually consistent** reads; strongly consistent reads are passed straight to DynamoDB. Choose DAX for read-heavy DynamoDB traffic with no code changes; choose **Amazon ElastiCache** when you cache computed results or data from other stores.

**Global tables** replicate a table to several Regions, with each replica accepting reads and writes; check the current documentation for the consistency modes available.

## Worked example

Agent A and agent B both read order `o-1001` at version 7. A saves first with `version = 7`: it succeeds and the version becomes 8. B saves with `version = 7`: `ConditionalCheckFailedException`. B's code re-reads, shows the new address, and B re-applies the discount at version 8. Later, the order's `expiresAt` passes, TTL removes it, and the stream delivers a `REMOVE` record that a Lambda function copies to an archive.

## Try it

In CloudShell (us-east-1):

```bash
aws dynamodb create-table --table-name dev-orders \
  --attribute-definitions AttributeName=orderId,AttributeType=S \
  --key-schema AttributeName=orderId,KeyType=HASH --billing-mode PAY_PER_REQUEST
aws dynamodb put-item --table-name dev-orders \
  --item '{"orderId":{"S":"o-1"},"version":{"N":"1"}}'
aws dynamodb update-item --table-name dev-orders --key '{"orderId":{"S":"o-1"}}' \
  --update-expression "SET version = version + :one" --condition-expression "version = :v" \
  --expression-attribute-values '{":v":{"N":"1"},":one":{"N":"1"}}'
```

1. Run the `update-item` command twice. The first succeeds; the second fails with `ConditionalCheckFailedException`.
2. Run `aws dynamodb update-time-to-live --table-name dev-orders --time-to-live-specification Enabled=true,AttributeName=expiresAt`.
3. Clean up: `aws dynamodb delete-table --table-name dev-orders`.

## Exam tips

- Lost updates between concurrent writers: **optimistic locking** with a version attribute and a condition expression.
- All-or-nothing across several items: **TransactWriteItems** (twice the capacity); `BatchWriteItem` is not atomic and returns `UnprocessedItems`.
- Free, automatic expiry: **TTL** on an epoch-seconds attribute; deletion is delayed, so filter expired items.
- React to changes: **DynamoDB Streams** with a Lambda event source mapping (24-hour retention).
- Microsecond reads for DynamoDB with minimal code change: **DAX**; other data or computed results: ElastiCache.

## Key terms

- **Condition expression**: a check that must be true for a write to happen.
- **Optimistic locking**: detecting conflicting writes with a version number instead of holding locks.
- **TTL**: an attribute that tells DynamoDB when to delete an item.
- **DynamoDB Streams**: a 24-hour, ordered log of item changes.
- **DAX**: a write-through, in-memory cache for DynamoDB.
