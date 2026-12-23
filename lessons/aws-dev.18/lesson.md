# Amazon DynamoDB for developers: tables, keys, items and capacity

A team moves its orders to Amazon DynamoDB, uses `status` as the partition key, and on sale day writes start failing with throttling errors while the table's overall capacity looks fine. The problem isn't the size of the table. It's the key. In DynamoDB, the primary key decides where data lives and how fast you can reach it.

## Tables, items and attributes

A **table** holds **items** (rows), and each item holds **attributes** (name and value). Apart from the key attributes, items in the same table can have different attributes: there is no fixed schema. An item can be up to **400 KB**, including attribute names.

Attribute types include string, number, binary, boolean, null, lists, maps and sets.

## Primary keys

Every table has a primary key, chosen when you create it:

- **Partition key only** (simple key): each item has a unique value, such as `orderId`.
- **Partition key and sort key** (composite key): items share a partition key and are unique by the sort key, such as `customerId` + `orderDate`. Items with the same partition key are stored together, sorted by the sort key, so you can read "all orders for this customer since 1 December" in one request.

DynamoDB hashes the **partition key** to decide which physical **partition** stores the item. Each partition has its own throughput limits.

## Choosing a good partition key

A good partition key has **high cardinality** (many distinct values) and spreads requests **evenly**:

| Good | Poor |
|---|---|
| `customerId`, `deviceId`, `orderId` | `status`, `country`, `date`, a boolean |

With a low-cardinality key, a few values receive most of the traffic: a **hot partition**. Those requests are throttled (`ProvisionedThroughputExceededException` or `ThrottlingException`) even though the table as a whole has spare capacity. Adaptive capacity helps uneven workloads, but it can't fix a key with only three values.

## Capacity modes

- **On-demand**: pay per request; DynamoDB scales automatically. Good for new, spiky or unpredictable traffic. Usually the default choice today.
- **Provisioned**: you set **read capacity units (RCUs)** and **write capacity units (WCUs)**, usually with **auto scaling**. Cheaper for steady, predictable traffic.

You can switch between modes; check the current documentation for how often.

## Capacity maths

- **1 RCU** = one **strongly consistent** read per second of an item up to **4 KB**, or **two eventually consistent** reads per second.
- **1 WCU** = one write per second of an item up to **1 KB**.
- Sizes round **up**: a 6 KB item costs 2 RCUs per strongly consistent read; a 1.5 KB item costs 2 WCUs per write.
- Transactional reads and writes cost **double**.

Example: 100 strongly consistent reads per second of 6 KB items = 100 × 2 = **200 RCUs**. Eventually consistent: **100 RCUs**.

## Reading and writing items from code

```python
import boto3
table = boto3.resource("dynamodb").Table("orders")

table.put_item(Item={"customerId": "c-42", "orderId": "o-1001", "total": 150, "status": "NEW"})

item = table.get_item(Key={"customerId": "c-42", "orderId": "o-1001"},
                      ProjectionExpression="orderId, #s",
                      ExpressionAttributeNames={"#s": "status"})["Item"]

table.update_item(Key={"customerId": "c-42", "orderId": "o-1001"},
                  UpdateExpression="SET #s = :s",
                  ExpressionAttributeNames={"#s": "status"},
                  ExpressionAttributeValues={":s": "SHIPPED"})
```

- `PutItem` creates or **replaces** a whole item; `UpdateItem` changes only the named attributes (and creates the item if it doesn't exist).
- `GetItem` needs the **full primary key**.
- A **projection expression** returns only the attributes you ask for (it reduces data transferred, not read capacity).
- `status` is a **reserved word**, so it goes through `ExpressionAttributeNames`.
- The `Table` resource converts Python values for you; the low-level client needs typed values such as `{"S": "c-42"}`.

## Worked example

An orders table needs "get one order" and "list a customer's recent orders". Partition key `customerId`, sort key `orderId` (or an `orderDate#orderId` string) serves both: `GetItem` with both keys, or `Query` on `customerId` with a sort key condition. No partition is hot, because customers are many and evenly active.

## Try it

1. Create an on-demand table `try-orders` with partition key `customerId` and sort key `orderId`.
2. Put two items for the same customer with `aws dynamodb put-item`, then read one with `get-item`.
3. Clean up: delete the table.

## Exam tips

- Throttling on one key while the table has spare capacity: **hot partition**; choose a higher-cardinality partition key.
- RCU maths: divide item size by **4 KB** (round up); halve for eventually consistent. WCU: divide by **1 KB** (round up).
- Spiky or unknown traffic: **on-demand**; steady and predictable: **provisioned with auto scaling**.
- `GetItem` needs the full key; use `Query` to read many items sharing a partition key.

## Key terms

- **Partition key**: the attribute hashed to place an item.
- **Sort key**: orders items that share a partition key.
- **RCU / WCU**: units of read and write throughput in provisioned mode.
- **Hot partition**: one partition receiving a disproportionate share of traffic.
