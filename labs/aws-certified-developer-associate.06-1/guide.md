# Lab: Model a DynamoDB table with a GSI, conditional writes, a transaction and TTL

**Goal:** design an orders table for two access patterns (orders by customer, orders by status), then use a conditional write, a transaction and Time to Live from Python.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 25 minutes. An on-demand table with a handful of tiny items costs a few cents at most, and often nothing within the DynamoDB free tier.

**Before you start:** sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Make a working folder:

```bash
mkdir -p ~/dva-ddb && cd ~/dva-ddb
```

## 1. Create the table and the GSI

1. Open **DynamoDB > Tables > Create table**.
2. Table name: `dva-orders`. Partition key: `customerId`, type **String**. Sort key: `orderId`, type **String**.
3. Table settings: **Customize settings**. Read/write capacity settings: **On-demand**.
4. Under **Secondary indexes**, choose **Create global index**. Partition key: `status`, type **String**. No sort key. Index name: `status-index`. Attribute projections: **All**. Choose **Create index**.
5. Leave the other settings and choose **Create table**. Wait until the status is **Active**.

CLI fallback:

```bash
aws dynamodb create-table --table-name dva-orders \
  --attribute-definitions AttributeName=customerId,AttributeType=S AttributeName=orderId,AttributeType=S AttributeName=status,AttributeType=S \
  --key-schema AttributeName=customerId,KeyType=HASH AttributeName=orderId,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes 'IndexName=status-index,KeySchema=[{AttributeName=status,KeyType=HASH}],Projection={ProjectionType=ALL}'
aws dynamodb wait table-exists --table-name dva-orders
```

The base table answers "orders for one customer", the index answers "orders in one status". You only define attributes that are keys; every other attribute is free-form.

## 2. Put six orders

```bash
cat > put_orders.py <<'EOF'
import time
from decimal import Decimal

import boto3

table = boto3.resource("dynamodb", region_name="us-east-1").Table("dva-orders")
soon = int(time.time()) + 600  # epoch seconds, 10 minutes from now

orders = [
    ("c-1", "2026-11-005", "SHIPPED", "19.99", None),
    ("c-1", "2026-12-001", "PENDING", "45.00", soon),
    ("c-1", "2026-12-002", "SHIPPED", "12.50", None),
    ("c-2", "2026-12-003", "PENDING", "99.00", soon),
    ("c-2", "2026-12-004", "CANCELLED", "5.00", None),
    ("c-3", "2026-12-005", "SHIPPED", "250.00", None),
]
with table.batch_writer() as batch:
    for customer, order, status, total, expires in orders:
        item = {"customerId": customer, "orderId": order, "status": status, "total": Decimal(total)}
        if expires:
            item["expiresAt"] = expires
        batch.put_item(Item=item)
print("Wrote", len(orders), "orders")
EOF
python3 put_orders.py
```

Expected: `Wrote 6 orders`. Boto3's resource layer needs `Decimal`, not `float`, for numbers. `expiresAt` is a Number holding epoch seconds, which is the format TTL needs.

## 3. Query the table, query the index, compare with a Scan

```bash
cat > read_orders.py <<'EOF'
import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource("dynamodb", region_name="us-east-1").Table("dva-orders")

q = table.query(
    KeyConditionExpression=Key("customerId").eq("c-1") & Key("orderId").begins_with("2026-12"),
    ReturnConsumedCapacity="TOTAL",
)
print("c-1 December orders:", [i["orderId"] for i in q["Items"]], q["ConsumedCapacity"]["CapacityUnits"], "RCU")

g = table.query(
    IndexName="status-index",
    KeyConditionExpression=Key("status").eq("SHIPPED"),
    ReturnConsumedCapacity="TOTAL",
)
print("Shipped:", [(i["customerId"], i["orderId"]) for i in g["Items"]], g["ConsumedCapacity"]["CapacityUnits"], "RCU")

s = table.scan(ReturnConsumedCapacity="TOTAL")
print("Scan read", s["ScannedCount"], "items for", s["ConsumedCapacity"]["CapacityUnits"], "RCU")
EOF
python3 read_orders.py
```

