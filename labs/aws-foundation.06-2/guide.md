# Lab: Create a DynamoDB table and query it from AWS CloudShell

**Goal**: create an `Orders` table with a partition key and a sort key, add items from CloudShell, compare a Query with a Scan, query a global secondary index, and turn on point-in-time recovery.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 25 minutes. An on-demand table with a few items costs almost nothing: you pay per request and per GB stored, and point-in-time recovery is charged by table size. Nothing here is charged by the hour.

**Before you start**

- Use the same Region as the previous lab (its database is already deleted). Open CloudShell from the icon in the console's top bar; it uses the Region shown in the console.

## Create the table

1. Open the **DynamoDB** console and choose **Tables > Create table**.
2. Set:
   - Table name: `Orders`
   - Partition key: `customerId`, type **String**
   - Sort key: `orderDate`, type **String**
   - Table settings: **Customize settings**
   - Read/write capacity settings: Capacity mode **On-demand**
3. Leave the other settings and choose **Create table**. Wait until the status is **Active** (under a minute).

## Add five items from CloudShell

4. In CloudShell, paste these commands. Each one prints nothing when it works.

```bash
aws dynamodb put-item --table-name Orders --item '{"customerId":{"S":"cust-1"},"orderDate":{"S":"2026-11-03"},"orderId":{"S":"o-1001"},"status":{"S":"SHIPPED"},"total":{"N":"25.50"}}'
aws dynamodb put-item --table-name Orders --item '{"customerId":{"S":"cust-1"},"orderDate":{"S":"2026-11-18"},"orderId":{"S":"o-1002"},"status":{"S":"PENDING"},"total":{"N":"12.00"}}'
aws dynamodb put-item --table-name Orders --item '{"customerId":{"S":"cust-1"},"orderDate":{"S":"2026-12-05"},"orderId":{"S":"o-1003"},"status":{"S":"PENDING"},"total":{"N":"40.00"}}'
aws dynamodb put-item --table-name Orders --item '{"customerId":{"S":"cust-2"},"orderDate":{"S":"2026-11-10"},"orderId":{"S":"o-2001"},"status":{"S":"SHIPPED"},"total":{"N":"8.75"}}'
aws dynamodb put-item --table-name Orders --item '{"customerId":{"S":"cust-2"},"orderDate":{"S":"2026-12-01"},"orderId":{"S":"o-2002"},"status":{"S":"CANCELLED"},"total":{"N":"19.99"}}'
```

Each item is written as attribute name, then type (`S` for string, `N` for number), then value. Only the two key attributes are fixed by the table; `orderId`, `status` and `total` are free-form.

5. In the console, open the table and choose **Explore table items**. You see five items.

## Compare a Query with a Scan

6. Query cust-1's orders in November. Dates written as `YYYY-MM-DD` sort correctly as strings, so `BETWEEN` works on the sort key:

```bash
aws dynamodb query --table-name Orders \
  --key-condition-expression "customerId = :c AND orderDate BETWEEN :from AND :to" \
  --expression-attribute-values '{":c":{"S":"cust-1"},":from":{"S":"2026-11-01"},":to":{"S":"2026-11-30"}}' \
  --return-consumed-capacity TOTAL
```

The output lists two items (`o-1001` and `o-1002`), `"Count": 2`, `"ScannedCount": 2` and a `ConsumedCapacity` block with `CapacityUnits`. A Query goes straight to one partition key and reads only the matching sort key range.

7. Now Scan the whole table for pending orders. `status` is a DynamoDB reserved word, so it is written as `#s`:

```bash
aws dynamodb scan --table-name Orders \
  --filter-expression "#s = :st" \
  --expression-attribute-names '{"#s":"status"}' \
  --expression-attribute-values '{":st":{"S":"PENDING"}}' \
  --return-consumed-capacity TOTAL
```

You get two items, but `"ScannedCount": 5`: the Scan read every item and the filter dropped three after reading them. You pay for what is read, not what is returned. With five tiny items both calls round up to the same small capacity figure (reads are counted in 4 KB steps); on a table with millions of items the Scan would read all of them while the Query still reads only one customer's orders.

## Add a global secondary index on status

8. In the console, open the `Orders` table, then the **Indexes** tab, and choose **Create index**. Set:
   - Partition key: `status`, type **String**
   - Sort key: leave empty
   - Index name: `status-index`
   - Attribute projections: **All**
9. Choose **Create index** and wait until its status is **Active** (a few minutes).

CLI fallback for this step:

```bash
aws dynamodb update-table --table-name Orders \
  --attribute-definitions AttributeName=status,AttributeType=S \
  --global-secondary-index-updates '[{"Create":{"IndexName":"status-index","KeySchema":[{"AttributeName":"status","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}}}]'
```

10. Query the index for every pending order, across both customers:

```bash
aws dynamodb query --table-name Orders --index-name status-index \
  --key-condition-expression "#s = :st" \
  --expression-attribute-names '{"#s":"status"}' \
  --expression-attribute-values '{":st":{"S":"PENDING"}}' \
  --return-consumed-capacity TOTAL
```

You get the same two orders as the Scan, but `ScannedCount` is 2: the index is a second copy of the data keyed by `status`, so DynamoDB reads only the matching items.

## Turn on point-in-time recovery

11. Open the table's **Backups** tab. Under **Point-in-time recovery (PITR)** choose **Edit**, tick **Turn on point-in-time recovery**, leave the recovery period at its default and choose **Save changes**.
12. Read what it protects against: accidental writes or deletes, such as a bad script that overwrites items. You can restore the table to any second inside the recovery period. A restore always creates a new table; it does not roll back the existing one.

## Check your work

- The Query returned only cust-1's November orders, with a `ScannedCount` equal to its `Count`.
- The Scan showed `ScannedCount` 5 but returned 2 items.
- The query on `status-index` returned the pending orders of both customers.
- **Backups** shows point-in-time recovery as on.

## Clean up

Nothing from this lab is needed later.

1. On the **Backups** tab, edit point-in-time recovery and turn it off.
2. Select the `Orders` table and choose **Actions > Delete table**. Clear **Create an on-demand backup** if it is ticked, type `confirm` and choose **Delete table**. The index is deleted with the table.

Or from CloudShell:

```bash
aws dynamodb delete-table --table-name Orders
```
