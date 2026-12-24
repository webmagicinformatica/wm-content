# Loading data: gcloud storage, BigQuery loads and Storage Transfer Service

An analyst has a folder of CSV files on a laptop, the finance team keeps years of exports on an on-premises file server, and marketing wants last night's ad data in BigQuery every morning. All three are "loading data", and each one has a different right tool.

## Files from your machine: gcloud storage

`gcloud storage` is the current command group for Cloud Storage. The older `gsutil` tool still exists but is legacy, so prefer `gcloud storage` in new scripts.

```bash
gcloud storage cp report.csv gs://my-bucket/raw/
gcloud storage cp -r ./exports gs://my-bucket/exports/
gcloud storage cp archive.tar --storage-class=NEARLINE gs://my-bucket/
gcloud storage rsync ./exports gs://my-bucket/exports --recursive
gcloud storage ls gs://my-bucket/exports/
```

- `cp` copies, `mv` moves, `ls` lists, and `rsync` copies only what changed.
- `-r` (or `--recursive`) handles folders.
- `--storage-class` sets the class on upload, so cold data can go straight to Nearline, Coldline or Archive.
- For large files, `gcloud storage` can split an upload into parts sent in parallel (parallel composite uploads) and handles retries for you.

## Tables: loading into BigQuery

`bq load` runs a **load job** that reads files into a table. It accepts CSV, newline-delimited JSON, Avro, Parquet and ORC. Give a schema, or let BigQuery infer one with `--autodetect`. Avro and Parquet carry their own schema.

```bash
bq load --source_format=CSV --skip_leading_rows=1 --autodetect \
  sales.orders "gs://my-bucket/raw/orders-*.csv"
```

The source is a Cloud Storage URI, and a `*` wildcard loads many files in one job. You can also leave data where it is and query it through an **external table**, or a **BigLake** table, which adds fine-grained access control over files in Cloud Storage.

## Three ways rows reach a table

| Way | When | Cost note |
|---|---|---|
| Load job (`bq load`) | Batch files, hourly or daily | Batch loads from Cloud Storage use a shared pool and are free; you pay for storage |
| Streaming (Storage Write API) | Rows must be queryable within seconds | Charged by data ingested; check the current pricing page |
| Query results | Transforming data already in BigQuery | Charged as a query |

## Big or scheduled moves: Storage Transfer Service

Storage Transfer Service is a managed service that copies large amounts of data into Cloud Storage, once or on a schedule. Sources include:

- other clouds, such as Amazon S3 and Azure Blob Storage;
- a list of HTTP or HTTPS URLs;
- on-premises file systems, through **transfer agents** you run on your own machines, grouped in agent pools;
- another Cloud Storage bucket.

```bash
gcloud transfer jobs create gs://old-bucket gs://new-bucket
gcloud transfer jobs list
```

It retries failures, can copy only new or changed files, and can delete source files after a copy if you ask.

## Very large data over a slow link: Transfer Appliance

Work out the transfer time first: data size divided by the bandwidth you can really use. When the answer is weeks rather than days, order a **Transfer Appliance**: Google ships a storage device, you copy the data onto it in your data centre, ship it back, and the data is loaded into a bucket.

## SaaS and scheduled queries: BigQuery Data Transfer Service

BigQuery Data Transfer Service loads data into BigQuery on a schedule from sources such as Google Ads, YouTube and other SaaS products, and from other clouds' storage. It also runs **scheduled queries**, for example a nightly summary table.

## Checking that a load worked

- Storage Transfer Service: the job's runs in the console show files and bytes copied and any errors; logs go to Cloud Logging.
- BigQuery: `bq ls -j` lists recent jobs and `bq show -j JOB_ID` shows a job's state and errors.

## Worked example

The finance team has a lot of files on a file server and a fast enough link. You install transfer agents on two servers, create an agent pool, and create a Storage Transfer Service job from the file system to `gs://finance-raw`, scheduled nightly. A daily `bq load` with a wildcard then loads the new CSV files into a table, and `bq show -j` confirms each job finished.

## Try it

1. Create a bucket and a small CSV file with a header row.
2. Upload it: `gcloud storage cp sales.csv gs://YOUR_BUCKET/`.
3. Create a dataset with `bq mk lab_ds`, then run `bq load --source_format=CSV --skip_leading_rows=1 --autodetect lab_ds.sales gs://YOUR_BUCKET/sales.csv`.
4. Run `bq ls -j` and `bq show -j` with the job ID to see the result.
5. Clean up: `bq rm -r -f lab_ds` and `gcloud storage rm -r gs://YOUR_BUCKET`.

## Exam tips

- Files from a workstation or a VM: `gcloud storage cp` (gsutil is legacy).
- Another cloud, a URL list, an on-premises file system or bucket-to-bucket on a schedule: Storage Transfer Service.
- Many terabytes over a slow or costly link, taking weeks online: Transfer Appliance.
- Files already in Cloud Storage into BigQuery: `bq load` (free batch load); rows needed in seconds: the Storage Write API.
- SaaS sources or scheduled queries into BigQuery: BigQuery Data Transfer Service.

## Key terms

- **Load job**: a BigQuery job that reads files into a table.
- **Schema auto-detection**: BigQuery inferring column names and types from the data.
- **External table**: a table whose data stays in Cloud Storage or another source.
- **Transfer agent**: software you run on premises so Storage Transfer Service can read your file systems.
- **Transfer Appliance**: a physical device for offline data transfer.
