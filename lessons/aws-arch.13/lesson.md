# Lakehouses and data sharing: Apache Iceberg, AWS Lake Formation, Redshift Spectrum and AWS Clean Rooms

A retail company keeps its sales data in Amazon S3. The finance team wants it in the warehouse, the data science team wants it in Spark, and a marketing partner wants to match it against their own customer list. The old answer was three copies, three pipelines and three versions of the truth. A lakehouse, plus the right sharing tools, lets you keep one copy and give each group the access it needs.

## Lake, warehouse and lakehouse

| | Data lake | Data warehouse | Lakehouse |
|---|---|---|---|
| Storage | Open files in Amazon S3 | Managed tables inside the warehouse | Open files in Amazon S3 |
| Table features | Few: files and folders | Transactions, updates, schema control | Transactions, updates, schema evolution, time travel |
| Engines | Many | Mostly one | Many, on the same tables |

A **lakehouse** keeps the low cost and openness of a lake and adds warehouse-style table features through an **open table format**. The most common one on AWS is **Apache Iceberg**. An Iceberg table is a set of data files (usually Parquet) plus metadata files that track snapshots. That metadata gives you:

- **ACID transactions**: inserts, updates, deletes and merges that either complete or don't.
- **Schema evolution**: add, rename or drop columns without rewriting the data.
- **Time travel**: query the table as it was at an earlier snapshot.

## Iceberg tables on Amazon S3

You have two main ways to store Iceberg tables:

- **Iceberg in a general purpose S3 bucket.** You manage the table and its maintenance, such as compacting small files and expiring old snapshots.
- **Amazon S3 Tables.** A *table bucket* stores Iceberg tables as managed resources. S3 runs maintenance for you, including **automatic compaction**, snapshot management and removal of unreferenced files.

Either way, the tables are registered in the **AWS Glue Data Catalog**, the central list of databases, tables and schemas. Because every engine reads the same catalog, you can **query in place** without copying data:

- **Amazon Athena** for serverless SQL.
- **Amazon Redshift**, using **Redshift Spectrum** or the catalog integration to query lake tables next to warehouse tables.
- **Amazon EMR** for Apache Spark and other open-source engines.
- **AWS Glue** jobs for ETL.

## Fine-grained access with AWS Lake Formation

When many engines read the same tables, access must be controlled in one place. **AWS Lake Formation** sits between the engines and the data:

- **Column-level** permissions hide columns such as an email address.
- **Row-level** and **cell-level** permissions use *data filters*, for example only rows where `country = 'IN'`.
- **LF-Tags** let you tag databases, tables and columns (for example `domain=sales`, `pii=true`) and grant on tags instead of on each table. New tables that carry the tag are covered automatically.
- **Cross-account sharing** uses **AWS Resource Access Manager (AWS RAM)** under the hood. The consumer account sees the shared table through a *resource link* and queries it with its own engines. No data is copied.

## Live sharing between warehouses

**Amazon Redshift data sharing** lets a producer warehouse share live data with consumer warehouses, in the same account or other accounts and Regions. Consumers query the producer's current data without copying or loading it, and each side pays for its own compute. The classic pattern is read-only access for consumers; check the current documentation for newer options such as writes through data sharing.

## Collaborating with another company: AWS Clean Rooms

Sharing through Lake Formation gives the other side real rows. That is fine inside your organization, but often not with another company. **AWS Clean Rooms** lets two or more parties analyse their combined data without either side seeing the other's raw rows:

- Each party keeps its data where it is and adds a *configured table* to a *collaboration*.
- **Analysis rules** decide what queries are allowed: *aggregation* (only counts and sums above a minimum group size), *list* (only the overlap, with chosen columns) or *custom* (only approved queries).
- **Differential privacy** adds carefully calibrated noise to results, so no query can reveal whether one person is in the data.

## Worked example

A bank has a central data account and three business accounts.

1. Raw files land in S3 and are written as Iceberg tables in S3 Tables, registered in the Glue Data Catalog.
2. The data team tags tables with LF-Tags `domain=cards` and `pii=true` on sensitive columns.
3. The analytics account is granted `domain=cards` with `pii=false` columns only. Lake Formation shares it through AWS RAM, and analysts query it in Athena.
4. The finance warehouse receives a Redshift datashare of the curated revenue tables.
5. A retail partner wants to measure a co-branded campaign. Both sides join a Clean Rooms collaboration with an aggregation rule, so the bank sees only counts of matched customers, never the partner's list.

## Try it

1. In the Amazon S3 console, create a bucket for the example, and set it as the Amazon Athena query result location (or use an existing workgroup setting).
2. In the Athena query editor, run `CREATE DATABASE demo_lake;`, then the statement below. Replace `amzn-s3-demo-bucket` with the name of the bucket you created in step 1.

```sql
CREATE TABLE demo_lake.orders (order_id string, amount double)
LOCATION 's3://amzn-s3-demo-bucket/orders/'
TBLPROPERTIES ('table_type' = 'ICEBERG');

INSERT INTO demo_lake.orders VALUES ('A1', 10.0), ('A2', 25.0);
UPDATE demo_lake.orders SET amount = 12.0 WHERE order_id = 'A1';
SELECT * FROM demo_lake."orders$history";
```

3. Copy the first `snapshot_id` and run `SELECT * FROM demo_lake.orders FOR VERSION AS OF <snapshot_id>;` to see the table before the update.
4. Clean up: `DROP TABLE demo_lake.orders;`, `DROP DATABASE demo_lake;`, then empty and delete the bucket.

## Exam tips

- "Fine-grained, column or row-level access across accounts without copying data" points to **AWS Lake Formation** with LF-Tags and AWS RAM sharing.
- "Analyse data with an external partner without exposing raw records" points to **AWS Clean Rooms**.
- "Live access to another team's Redshift data without ETL" points to **Redshift data sharing**.
- Updates, deletes and time travel on data in S3 point to **Apache Iceberg**; managed maintenance points to **Amazon S3 Tables**.

## Key terms

- **Lakehouse:** open files in S3 with table features from an open table format.
- **Apache Iceberg:** an open table format with transactions, schema evolution and time travel.
- **Amazon S3 Tables:** table buckets that store managed Iceberg tables with automatic maintenance.
- **LF-Tag:** a Lake Formation tag used to grant access to every resource that carries it.
- **Analysis rule:** a Clean Rooms setting that limits which queries can run on a configured table.
