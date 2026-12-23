# Lab: Design a DynamoDB table with a global secondary index, TTL and point-in-time recovery

**Goal:** create an on-demand DynamoDB table keyed for "one customer's orders, newest first", add a global secondary index for "all orders with a given status", and turn on time to live (TTL) and point-in-time recovery (PITR).

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 20 minutes. Cost: effectively nothing at lab volumes; on-demand tables charge per request, and point-in-time recovery is charged per GB stored, a fraction of a cent for a few items.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, and open AWS CloudShell from the console toolbar.

## Part 1: Create the table

1. Open the **Amazon DynamoDB** console and choose **Tables > Create table**.
2. **Table name:** `saa-lab-orders`.
3. **Partition key:** `customerId`, type **String**. **Sort key:** `orderDate`, type **String**.
4. Under **Table settings**, keep **Default settings**. The summary shows **Capacity mode: On-demand**.
5. Choose **Create table**. Wait until **Status** shows **Active** (under a minute).

CLI alternative:

```bash
aws dynamodb create-table --table-name saa-lab-orders \
  --attribute-definitions AttributeName=customerId,AttributeType=S AttributeName=orderDate,AttributeType=S \
  --key-schema AttributeName=customerId,KeyType=HASH AttributeName=orderDate,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST
aws dynamodb wait table-exists --table-name saa-lab-orders
```

## Part 2: Add five orders

6. In CloudShell, put three orders for customer `c-001` and two for `c-002`. Dates are ISO strings, so they sort correctly as text. The last order gets an `expiresAt` number, an epoch time five minutes from now:

```bash
T=saa-lab-orders
aws dynamodb put-item --table-name $T --item '{"customerId":{"S":"c-001"},"orderDate":{"S":"2026-11-02"},"status":{"S":"SHIPPED"},"total":{"N":"25"}}'
aws dynamodb put-item --table-name $T --item '{"customerId":{"S":"c-001"},"orderDate":{"S":"2026-11-20"},"status":{"S":"PENDING"},"total":{"N":"40"}}'
aws dynamodb put-item --table-name $T --item '{"customerId":{"S":"c-001"},"orderDate":{"S":"2026-12-05"},"status":{"S":"SHIPPED"},"total":{"N":"18"}}'
aws dynamodb put-item --table-name $T --item '{"customerId":{"S":"c-002"},"orderDate":{"S":"2026-10-15"},"status":{"S":"SHIPPED"},"total":{"N":"60"}}'
EXP=$(( $(date +%s) + 300 ))
aws dynamodb put-item --table-name $T --item '{"customerId":{"S":"c-002"},"orderDate":{"S":"2026-12-10"},"status":{"S":"PENDING"},"total":{"N":"12"},"expiresAt":{"N":"'"$EXP"'"}}'
```

Each `put-item` prints nothing when it succeeds.

7. In the console, open the table and choose **Explore table items**. The five items are listed.

## Part 3: Query one customer's orders, newest first

8. Query by partition key, with the sort order reversed:

```bash
aws dynamodb query --table-name $T \
  --key-condition-expression "customerId = :c" \
  --expression-attribute-values '{":c":{"S":"c-001"}}' \
  --no-scan-index-forward \
  --query "Items[].[orderDate.S, status.S]" --output text
```

The output is three lines, newest first: `2026-12-05 SHIPPED`, `2026-11-20 PENDING`, `2026-11-02 SHIPPED`. The query read only customer `c-001`'s items, not the whole table.

In the console, the same query is **Explore table items > Query**, **customerId** `c-001`, with **Sort descending** ticked.

## Part 4: Add a global secondary index on status

9. Open the table's **Indexes** tab and choose **Create index**.
10. **Partition key:** `status`, type **String**. Leave **Sort key** empty. **Index name:** `status-index`. **Attribute projections:** **All**. Choose **Create index**.
11. Wait until the index status is **Active** (a minute or two).

CLI alternative:

```bash
aws dynamodb update-table --table-name $T \
  --attribute-definitions AttributeName=status,AttributeType=S \
  --global-secondary-index-updates '[{"Create":{"IndexName":"status-index","KeySchema":[{"AttributeName":"status","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}}}]'
```

12. Query the index for shipped orders. `status` is a DynamoDB reserved word, so it goes through an expression attribute name:

```bash
aws dynamodb query --table-name $T --index-name status-index \
  --key-condition-expression "#s = :s" \
  --expression-attribute-names '{"#s":"status"}' \
  --expression-attribute-values '{":s":{"S":"SHIPPED"}}' \
  --query "Items[].[customerId.S, orderDate.S, status.S]" --output text
```

The output is three lines, all `SHIPPED`, from both customers. The index is a second view of the same items, organised by status.

## Part 5: Turn on TTL and point-in-time recovery

13. Open the table's **Additional settings** tab. Under **Time to Live (TTL)**, choose **Turn on**. **TTL attribute name:** `expiresAt`. Choose **Turn on TTL**.
14. Open the **Backups** tab. Under **Point-in-time recovery (PITR)**, choose **Edit**, tick **Turn on point-in-time recovery**, keep the default recovery period and choose **Save changes**.
15. Look at the **Backups** tab: PITR shows as on, with the **Earliest restore date and time** and **Latest restore date and time**. The **Create backup** button here makes an on-demand backup; you do not need one.

CLI alternative and checks:

```bash
aws dynamodb update-time-to-live --table-name $T \
  --time-to-live-specification "Enabled=true, AttributeName=expiresAt"
aws dynamodb update-continuous-backups --table-name $T \
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true
aws dynamodb describe-time-to-live --table-name $T
aws dynamodb describe-continuous-backups --table-name $T \
  --query "ContinuousBackupsDescription.PointInTimeRecoveryDescription.PointInTimeRecoveryStatus"
```

The checks print `"TimeToLiveStatus": "ENABLED"` (it can show `ENABLING` for a short while) with `"AttributeName": "expiresAt"`, and `"ENABLED"` for PITR.

TTL deletes expired items in the background, usually within a few days rather than at the exact second, so the `c-002` order dated `2026-12-10` may still appear for a while after its `expiresAt` time.

## Check your work

- The query in step 8 returns customer `c-001`'s three orders, newest first.
- The index query in step 12 returns only `SHIPPED` orders.
- The table shows TTL on `expiresAt` and point-in-time recovery turned on.

## Clean up

No later lab uses this table.

1. In the DynamoDB console, select `saa-lab-orders` and choose **Delete**. Leave **Create an on-demand backup** unticked, type `confirm` and choose **Delete**. The index is deleted with the table.

CLI alternative:

```bash
aws dynamodb delete-table --table-name saa-lab-orders
aws dynamodb wait table-not-exists --table-name saa-lab-orders
```

`aws dynamodb list-tables` then no longer lists `saa-lab-orders`. Deleting the table also ends point-in-time recovery charges.
