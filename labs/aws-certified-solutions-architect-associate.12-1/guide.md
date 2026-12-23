# Lab: Query CSV files in S3 with Athena and convert them to Parquet

**Goal:** put a sales CSV file in a small data lake on Amazon S3, let an AWS Glue crawler catalog it, query it with Amazon Athena, then use a CREATE TABLE AS SELECT (CTAS) query to write the same data as compressed Parquet and see how much less data the same query scans.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 25 minutes. Cost: a few cents at most. Athena bills by data scanned, with a 10 MB minimum per query, and the crawler is billed for its short run time; check the current pricing pages. S3 storage for under 2 MB is negligible.

**Before you start:** sign in with your admin identity, switch the console to **US East (N. Virginia) us-east-1**, and open **AWS CloudShell** from the console toolbar.

## Part 1: Create the bucket and upload the sales data

1. In CloudShell, set a bucket name that includes your account ID (bucket names are global) and create the bucket:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=saa-lab-datalake-$ACCOUNT
echo $BUCKET
aws s3 mb s3://$BUCKET --region us-east-1
```

The last command prints `make_bucket: saa-lab-datalake-...`. Note the bucket name; you need it later.

2. Generate the sales file. The rows are fixed, so everyone gets the same totals: 20,000 orders across four regions and four products. A file this size makes the difference between CSV and Parquet easy to see.

```bash
awk 'BEGIN{
  print "order_id,order_date,region,product,amount";
  split("north south east west", R, " ");
  split("laptop phone tablet monitor", P, " ");
  for (i = 1; i <= 20000; i++)
    printf "%d,2026-11-%02d,%s,%s,%.2f\n", i, (i % 30) + 1, R[(i % 4) + 1], P[(i % 7) % 4 + 1], (i % 500) + 0.99
}' > sales.csv
head -3 sales.csv
wc -l sales.csv
```

You see the header line, two data rows such as `1,2026-11-02,south,phone,1.99`, and a count of `20001` lines.

3. Upload it under the raw zone prefix:

```bash
aws s3 cp sales.csv s3://$BUCKET/raw/sales/sales.csv
```

4. In the console, open **Amazon S3 > Buckets > saa-lab-datalake-...** and open the folders **raw/ > sales/**. The file `sales.csv` is listed, about 700 KB.

## Part 2: Catalog the data with an AWS Glue crawler

5. Open **AWS Glue** and choose **Data Catalog > Crawlers > Create crawler**.
6. **Name:** `saa-lab-sales-crawler`. Choose **Next**.
7. Under **Data sources**, choose **Add a data source**: **Data source:** S3, **Location of S3 data:** In this account, **S3 path:** `s3://saa-lab-datalake-<your account ID>/raw/sales/` (use **Browse S3** to pick it). Keep **Crawl all sub-folders**. Choose **Add an S3 data source**, then **Next**.
8. Under **IAM role**, choose **Create new IAM role** and enter the suffix `saa-lab` (the role becomes `AWSGlueServiceRole-saa-lab`), then choose **Create**. The console gives the role read access to that path. Choose **Next**.
9. Under **Target database**, choose **Add database**. In the new tab, **Name:** `saa_lab`, then **Create database**. Back in the crawler tab, refresh the list and choose `saa_lab`. Keep **Crawler schedule: On demand**. Choose **Next**, then **Create crawler**.
10. Choose **Run crawler**. After a minute or two, **Last run status** shows **Succeeded** and **Table changes** shows 1 created.
11. Open **Data Catalog > Databases > saa_lab > Tables > sales**. The schema shows five columns: `order_id` (bigint), `order_date` (string), `region` (string), `product` (string) and `amount` (double). The crawler named the table after the folder and detected the header row.

## Part 3: Query the CSV table with Athena

12. Open **Amazon Athena** and choose **Launch query editor**. If a banner asks for a query result location, choose **Edit settings** (or **Settings > Manage**), set **Location of query result** to `s3://saa-lab-datalake-<your account ID>/athena-results/`, and **Save**.
13. In the **Editor** tab, choose **Data source: AwsDataCatalog** and **Database: saa_lab**. Run:

```sql
SELECT region, COUNT(*) AS orders, SUM(amount) AS total_sales
FROM saa_lab.sales
GROUP BY region
ORDER BY region;
```

14. The result has four rows, one per region, each with 5,000 orders. Under **Query results**, note **Data scanned**: roughly the size of the whole file, about 700 KB, because a CSV query reads every column of every row.

## Part 4: Write the data as Parquet with CTAS

15. Run this CTAS query, replacing the account ID in the location. The location must be an empty prefix:

```sql
CREATE TABLE saa_lab.sales_parquet
WITH (
  format = 'PARQUET',
  write_compression = 'SNAPPY',
  external_location = 's3://saa-lab-datalake-<your account ID>/curated/sales/'
)
AS SELECT * FROM saa_lab.sales;
```

The query completes in a few seconds. A new table `sales_parquet` appears under **Tables** in the left panel, and Parquet files appear under `curated/sales/` in the bucket.

## Part 5: Compare the data scanned

16. Run the same aggregation on the Parquet table:

```sql
SELECT region, COUNT(*) AS orders, SUM(amount) AS total_sales
FROM saa_lab.sales_parquet
GROUP BY region
ORDER BY region;
```

17. Compare the results with step 14: the same four regions, the same order counts and the same totals. Compare **Data scanned**: it is far smaller, because Athena read only the compressed `region` and `amount` columns instead of the whole file. On real data lakes this is where most of the cost and speed gain comes from.

## Check your work

- Both queries return the same totals for the four regions.
- The query on `sales_parquet` scanned less data than the query on `sales`.
- In S3, `raw/sales/` holds the CSV file and `curated/sales/` holds Parquet files.

## Clean up

Nothing from this lab is needed later in the section, so remove it all.

1. In Athena, run each statement in turn:

```sql
DROP TABLE saa_lab.sales_parquet;
DROP TABLE saa_lab.sales;
DROP DATABASE saa_lab;
```

Dropping a table removes only its catalog entry, not the files in S3.

2. In **AWS Glue > Crawlers**, select `saa-lab-sales-crawler` and choose **Action > Delete crawler**.
3. In **IAM > Roles**, delete `AWSGlueServiceRole-saa-lab` (and its policy under **Policies**, if one was created with a matching name).
4. Empty and delete the bucket in CloudShell (this deletes the CSV, the Parquet files and the Athena results):

```bash
aws s3 rb s3://$BUCKET --force
```

If CloudShell was restarted, set `BUCKET` again with the two lines from step 1 first. The command prints `remove_bucket: saa-lab-datalake-...`.
