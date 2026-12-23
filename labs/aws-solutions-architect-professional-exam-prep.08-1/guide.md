# Lab: An Apache Iceberg table with Amazon Athena

## Goal

Create an Apache Iceberg table with Athena, change rows with UPDATE and DELETE, and query an earlier version with time travel.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 30 minutes.
- Cost: Athena charges per data scanned (10 MB minimum per query); this lab scans kilobytes, well under a cent.

## Before you start

Sign in as your admin identity in **us-east-1**.

## Step 1: Buckets and the results location

In CloudShell:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3api create-bucket --bucket sap-lake-$ACCOUNT
aws s3api create-bucket --bucket sap-athena-results-$ACCOUNT
echo "s3://sap-lake-$ACCOUNT/orders/"
echo "s3://sap-athena-results-$ACCOUNT/"
```

Then open **Amazon Athena > Query editor**. If asked, choose **Edit settings** (or **Workgroups > primary > Edit**) and set the query result location to `s3://sap-athena-results-<your account ID>/`. Save.

## Step 2: Create the database and the Iceberg table

Run each statement in the query editor, replacing the account ID:

```sql
CREATE DATABASE sap_lake;
```

```sql
CREATE TABLE sap_lake.orders (
  order_id string, customer string, amount double, ts timestamp)
LOCATION 's3://sap-lake-<your account ID>/orders/'
TBLPROPERTIES ('table_type'='ICEBERG');
```

Each shows **Completed**. The table appears under **sap_lake** in the left panel.

## Step 3: Insert, update and delete

```sql
INSERT INTO sap_lake.orders VALUES
 ('o1','alice',20.0,TIMESTAMP '2026-12-01 10:00:00'),
 ('o2','bob',35.5,TIMESTAMP '2026-12-01 10:05:00'),
 ('o3','carol',12.0,TIMESTAMP '2026-12-01 10:10:00');
```

```sql
UPDATE sap_lake.orders SET amount = 99.0 WHERE order_id = 'o1';
```

```sql
DELETE FROM sap_lake.orders WHERE order_id = 'o3';
```

```sql
SELECT * FROM sap_lake.orders ORDER BY order_id;
```

The last query returns two rows: `o1` with amount 99.0, and `o2`. These are ACID changes on files in S3, something plain Parquet tables can't do.

## Step 4: History and time travel

```sql
SELECT * FROM "sap_lake"."orders$history" ORDER BY made_current_at;
```

You see one row per snapshot: the insert, the update and the delete. Copy the `snapshot_id` of the **first** row, then:

```sql
SELECT * FROM sap_lake.orders FOR VERSION AS OF <first snapshot_id> ORDER BY order_id;
```

Three rows return, with `o1` at its original 20.0. You can also use `FOR TIMESTAMP AS OF TIMESTAMP '...'` with a time between the insert and the update.

## Step 5: Look at the files

Open **S3 > sap-lake-... > orders/**. The `data/` prefix holds Parquet data files (and delete files from the update and delete), and `metadata/` holds JSON metadata, manifest lists and manifests. Iceberg tracks each snapshot in that metadata, which is how time travel works.

## Check your work

- The current query shows the updated rows.
- The time-travel query shows the original values.
- The history lists several snapshots.

## Clean up

In Athena:

```sql
DROP TABLE sap_lake.orders;
```

```sql
DROP DATABASE sap_lake;
```

In CloudShell:

```bash
aws s3 rb s3://sap-lake-$ACCOUNT --force
aws s3 rb s3://sap-athena-results-$ACCOUNT --force
```

If you changed the primary workgroup's result location, you can leave it; it costs nothing.
