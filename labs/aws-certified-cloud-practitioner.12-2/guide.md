# Lab: Query a tiny data lake in Amazon S3 with Amazon Athena

**Goal:** put sales data as a CSV file in Amazon S3, describe it as a table in the AWS Glue Data Catalog, query it with SQL in Amazon Athena without loading it into a database, and see how a columnar format (Parquet) cuts the data each query scans, which is what you pay for.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Athena charges US$5 per TB scanned, with a minimum of 10 MB per query, so each query here costs about US$0.00005; a few queries together cost well under one cent. The Glue Data Catalog stores the first million objects free, and the S3 files are tiny. Delete the bucket and the tables at the end.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**.

## 1. Put the data in S3

Generate 500 rows of practice sales data and upload them:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=clf-lab-lake-$ACCOUNT
aws s3 mb s3://$BUCKET --region us-east-1
python3 - <<'PY'
import csv, random, datetime
random.seed(7)
regions = ["north", "south", "east", "west"]
products = ["laptop", "phone", "monitor", "headset"]
with open("sales.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "region", "product", "amount", "order_date"])
    for i in range(1, 501):
        d = datetime.date(2026, 1, 1) + datetime.timedelta(days=random.randint(0, 89))
        w.writerow([i, random.choice(regions), random.choice(products), round(random.uniform(20, 900), 2), d.isoformat()])
PY
head -3 sales.csv
aws s3 cp sales.csv s3://$BUCKET/sales/sales.csv
echo $BUCKET
```

You see the header and two rows, then the upload. The folder `sales/` is your first dataset in the data lake: data stays in S3, in an open format, and any number of tools can read it.

## 2. Set up Athena

1. Open **Amazon Athena** in the console and choose **Launch query editor** (or **Query editor** in the left menu).
2. If the editor shows a message that you need a query result location, choose **Edit settings**, set **Location of query result** to `s3://clf-lab-lake-<your account ID>/athena-results/` (the bucket name CloudShell printed, plus `/athena-results/`), and choose **Save**. If your workgroup already manages query results for you, there is no message and you can skip this.
3. Make sure **Data source** is **AwsDataCatalog**.

## 3. Create a database and a table

In the query editor, run each statement on its own (paste it, choose **Run**, then clear the editor):

```sql
CREATE DATABASE clf_lake;
```

Replace `BUCKET` with your bucket name, then run:

```sql
CREATE EXTERNAL TABLE clf_lake.sales (
  order_id   int,
  region     string,
  product    string,
  amount     double,
  order_date date
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
LOCATION 's3://BUCKET/sales/'
TBLPROPERTIES ('skip.header.line.count'='1');
```

The table is only a description (a schema) of the files in `sales/`. No data was copied. `EXTERNAL` means dropping the table later leaves the files in S3.

## 4. Query it

Choose `clf_lake` in the **Database** list, then run:

```sql
SELECT region, count(*) AS orders, round(sum(amount), 2) AS revenue
FROM sales
GROUP BY region
ORDER BY revenue DESC;
```

You see four rows, one per region. Under the results, read **Run time** and **Data scanned** (about 20 KB, billed as the 10 MB minimum).

Try one more:

```sql
SELECT product, month(order_date) AS month, round(sum(amount), 2) AS revenue
FROM sales
GROUP BY product, month(order_date)
ORDER BY product, month;
```

This is **serverless analytics**: no servers or clusters to start, and you pay only for the data each query reads.

## 5. See the table in the Glue Data Catalog

1. Open **AWS Glue**, then **Data Catalog**, **Databases**, and choose `clf_lake`.
2. Open the table `sales`: you see the columns, the S3 location and the format. Athena, Amazon EMR, Amazon Redshift Spectrum and AWS Glue jobs all read table definitions from this same catalog.

In a real data lake, an **AWS Glue crawler** can find the schema for you, and **AWS Lake Formation** controls who may see which tables, columns and rows.

## 6. Convert to Parquet and compare the data scanned

Parquet stores data by column and compresses it, so a query that needs one column reads only that column. Replace `BUCKET` and run:

```sql
CREATE TABLE clf_lake.sales_parquet
WITH (format = 'PARQUET', external_location = 's3://BUCKET/sales-parquet/')
AS SELECT * FROM clf_lake.sales;
```

Now run the same one-column query on both tables and compare **Data scanned**:

```sql
SELECT sum(amount) FROM clf_lake.sales;
```

```sql
SELECT sum(amount) FROM clf_lake.sales_parquet;
```

Both return the same total, but the Parquet query scans a fraction of the CSV one. On terabytes of data, that difference is most of your Athena bill.

## Check your work

- The region query returns four rows that add up to 500 orders.
- `clf_lake.sales` appears in the Glue Data Catalog with five columns and an S3 location.
- The Parquet query scans much less data than the CSV query for the same answer.

## Clean up

In the Athena query editor, run each statement on its own:

```sql
DROP TABLE clf_lake.sales_parquet;
```

```sql
DROP TABLE clf_lake.sales;
```

```sql
DROP DATABASE clf_lake;
```

If you set a query result location in step 2, it points at the bucket you are about to delete: in Athena, open **Workgroups**, choose `primary`, **Edit**, and clear or change **Location of query result** (later labs can set their own).

Then in CloudShell (dropping an external table leaves its files in S3):

```bash
aws s3 rb s3://$BUCKET --force
rm -f sales.csv
```

## Troubleshooting

- **`No output location provided`**: set the query result location as in step 2.
- **`HIVE_BAD_DATA` on `order_date`**: the CSV dates must be `YYYY-MM-DD`; generate the file again with the script in step 1.
- **The query returns 0 rows**: check that `LOCATION` points at the `sales/` folder (with the slash at the end), not at the file.
- **`Table already exists` on CTAS**: the table or the `sales-parquet/` folder is left from an earlier try; drop the table and delete the folder with `aws s3 rm s3://$BUCKET/sales-parquet/ --recursive`.
