# Choosing data processing solutions: BigQuery, Dataflow, Pub/Sub, Spark and Data Fusion

A retailer receives supplier files over SFTP every night, loads them with batch scripts, and still can't see today's sales until tomorrow. The business wants live dashboards, fewer manual fixes and data that AI models can use. The architect's job is to pick services for each stage of the pipeline: getting data in, processing it, storing and analysing it, orchestrating the steps and governing the result.

## The stages of a pipeline

| Stage | Main choices |
|---|---|
| **Ingest** | Pub/Sub (events and streams), Storage Transfer Service (bulk files), Datastream (change data capture from databases), BigQuery Data Transfer Service (SaaS and scheduled loads) |
| **Process** | Dataflow, Managed Service for Apache Spark, Cloud Data Fusion, BigQuery SQL |
| **Store and analyse** | BigQuery (warehouse and lakehouse), Cloud Storage (data lake), Bigtable (high-throughput key-value and time series) |
| **Orchestrate** | Cloud Composer (managed Apache Airflow), Workflows |
| **Govern** | Dataplex Universal Catalog (discovery, lineage, data quality) |

## Choosing the processing engine

- **Dataflow** runs Apache Beam pipelines, batch and streaming, with one programming model. It's serverless and autoscales. Choose it for new pipelines, especially streaming ones.
- **Managed Service for Apache Spark** (formerly Dataproc) runs Spark and Hadoop jobs, as clusters or serverless batches. Choose it when you already have Spark code or skills, so you can move without rewriting.
- **Cloud Data Fusion** is a visual, no-code ETL tool with many connectors. Choose it when integration specialists, not developers, build pipelines.
- **BigQuery SQL** transforms data after it's loaded (ELT). Choose it when analysts work in SQL and the data is already in BigQuery.

A useful rule: existing Spark means managed Spark; new streaming means Pub/Sub plus Dataflow; SQL teams mean BigQuery.

## Storing and analysing

- **BigQuery** is the serverless warehouse. **BigLake** tables let it query open-format files (such as Parquet or Apache Iceberg) in Cloud Storage with the same security, so one copy of data serves several engines.
- **Bigtable** handles very high write and read rates with low latency: sensor data, telemetry, personalisation.
- **Cloud Storage** is the landing zone and the long-term lake, with storage classes for cost.

## Orchestrating and governing

- **Cloud Composer** schedules and connects many steps across services with Airflow DAGs; **Workflows** is a lighter, serverless choice for chaining API calls and services.
- **Dataplex Universal Catalog** finds and describes data across projects, tracks lineage and runs data quality checks, so people and AI agents can trust what they use.

## Planning for data growth

- In BigQuery, **partition** tables (usually by date) and **cluster** them by common filter columns, so queries scan less and cost less.
- In Cloud Storage, use lifecycle rules to move older data to colder classes.
- Set table and dataset expiration where data has a natural end of life.

## Worked example: from nightly files to live insight

1. Suppliers send files to a Cloud Storage bucket instead of SFTP (or Storage Transfer Service collects them).
2. Store sales events stream into **Pub/Sub**.
3. A **Dataflow** streaming pipeline cleans and joins the events and writes them to **BigQuery**, partitioned by day.
4. An existing Spark job for supplier reconciliation moves to **Managed Service for Apache Spark** unchanged.
5. **Cloud Composer** runs the nightly steps; **Dataplex** tracks lineage and data quality.
6. Dashboards and ML models read from BigQuery.

## Try it

1. In Cloud Shell, list public BigQuery datasets: `bq ls --project_id=bigquery-public-data | head`
2. Dry-run a query to see how many bytes it would scan: `bq query --use_legacy_sql=false --dry_run 'SELECT name FROM `bigquery-public-data.usa_names.usa_1910_2013` WHERE year = 2000'`
3. Note how the bytes scanned would fall on a table partitioned by year.
4. Nothing to clean up: a dry run creates nothing.

## Exam tips

- "Existing Hadoop or Spark jobs, minimal changes" points to Managed Service for Apache Spark.
- "Real-time" or "streaming" analytics points to Pub/Sub plus Dataflow into BigQuery.
- "Visual" or "no-code" integration points to Cloud Data Fusion.
- "Orchestrate many steps across services on a schedule" points to Cloud Composer.

## Key terms

- **ETL / ELT:** transform before loading, or load and then transform in the warehouse.
- **Apache Beam:** the programming model Dataflow runs.
- **BigLake:** tables over open-format files with warehouse-level security.
- **Partitioning and clustering:** ways to make BigQuery scan less data.
