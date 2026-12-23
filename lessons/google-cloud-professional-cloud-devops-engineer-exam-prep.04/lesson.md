# Monitoring and logging across many projects: metrics scopes, log buckets and aggregated sinks

At two in the morning an alert fires: checkout is slow. The checkout service runs in one project, the payments API in another, and the shared database in a third. To see the problem you open three consoles, three Metrics Explorers and three Logs Explorers, and switch between them while the clock runs. One project per application per environment is the right design, but it needs one more thing: a central place to watch it all.

## Metrics scopes: one view of many projects

Every Google Cloud project has a **metrics scope**: the set of projects whose metrics it can see in Cloud Monitoring. By default it contains only the project itself.

You can add other projects to it. The project that holds the scope is the **scoping project**; the projects added to it are **monitored projects**. In the scoping project, charts, dashboards, alerting policies and uptime checks can then use metrics from every monitored project.

- Metrics stay stored in their own projects; the scope only gives a combined view.
- A project can be monitored by more than one scoping project.
- Console path: in the scoping project, **Monitoring > Settings > Metrics Scope**, then **Add projects**. You need monitoring administration rights in the scoping project and permission to add each monitored project.
- People who view dashboards in the scoping project need Monitoring roles there.

The common pattern is a dedicated scoping project with no workloads of its own, so its dashboards and alerts are not tied to any one application.

## Logs: buckets, views and sinks

Logs work differently. Every project's **Log Router** checks each incoming log entry against **sinks**, and each sink sends matching entries to a destination. Each project starts with two log buckets:

| Bucket | Holds | Retention |
|---|---|---|
| `_Required` | Admin Activity audit logs and a few other required logs | Fixed at 400 days |
| `_Default` | Everything else, unless excluded | 30 days by default, configurable |

You can create your own **log buckets** with their own retention and region. A **log view** is a filtered window onto a bucket, for example only the logs from one project or one service.

### Aggregated sinks

A sink created on a **folder** or the **organization** with `--include-children` is an **aggregated sink**: it routes matching logs from every project below it. Point it at a bucket in a central logging project:

```bash
gcloud logging buckets create org-logs \
  --project=central-logging --location=global \
  --retention-days=90 --enable-analytics

gcloud logging sinks create org-to-central \
  logging.googleapis.com/projects/central-logging/locations/global/buckets/org-logs \
  --organization=123456789012 --include-children \
  --log-filter='severity>=WARNING OR logName:"cloudaudit.googleapis.com"'
```

The sink has its own **writer identity**, a service account shown in the command output. Grant it `roles/logging.bucketWriter` on the central project, or no logs arrive. Logs still go to each project's own buckets as well, unless you add exclusions. Ingestion into log buckets is billed, so check the current pricing page and route only what you need.

## Who can see which logs

Access to logs is controlled with IAM on the bucket's project and on **log views**:

- `roles/logging.viewer` lets someone read logs in a project's buckets, but not Data Access audit logs, which need `roles/logging.privateLogViewer`.
- `roles/logging.viewAccessor`, with an IAM Condition naming one view, limits a person to that view. For example, the payments team sees only a view filtered to the payments projects in the central bucket.

This lets one central bucket serve many teams without everyone reading everything.

## Observability Analytics: logs with SQL

A log bucket upgraded for analytics (the `--enable-analytics` flag above) can be queried with SQL from the **Observability Analytics** page. Google renamed this feature from **Log Analytics** in 2026, so older pages and questions may still use that name:

```sql
SELECT severity, COUNT(*) AS entries
FROM `central-logging.global.org-logs._AllLogs`
WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
GROUP BY severity
ORDER BY entries DESC
```

You can also link the bucket to a BigQuery dataset, to join logs with other data. Check the current documentation for which bucket settings can be changed after the upgrade.

## Worked example: a reference layout

A company with production and non-production folders sets up:

- `obs-prod`: the **scoping project** for every production application project. Production dashboards, alerting policies, uptime checks and SLOs live here.
- `obs-nonprod`: the same for non-production, so test alerts never page the on-call engineer.
- `central-logging`: a log bucket per environment with Observability Analytics, fed by an **aggregated sink** on each environment folder, and log views per team.

Application teams keep full access to their own projects. The operations team works in two places instead of thirty.

## Try it

1. In your lab project, open **Monitoring > Settings** and look at the **Metrics Scope** tab. It lists only your project.
2. Open **Logging > Logs Storage** and look at the `_Required` and `_Default` buckets and their retention.
3. Open **Logging > Log Router** and look at the two default sinks.
4. Nothing was created, so there is nothing to clean up. If you create an extra bucket or sink to experiment, delete the sink first and then the bucket.

## Exam tips

- "One dashboard and alerts across many projects" points to a metrics scope in a dedicated scoping project, not copying metrics.
- "All logs from every project in the organization to one place" points to an aggregated sink with `--include-children` on the organization or a folder.
- If a new sink delivers nothing, check that its writer identity has permission on the destination.
- "Team sees only its own logs in a central bucket" points to log views with `roles/logging.viewAccessor`.
- "Query logs with SQL" points to Observability Analytics (formerly Log Analytics) on the bucket, with an optional linked BigQuery dataset.

## Key terms

- **Metrics scope**: the projects whose metrics a project can view in Cloud Monitoring.
- **Scoping project**: the project that holds a multi-project metrics scope.
- **Log bucket**: storage for log entries, with its own retention and region.
- **Log view**: a filtered, access-controlled window onto a log bucket.
- **Aggregated sink**: a folder or organization sink that routes logs from all child projects.
- **Writer identity**: the service account a sink uses to write to its destination.
- **Observability Analytics**: SQL querying of logs in an upgraded log bucket; formerly called Log Analytics.
