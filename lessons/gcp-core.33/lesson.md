# Routing logs: the Log Router, sinks, log buckets and Observability Analytics

Your security team wants every audit log from every project sent to their SIEM (security information and event management) tool. Your developers want error logs kept for a year so they can study trends. Finance wants the logging bill to stop growing because of noisy debug messages. All three are settled in one place: the **Log Router**.

## The Log Router

Every log entry written in a project, by Google Cloud services or by your apps, passes through the **Log Router**. Think of it as a mail-sorting office: every letter is copied to each box whose rules it matches, and junk can be thrown away before it is stored.

The router checks two kinds of rules:

- **Sinks**: a sink has a **filter** and a **destination**. Every entry that matches the filter is routed to that destination.
- **Exclusion filters**: entries that match are dropped for that sink, so they aren't stored or charged there.

## The two default buckets

Each project starts with two **log buckets** (storage containers for logs) and a sink for each:

| Bucket | What goes in | Retention |
|---|---|---|
| `_Required` | Admin Activity and System Event audit logs, and some other audit logs | 400 days. Free. You can't change or exclude it. |
| `_Default` | Everything else, including Data Access audit logs and app logs | 30 days by default; you can change it |

Because `_Required` can't be changed, you always keep a record of who changed what in your project.

## Sinks and destinations

A sink can route matching logs to:

- A **log bucket**, in the same or **another project**: for central logging with its own retention.
- **BigQuery**: to analyse logs with SQL alongside other data.
- **Cloud Storage**: cheap long-term archive.
- **Pub/Sub**: to stream logs to external tools, such as a SIEM.
- **Another Google Cloud project**: whose own Log Router then routes them.

Each sink has a **writer identity**, a service account that writes to the destination. After creating a sink, grant that identity permission on the destination, for example BigQuery Data Editor on the dataset or Pub/Sub Publisher on the topic. Without it, nothing arrives.

## Aggregated sinks

An **aggregated sink** is created at the **organization** or **folder** level with **include children**. It collects matching logs from every project below it, including projects created later. This is how a security team gets audit logs from the whole company without touching each project.

## Controlling cost

- **Exclusion filters** drop noisy logs, such as health checks or debug messages, before they are stored.
- Choose retention per bucket: longer retention keeps data longer and costs more.
- **Data Access audit logs** (who read which data) are **off by default**, except for BigQuery. They can be very large, so turn them on only for the services where you need them.

Check the current pricing page for log storage and retention costs.

## User-defined buckets and Observability Analytics (formerly Log Analytics)

You can create your own log buckets with their own **retention** and **region**, for example to keep EU logs in the EU.

A bucket **upgraded to use Observability Analytics** lets you query logs with **SQL** in the console's **Observability Analytics** page. You can also create a **linked BigQuery dataset**, so BigQuery can query the same logs without copying them.

```sql
SELECT severity, COUNT(*) AS entries
FROM `my-project.us-central1.app-logs._AllLogs`
WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
GROUP BY severity
ORDER BY entries DESC
```

## Worked example

```bash
gcloud logging buckets create app-logs --location=us-central1 \
    --retention-days=365 --enable-analytics
gcloud logging sinks create errors-to-app-logs \
    logging.googleapis.com/projects/my-project/locations/us-central1/buckets/app-logs \
    --log-filter='severity>=ERROR'
gcloud logging sinks create org-audit-to-siem \
    pubsub.googleapis.com/projects/sec-project/topics/siem-feed \
    --organization=123456789012 --include-children \
    --log-filter='logName:"cloudaudit.googleapis.com"'
gcloud logging sinks update _Default --add-exclusion=name=drop-debug,filter='severity<INFO'
```

1. A user-defined bucket `app-logs` keeps errors for 365 days, with Observability Analytics on.
2. A sink routes errors into it.
3. An aggregated sink at the organization sends every audit log to a Pub/Sub topic that feeds the SIEM. Its writer identity, shown by `gcloud logging sinks describe`, gets Pub/Sub Publisher on the topic.
4. An exclusion on the `_Default` sink drops debug logs.

## Try it

1. Open **Logging > Logs Storage** and look at `_Required` and `_Default` and their retention.
2. Open **Logging > Log Router** and look at the two default sinks and their filters.
3. Create a sink to a new BigQuery dataset with the filter `severity>=WARNING`. Note the writer identity the console shows, and check it got access to the dataset.
4. Clean up: delete the sink with `gcloud logging sinks delete SINK_NAME`, then delete the dataset.

## Exam tips

- Logs from every project in an organization: an aggregated sink at the organization or folder level.
- Logs to an external SIEM: a sink to Pub/Sub. Long-term cheap archive: Cloud Storage. SQL analysis: BigQuery or Observability Analytics.
- A sink that delivers nothing usually means its writer identity lacks permission on the destination.
- `_Required` keeps Admin Activity audit logs for 400 days and can't be changed; Data Access logs are off by default except BigQuery.

## Key terms

- **Log Router**: checks every entry against sinks and exclusions.
- **Sink**: a filter plus a destination.
- **Writer identity**: the service account a sink writes with.
- **Log bucket**: storage for logs with its own retention.
- **Aggregated sink**: a sink that includes all child projects.
- **Observability Analytics**: SQL queries over upgraded log buckets.
