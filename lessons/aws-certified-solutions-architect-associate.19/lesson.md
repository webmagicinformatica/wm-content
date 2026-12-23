# Building a data lake: Amazon S3, AWS Glue, AWS Lake Formation and Amazon Athena

A **data lake** stores data of any shape (CSV exports, JSON logs, database extracts, images) in its original form in one central place, so it can be cataloged, transformed and queried by many tools. On AWS, the storage is Amazon S3, the catalog and transformation come from AWS Glue, queries from Amazon Athena (and other engines), and fine-grained permissions from AWS Lake Formation.

## S3 as the data lake

S3 is durable, low cost and scales without capacity planning. Organize it in **zones** (separate buckets or prefixes):

| Zone | Contents |
|---|---|
| Raw (landing) | Data exactly as it arrived; never edited, so you can always reprocess |
| Cleaned | Types fixed, duplicates and bad records removed |
| Curated | Tables shaped for analysts and reports, usually Parquet |

**Partition** data by a column you often filter on, usually date: `s3://example-lake/curated/orders/dt=2026-12-01/`. A query that filters on `dt` reads only the matching prefixes (**partition pruning**). Lifecycle rules can move old raw data to cheaper storage classes.

## AWS Glue

- **Glue Data Catalog**: a central metadata store of databases and tables (columns, types, location, partitions). Athena, Amazon Redshift Spectrum, Amazon EMR and Glue jobs all use it.
- **Crawlers**: scan data in S3 (and other stores), infer schemas, detect partitions, and create or update catalog tables. Run them on a schedule or after new data arrives.
- **Glue ETL jobs**: serverless Apache Spark (or Python) jobs to extract, transform and load data, for example CSV in the raw zone to Parquet in the curated zone. **Glue Studio** offers a visual editor.

## CSV vs Parquet

| | CSV | Apache Parquet |
|---|---|---|
| Layout | Row by row, text | Columnar, binary |
| Reading 3 of 50 columns | Reads every column | Reads only those 3 |
| Compression | Poor | Good (for example Snappy) |
| Query cost and speed | More data scanned, slower | Less data scanned, faster |

Converting to compressed, partitioned Parquet (or ORC) is the single biggest improvement for query performance and cost on a data lake.

## Amazon Athena

- Serverless, interactive **SQL** on data in S3, using the Glue Data Catalog. No clusters to manage.
- You pay for the amount of data each query scans; check the current pricing page. Partitioning, compression and columnar formats all reduce it.
- **CTAS** (`CREATE TABLE AS SELECT`) writes query results as a new table, for example converting CSV to Parquet:

```sql
CREATE TABLE curated.orders_parquet
WITH (format = 'PARQUET', partitioned_by = ARRAY['dt'])
AS SELECT order_id, region, amount, dt
FROM raw.orders_csv;
```

(Partition columns must come last in the `SELECT` list.)

- **Federated queries** can reach other sources, such as relational databases, through connectors.

## AWS Lake Formation

- Adds database-style permissions on top of the Glue Data Catalog: **grant** and **revoke** on databases and tables, with **column-level**, **row-level** and **cell-level** filters (data filters).
- **LF-Tags** grant access by tag, which scales better than per-table grants.
- **Cross-account sharing** of tables without copying data.
- Services that integrate with Lake Formation (Athena, Redshift Spectrum, EMR, Glue) enforce these permissions.

## Secure ingestion into the landing zone

- **S3 gateway endpoint** so uploads from a VPC don't use the internet.
- **Encryption**: SSE-S3 or SSE-KMS by default on every bucket.
- **Bucket policies**: deny requests without TLS (`aws:SecureTransport`), allow writes only from expected roles or the VPC endpoint (`aws:SourceVpce`).
- **S3 Block Public Access** on all lake buckets.

## Worked example

1. Daily CSV exports land in `raw/sales/`; Firehose writes JSON logs to `raw/weblogs/`.
2. A Glue crawler catalogs both every morning.
3. A Glue ETL job writes Parquet, partitioned by `dt`, to `curated/`.
4. Analysts query with Athena. Lake Formation lets the marketing role see every column except `customer_email`, and limits the India team to rows where `country = 'IN'`.

## Try it

1. In **Amazon Athena**, open the query editor and choose a database (the `default` database exists in the Glue Data Catalog).
2. Open **AWS Glue > Data Catalog > Tables** and **Crawlers** to see where table definitions live.
3. Open **AWS Lake Formation > Data permissions** to see how grants are listed.
4. Nothing is created, so there is nothing to clean up. (Athena needs a query result location in S3 before it runs queries.)

## Exam tips

- Scenario questions about "run SQL on data in S3 without managing servers" point to Athena.
- "Discover schemas and build a catalog" points to Glue crawlers and the Glue Data Catalog.
- "Reduce Athena cost or improve performance" points to Parquet or ORC, compression and partitioning.
- "Column-level or row-level access to data lake tables" or "share tables across accounts" points to Lake Formation, not S3 bucket policies.
- "Serverless ETL" points to AWS Glue.

## Key terms

- **Data lake**: central storage for data of any shape in its original form.
- **Data Catalog**: metadata describing tables, columns and locations.
- **Crawler**: a Glue process that infers schemas and updates the catalog.
- **Partition pruning**: skipping data that a filter excludes.
- **CTAS**: CREATE TABLE AS SELECT, writing query results as a table.
