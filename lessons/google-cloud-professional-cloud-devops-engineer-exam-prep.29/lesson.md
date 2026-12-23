# Routing and retaining logs: sinks, exclusions, sampling and cost

Your logging bill doubled last month. Most of the new volume is successful health checks and debug lines that nobody reads, while the security team asks for a year of audit history in BigQuery. Both problems are solved in the same place: the **Log Router**.

## How the Log Router works

Every log entry that reaches Cloud Logging passes through the Log Router of its project (or folder or organization). The router checks each **sink** in turn. A sink has an **inclusion filter** (which entries it takes), optional **exclusion filters** (which of those it drops) and a **destination**. One entry can match several sinks and be copied to each of them.

Every project starts with two sinks and two log buckets:

| Sink | Sends | To bucket | Retention |
|---|---|---|---|
| `_Required` | Admin Activity and System Event audit logs, Access Transparency logs | `_Required` | 400 days, fixed, no charge |
| `_Default` | Everything not taken by `_Required` | `_Default` | 30 days by default, configurable |

You can't change or disable the `_Required` sink. You can edit the `_Default` sink: add exclusions, change its filter or disable it.

## Sink destinations

| Destination | Use it for |
|---|---|
| Log bucket (same or another project) | Search in the Logs Explorer and Observability Analytics (formerly Log Analytics); central logging projects |
| BigQuery dataset | SQL analysis, long-term reporting, joining logs with other data |
| Cloud Storage bucket | Cheap long-term archive and compliance copies |
| Pub/Sub topic | Streaming to other tools (a SIEM, Splunk, a Dataflow pipeline) |
| Another Google Cloud project | Hand the entries to that project's own Log Router |

Sinks can also be created at folder or organization level as **aggregated sinks**, to collect logs from every project below them.

## The writer identity

A sink writes with its own service account, called the **writer identity**. The destination must allow that identity to write:

- BigQuery: `roles/bigquery.dataEditor` on the dataset
- Cloud Storage: `roles/storage.objectCreator` on the bucket
- Pub/Sub: `roles/pubsub.publisher` on the topic
- A log bucket in another project: `roles/logging.bucketWriter`

The console often grants this for you when the destination is in the same project. With `gcloud`, or across projects, grant it yourself. A sink whose writer identity lacks access fails quietly: the sink exists, but no data arrives, and Cloud Logging reports the error on the sink.

```bash
gcloud logging sinks create audit-to-bq \
  bigquery.googleapis.com/projects/my-project/datasets/audit_logs \
  --log-filter='logName:"cloudaudit.googleapis.com"' --use-partitioned-tables
gcloud logging sinks describe audit-to-bq --format='value(writerIdentity)'
```

## Exclusions and sampling

An **exclusion filter** on a sink drops matching entries before they reach that sink's destination. Excluded entries aren't stored in that bucket, so you don't pay to store them there. Typical candidates are successful health checks, chatty debug logs and duplicate access logs.

The `sample()` function excludes a fraction instead of everything. On a sink, this exclusion filter drops 90% of successful load balancer requests and keeps 10%:

```
resource.type="http_load_balancer" AND httpRequest.status<400 AND sample(insertId, 0.9)
```

What you lose: excluded entries can't be searched in that bucket, so you can't investigate a single request that was dropped. Exclusions on one sink don't affect other sinks, so a common pattern is to exclude noisy logs from `_Default` while a separate sink still archives everything to Cloud Storage.

## Retention and storage cost

Each log bucket has a retention period. Change it on `_Default` or on your own buckets:

```bash
gcloud logging buckets update _Default --location=global --retention-days=60
```

Longer retention in a log bucket costs more; BigQuery and Cloud Storage have their own storage prices, and Cloud Storage archive classes are cheapest for data you rarely read. Check the current Cloud Logging pricing page for the free monthly allotment and rates.

## Cost management

- **Logs Storage page** (**Logging > Logs Storage**): ingestion volume per bucket, this month and projected.
- **Ingestion by source**: in Metrics Explorer, the Logging metric for bytes ingested, grouped by resource type or log name, shows which source grew.
- **Budget alerts** in Cloud Billing, plus an alert policy on log ingestion volume, warn you before the bill does.

## Worked example

A team wants 90 days of searchable logs, one year of audit history and lower cost.

1. Set `_Default` retention to 90 days.
2. Add an exclusion to `_Default` that drops 90% of successful health check requests.
3. Create a sink `audit-to-bq` to a BigQuery dataset for audit logs, and grant its writer identity BigQuery Data Editor on the dataset.
4. Create a sink to a Cloud Storage bucket with an archive storage class for all logs, as a compliance copy.
5. Watch the Logs Storage page for a week to confirm volume dropped.

## Try it

1. Open **Logging > Log Router** and look at the `_Required` and `_Default` sinks.
2. Open **Logging > Logs Storage** and note the ingestion volume and the retention of `_Default`.
3. Create a sink `try-sink` to a new Cloud Storage bucket with the filter `severity>=ERROR`, and check its writer identity.
4. Clean up: `gcloud logging sinks delete try-sink` and delete the bucket.

## Exam tips

- Audit logs in `_Required` are kept 400 days at no charge; `_Default` keeps 30 days unless you change it.
- No data in a new sink's destination: check the writer identity's role on the destination.
- To cut cost without losing everything, use an exclusion with `sample()` on `_Default`, and keep a full copy elsewhere if you need it.
- BigQuery for SQL analysis, Cloud Storage for cheap archive, Pub/Sub for streaming to third-party tools.

## Key terms

- **Log Router**: the service that sends each entry to every matching sink.
- **Sink**: an inclusion filter, exclusion filters and a destination.
- **Writer identity**: the service account a sink writes with.
- **Exclusion filter**: a filter that drops matching entries from one sink.
- **Retention**: how long a log bucket keeps entries.