Expected: c-1's two December orders (not `2026-11-005`), the three `SHIPPED` orders from the index, and a Scan that read every item. With six tiny items the capacity numbers are all at the minimum, because reads are rounded up to 4 KB. The difference is in `ScannedCount`: a Scan reads the whole table, so its cost grows with the table while a Query reads only one partition key. `status` is a DynamoDB reserved word; the `Key(...)` helper adds the `#name` placeholder for you.

## 4. Write only if the order does not exist

```bash
cat > conditional.py <<'EOF'
import boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb", region_name="us-east-1").Table("dva-orders")
item = {"customerId": "c-3", "orderId": "2026-12-006", "status": "PENDING"}

for attempt in (1, 2):
    try:
        table.put_item(Item=item, ConditionExpression="attribute_not_exists(orderId)")
        print(f"Attempt {attempt}: written")
    except ClientError as err:
        if err.response["Error"]["Code"] == "ConditionalCheckFailedException":
            print(f"Attempt {attempt}: ConditionalCheckFailedException, the order already exists")
        else:
            raise
EOF
python3 conditional.py
```

Expected: `Attempt 1: written`, then `Attempt 2: ConditionalCheckFailedException ...`. Without the condition, the second put would silently replace the first item.

## 5. Write an order and a counter in one transaction

```bash
cat > transaction.py <<'EOF'
import boto3

client = boto3.client("dynamodb", region_name="us-east-1")
client.transact_write_items(TransactItems=[
    {"Put": {
        "TableName": "dva-orders",
        "Item": {"customerId": {"S": "c-3"}, "orderId": {"S": "2026-12-007"},
                 "status": {"S": "PENDING"}, "total": {"N": "75"}},
        "ConditionExpression": "attribute_not_exists(orderId)",
    }},
    {"Update": {
        "TableName": "dva-orders",
        "Key": {"customerId": {"S": "COUNTER"}, "orderId": {"S": "orders"}},
        "UpdateExpression": "ADD orderCount :one",
        "ExpressionAttributeValues": {":one": {"N": "1"}},
    }},
])
counter = client.get_item(TableName="dva-orders",
                          Key={"customerId": {"S": "COUNTER"}, "orderId": {"S": "orders"}})
print("Order written; counter is now", counter["Item"]["orderCount"]["N"])
EOF
python3 transaction.py
```

Expected: `Order written; counter is now 1`. Both writes succeed or neither does. Run the script a second time: it fails with `TransactionCanceledException`, because the condition on the order fails, and the counter stays at 1.

## 6. Turn on TTL

1. Open the `dva-orders` table and the **Additional settings** tab.
2. Under **Time to Live (TTL)**, choose **Turn on**. TTL attribute name: `expiresAt`. Choose **Turn on TTL**.

CLI fallback:

```bash
aws dynamodb update-time-to-live --table-name dva-orders \
  --time-to-live-specification Enabled=true,AttributeName=expiresAt
aws dynamodb describe-time-to-live --table-name dva-orders
```

The status shows `ENABLING`, then `ENABLED`. DynamoDB deletes expired items in the background, often within a few days rather than at the exact second, so your code should still filter out items whose `expiresAt` has passed. TTL deletes use no write capacity.

## Check your work

- The Query returned only c-1's December orders, and the index query returned the three shipped orders.
- The second conditional put raised `ConditionalCheckFailedException`.
- The transaction wrote order `2026-12-007` and set the counter to 1.
- TTL is on with attribute `expiresAt`.

## Clean up

```bash
aws dynamodb delete-table --table-name dva-orders --query TableDescription.TableStatus
cd ~ && rm -rf ~/dva-ddb
```

Expected: `"DELETING"`. The index is deleted with the table. The next lab doesn't need anything from this one.
