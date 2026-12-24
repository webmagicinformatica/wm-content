# Data and analytics services: BigQuery, Pub/Sub, Dataflow and loading data

A shop's website sends a click event every time someone views a product, and the finance team drops a CSV of yesterday's orders into a bucket each morning. The marketing team wants one place to ask questions of both. On Google Cloud, a common answer is a pipeline: **Pub/Sub** is the post room that receives the events, **Dataflow** is the sorting line that cleans and shapes them, and **BigQuery** is the library where everything is shelved and searchable.

## BigQuery: the data warehouse

**BigQuery** is a **serverless data warehouse**. You don't size or manage servers; you load data and run SQL.

- Data lives in **tables** inside **datasets**. A dataset has a **location**, either a region or a multi-region such as `US` or `EU`, and its tables stay there.
- **Storage and compute are separate**. You pay for data stored and, separately, for the queries you run.
- **Pricing models**: **on-demand**, where you pay per amount of data each query scans (per TB), or **capacity**, where you buy processing power in **slots** through BigQuery **editions**. Check the current pricing page for prices.
- To learn without a bill, the **BigQuery sandbox** works without a billing account, and there is a free monthly tier for storage and queries; check the pricing page for the current amounts.

## Getting data in

| Method | When to use it |
|---|---|
| `bq load` from Cloud Storage | Batch files: CSV, JSON, Avro, Parquet |
| Storage Write API | Streaming rows from an application |
| External tables and **BigLake** | Query data where it is, in Cloud Storage, without loading it |
| BigQuery Data Transfer Service | Scheduled imports from SaaS sources and other services |
| Pub/Sub BigQuery subscription | Writing messages straight into a table |

## Querying, and keeping queries cheap

You query with **standard SQL** (GoogleSQL) in the console's query editor or with `bq query --use_legacy_sql=false`. Before running a large query, do a **dry run**: the console shows "This query will process N bytes", and `bq query --dry_run` reports the same without running it.

On-demand cost depends on bytes scanned, so design tables to scan less:

- **Partitioned tables** split data by a date or timestamp column (or an integer range). A query that filters on that column reads only the matching partitions.
- **Clustered tables** sort data within partitions by up to a few columns, so filters on those columns skip blocks.
- Select only the columns you need; `SELECT *` reads every column.

Every query is a **job**. You can see job status, bytes processed and errors in the console's job history, or with `bq ls -j`.

## Pub/Sub: messaging between systems

**Pub/Sub** is a global messaging service. **Publishers** send messages to a **topic**; each **subscription** on that topic receives a copy.

- **Pull** subscriptions: your code asks for messages.
- **Push** subscriptions: Pub/Sub sends each message to an HTTPS endpoint.
- **BigQuery** and **Cloud Storage** subscriptions write messages directly to a table or bucket.

Pub/Sub **decouples** systems: the website doesn't need to know who reads its events, and a slow consumer doesn't slow the website down. Teams that already use Apache Kafka can use **Managed Service for Apache Kafka** instead.

## Dataflow and Spark

- **Dataflow** runs **Apache Beam** pipelines as a managed service, for both **batch** and **streaming** data. It scales workers for you. Google-provided **templates** cover common jobs, such as Pub/Sub to BigQuery, without writing code.
- **Managed Service for Apache Spark** (formerly Dataproc) runs Spark and Hadoop jobs for teams that already have Spark code.

## Next steps and redundancy

- **BigQuery ML** trains and runs machine learning models with SQL, inside BigQuery.
- **Looker** builds governed dashboards and reports on top of BigQuery.
- For redundancy, store datasets in a **multi-region** location, or copy or replicate datasets to another region.

## Worked example

Click events are published to a Pub/Sub topic `clicks`. A Dataflow streaming job from a template reads the subscription, drops bot traffic and writes rows to `shop.clicks` in BigQuery. Each morning, a scheduled `bq load` adds the orders CSV from Cloud Storage to `shop.orders`. Marketing joins the two tables in SQL.

```bash
bq mk --dataset --location=US shop
bq load --source_format=CSV --skip_leading_rows=1 --autodetect \
    shop.orders gs://example-data-2731/orders.csv
bq query --use_legacy_sql=false --dry_run \
    'SELECT customer_id, SUM(total) AS spend FROM shop.orders GROUP BY customer_id'
```

To cut cost as `orders` grows, the team creates a partitioned and clustered copy:

```sql
CREATE TABLE shop.orders_p
PARTITION BY DATE(order_ts)
CLUSTER BY customer_id
AS SELECT * FROM shop.orders;
```

A query filtered on one day of `order_ts` now scans one partition instead of the whole table.

## Try it

1. Open **BigQuery** in the console (the sandbox works without billing).
2. In the query editor, query a public dataset, for example `SELECT name, SUM(number) AS total FROM bigquery-public-data.usa_names.usa_1910_2013 GROUP BY name ORDER BY total DESC LIMIT 10`. Before running, note the bytes the editor says it will process.
3. In Cloud Shell, create a topic and a subscription: `gcloud pubsub topics create demo` and `gcloud pubsub subscriptions create demo-sub --topic=demo`. Publish with `gcloud pubsub topics publish demo --message=hello` and read it with `gcloud pubsub subscriptions pull demo-sub --auto-ack`.
4. Clean up: `gcloud pubsub subscriptions delete demo-sub` and `gcloud pubsub topics delete demo`.

## Exam tips

- Serverless analytics with SQL over large data: BigQuery. Not for transactional workloads.
- Estimate cost before running a query with a dry run; cut scanned bytes with partitioning and clustering.
- Decoupled, asynchronous messaging and event ingestion: Pub/Sub.
- Managed Apache Beam for batch and streaming: Dataflow; existing Spark or Hadoop jobs: Managed Service for Apache Spark.

## Key terms

- **Dataset**: a container of tables with a fixed location.
- **Slot**: a unit of BigQuery processing capacity.
- **Partitioning** and **clustering**: table designs that reduce scanned data.
- **Topic** and **subscription**: where messages are published and how they are received.
- **Apache Beam**: the programming model Dataflow runs.
