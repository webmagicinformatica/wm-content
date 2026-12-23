# Lab: Store and query items in an Amazon DynamoDB table

**Goal:** create a DynamoDB table with a partition key and a sort key, add items, see the difference between a query and a scan, and compare the setup with a relational database.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 15 minutes. A small on-demand table with a few reads and writes is well inside DynamoDB's free allowance.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`.

## 1. Create the table

1. Open **Amazon DynamoDB** and choose **Create table**.
2. **Table name**: `clf-lab-orders`.
3. **Partition key**: `customerId`, type **String**.
4. **Sort key**: `orderDate`, type **String**.
5. **Table settings**: keep **Default settings**. That uses the **On-demand** capacity mode, where you pay per request and don't plan capacity.
6. Choose **Create table** and wait until **Status** is **Active** (a few seconds).

You chose keys, not servers, an engine version or a disk size.

## 2. Add three items

1. Select `clf-lab-orders` and choose **Explore table items**.
2. Choose **Create item**. Fill in `customerId` = `C001` and `orderDate` = `2026-11-02`.
3. Choose **Add new attribute**, then **Number**: name `total`, value `450`.
4. Choose **Add new attribute**, then **String**: name `status`, value `delivered`. Choose **Create item**.
5. Repeat for two more items:

| customerId | orderDate | total | status |
|---|---|---|---|
| C001 | 2026-12-15 | 1200 | shipped |
| C002 | 2026-12-01 | 300 | delivered |

You can also use the **JSON view** in the **Create item** page; for example, the second item is:

```json
{
  "customerId": {"S": "C001"},
  "orderDate": {"S": "2026-12-15"},
  "total": {"N": "1200"},
  "status": {"S": "shipped"}
}
```

Items don't need the same attributes. You could add a `coupon` attribute to one item only.

## 3. Run a query

1. In **Explore table items**, expand **Scan or query items** and choose **Query**.
2. **customerId (Partition key)**: `C001`.
3. Choose **Run**.

Two items come back, both for `C001`, in `orderDate` order. A query goes straight to one partition key, so it stays fast however big the table grows.

## 4. Run a scan

1. Choose **Scan**, clear any filters, and choose **Run**.
2. All three items come back.

A scan reads every item in the table. On a table with millions of items, that's slow and uses a lot of read capacity, so design keys that let you query instead.

## 5. Look at backups and metrics

1. Open the table and the **Backups** tab.
2. Read **Point-in-time recovery (PITR)**: when turned on, it lets you restore the table to any second in a recent window. Don't turn it on for this lab.
3. Open the **Monitor** tab and find the **read** and **write** usage graphs. They show your few test requests.

## 6. Compare with Amazon RDS

Write down what you didn't have to set up for DynamoDB that you would choose for an Amazon RDS database: an instance class (server size), a database engine and version, storage size, a username and password, and network placement. DynamoDB is **serverless**: AWS runs and scales it. The trade-off is that you design around keys instead of writing any SQL query you like with joins.

## Check your work

- The query for `C001` returns only that customer's two orders, sorted by `orderDate`.
- The scan returns all three items.

## Clean up

1. Choose **Tables**, select `clf-lab-orders`, and choose **Delete**.
2. Clear **Create an on-demand backup of this table before deleting it** if it's ticked, type `confirm`, and choose **Delete table**.
