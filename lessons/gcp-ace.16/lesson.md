# BigQuery and Dataflow jobs: running queries, checking job status and estimating cost

A new analyst runs `SELECT *` on a large events table a few times a day. Nothing breaks, but at the end of the month the BigQuery line on the bill has jumped. Knowing how jobs work, how to see them and how to estimate them first keeps that from happening.

## BigQuery jobs

Everything BigQuery does on your behalf is a **job**. There are four kinds: **query**, **load**, **extract** (export a table to Cloud Storage) and **copy**. Each job has an ID, a state (pending, running or done) and, when it fails, an error.

```bash
bq query --use_legacy_sql=false \
  'SELECT country, COUNT(*) AS n FROM shop.orders GROUP BY country'
bq ls -j -n 10            # the last 10 jobs in the project
bq show -j JOB_ID         # state, bytes processed, errors
```

To look across many jobs with SQL, query the `INFORMATION_SCHEMA.JOBS` view for a region, for example `region-us`. It shows who ran what, when, and how many bytes each job billed.

## Estimating query cost before you run it

- In the console, the query editor shows an estimate such as "This query will process 2.1 GB when run" before you press Run.
- From the command line, a **dry run** returns the same estimate without running the query:

```bash
bq query --use_legacy_sql=false --dry_run \
  'SELECT country FROM shop.orders WHERE order_date = "2026-12-01"'
```

How that turns into money depends on the pricing model:

| Model | You pay for | Fits |
|---|---|---|
| On-demand | Bytes scanned by each query, per TiB | Light or unpredictable use |
| Capacity (editions) | Slots, reserved or autoscaled, in the Standard, Enterprise or Enterprise Plus edition | Steady heavy use, predictable bills |

Check the current pricing page for the rates.

## Cutting query cost

- **Select only the columns you need.** BigQuery stores data by column, so `SELECT *` reads every column. A `LIMIT` does not reduce the bytes scanned on most tables.
- **Partition** tables by date or another column, and filter on the partition column, so only matching partitions are read.
- **Cluster** tables on columns you filter by often, so less data is read inside each partition.
- Set **maximum bytes billed** (`--maximum_bytes_billed`) so a query that would scan too much fails instead of running.
- **Cached results**: running the same query again on unchanged data returns cached results at no charge.

## BigQuery storage pricing

- **Active storage**: tables or partitions changed recently.
- **Long-term storage**: a table or partition not modified for 90 consecutive days drops to a lower price automatically. Reading it does not reset the clock.
- **Logical or physical billing**: per dataset, you choose to pay for uncompressed (logical) bytes or for compressed (physical) bytes, which can be cheaper for data that compresses well.

## Dataflow jobs

Dataflow runs Apache Beam pipelines, batch or streaming. The easiest way to start one is a **template**: Google-provided templates for common tasks (for example Pub/Sub to BigQuery), or **Flex Templates** that package your own pipeline in a container image.

```bash
gcloud dataflow flex-template run orders-stream \
  --template-file-gcs-location=gs://my-bucket/templates/orders.json \
  --region=us-central1 --parameters=inputSubscription=projects/my-proj/subscriptions/orders
gcloud dataflow jobs list --region=us-central1 --status=active
```

A job moves through states such as **Running**, **Succeeded** (Done), **Failed**, **Cancelled** and **Drained**. In the console, the **job graph** shows each step with its throughput and lag, and the **logs** panel shows job and worker logs, which is where failures usually explain themselves.

## Stopping a streaming job: drain or cancel

| Action | What happens | Use when |
|---|---|---|
| **Drain** | Stops reading new input, finishes processing data already in the pipeline, then stops | You want no data lost, for example before replacing the pipeline |
| **Cancel** | Stops at once; data in flight may be lost | The job is broken or you don't need its output |

```bash
gcloud dataflow jobs drain JOB_ID --region=us-central1
gcloud dataflow jobs cancel JOB_ID --region=us-central1
```

## Estimating other costs

For storage and database estimates (Cloud Storage classes, BigQuery storage, Spanner, Cloud SQL), use the **Google Cloud Pricing Calculator** and compare the options side by side before you build.

## Worked example

The analyst's `SELECT *` scans the whole table. You rewrite it to name four columns and filter on the `order_date` partition, check it with `--dry_run`, and set `--maximum_bytes_billed` in the team's saved commands. The estimate falls from the whole table to a single day's partition.

## Try it

1. Open BigQuery Studio and type a query on a public dataset; read the bytes estimate before running it.
2. Run the same query with `bq query --dry_run --use_legacy_sql=false`.
3. Run it for real, then find it with `bq ls -j` and inspect it with `bq show -j`.
4. Run it a second time and notice the result comes from the cache.
5. Clean up: nothing to delete if you only queried public data.

## Exam tips

- "Estimate how much a query will process" points to the console estimate or `bq query --dry_run`.
- "Stop a streaming pipeline without losing data" points to drain, not cancel.
- `bq ls -j` and `bq show -j` show BigQuery job status; `gcloud dataflow jobs list` and the job graph show Dataflow jobs.
- To cut query cost, select fewer columns and filter on partitions; `LIMIT` alone doesn't help.

## Key terms

- **Job**: a unit of BigQuery work: query, load, extract or copy.
- **Dry run**: a query check that returns bytes processed without running.
- **Slot**: a unit of BigQuery compute capacity.
- **Long-term storage**: lower-priced storage after 90 days without changes.
- **Drain**: finish in-flight data, then stop a Dataflow job.
