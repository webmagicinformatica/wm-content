# FinOps on Google Cloud: billing data, labels, budgets and observability costs

The monthly bill went up by a third. Finance asks which team caused it, and nobody can say. Half the increase turns out to be Cloud Logging, from a debug flag someone left on. FinOps is the practice that stops this from being a surprise.

## FinOps in short

FinOps is a way of working where engineering, finance and product teams share responsibility for cloud cost. It runs in three repeating phases:

- **Inform**: make cost visible, allocate it to teams and services, and show it where engineers already look.
- **Optimise**: act on the data, for example right-sizing, discounts and deleting what nobody uses.
- **Operate**: make it routine, with budgets, alerts, reviews and policies that keep cost in line as things change.

The key idea is ownership. The team that deploys a service can see and explain what it costs.

## Billing data you can use

Cost data lives on the **Cloud Billing account** that pays for your projects.

- **Billing > Reports**: charts of cost over time, filtered and grouped by project, service, SKU, location or label, with a forecast for the month.
- **Cost table** and **cost breakdown**: invoice-level detail, and how list price turns into what you pay after discounts and credits.
- **Cloud Billing export to BigQuery**: detailed cost rows written to a BigQuery dataset you choose, as standard usage cost, detailed (resource-level) usage cost and pricing data. Turn it on early. Check the documentation for how much history it includes.
- **FinOps hub**: a console page that brings savings opportunities and commitment use together. Check the current documentation for what it shows.

The export is the one to build on. You can query it with SQL, join it with your own data and chart it in Looker Studio or any BI tool.

## Labels and projects for cost allocation

Two things decide whose cost is whose:

- **Projects**: the strongest boundary. One project per application and environment gives clean numbers with no extra work.
- **Labels**: key-value pairs such as `team=payments` or `env=prod` on resources. They appear in reports and in the export, so you can group cost by team inside a shared project.

Labels apply to cost from the time you add them, not before. Set them in Terraform or your deployment templates so nothing is created without them, and watch the share of cost with no label.

This query adds up one month's cost by team from the export:

```sql
SELECT l.value AS team, ROUND(SUM(cost), 2) AS cost
FROM `my-project.billing.gcp_billing_export_v1_XXXXXX_XXXXXX_XXXXXX`,
  UNNEST(labels) AS l
WHERE l.key = 'team' AND invoice.month = '202612'
GROUP BY team
ORDER BY cost DESC;
```

Credits are stored in a separate field, so this shows cost before credits.

## Budgets and alerts

A **budget** watches the cost of a billing account, or a subset of it such as some projects, services or labels.

- Set an amount, or use last month's spend.
- Add **thresholds** on actual or forecast spend, for example 50%, 90% and 100%.
- Alerts go by email to billing administrators and to Cloud Monitoring notification channels.
- Connect a **Pub/Sub topic** for programmatic notifications. A small function can post to chat, scale down a test environment or open a ticket.

A budget does not cap spending. Resources keep running unless your own automation stops them.

## The cost of observability

Logs, metrics and traces have their own bill, and it grows with traffic:

- **Logs**: you pay for the volume ingested into log buckets beyond a free allotment, and for retention beyond the default. The `_Required` bucket costs nothing.
- **Metrics**: Google Cloud system metrics are free. Custom, log-based, agent and Prometheus metrics are charged by volume. Every unique combination of label values is a separate time series, so **high-cardinality labels** such as user IDs multiply the volume.
- **Traces**: charged by the number of spans ingested beyond a free allotment.

Check the current pricing page for the numbers. Use **Logging > Logs Storage** to see the volume per bucket this month and a projection, and filter Billing reports by the Cloud Logging and Cloud Monitoring services.

## Cutting observability cost

- **Exclusion filters** on the `_Default` sink drop entries before they are stored, so they are not charged.
- **Sampling** keeps a share: `sample(insertId, 0.9)` in an exclusion drops about 90% of the matching entries.
- **Shorter retention** on buckets you rarely read, and a sink to Cloud Storage for logs you must keep for years.
- **Fewer high-cardinality labels** on custom metrics.
- **Trace sampling** in OpenTelemetry instead of tracing every request.
- **Lower log levels** in production, so debug output is never written.

Each cut loses something. Keep errors and audit logs, and cut repetitive successful requests and debug output first.

## Worked example

The team from the opening runs the query above and sees that `team=checkout` doubled. Logs Storage shows the `_Default` bucket ingested far more than usual. They add an exclusion for debug entries:

```bash
gcloud logging sinks update _Default \
  --add-exclusion=name=drop-debug,filter='severity<=DEBUG'
```

Ingestion drops the next day, and a budget alert at 90% of forecast now warns them before the month ends.

## Try it

1. Open **Billing > Reports**, choose your lab project and group by **Service**.
2. Change **Group by** to a label key, if your resources carry one.
3. Open **Logging > Logs Storage** and note the volume for `_Default`.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Analyse cost with SQL" or "join billing with other data" points to the **Cloud Billing export to BigQuery**.
- "Show cost per team in a shared project" points to **labels**; "isolate cost completely" points to separate projects.
- A budget alerts and can notify through **Pub/Sub**; it never stops spending by itself.
- To cut logging cost, use **exclusions and sampling** on the sink, not deleting log entries after they are stored.
- Rising Monitoring cost with custom metrics often means **high cardinality**.

## Key terms

- **FinOps**: shared responsibility for cloud cost, in inform, optimise and operate phases.
- **Billing export**: cost rows written to BigQuery for analysis.
- **Label**: a key-value pair on a resource that appears in billing data.
- **Budget threshold**: a percentage of actual or forecast spend that triggers an alert.
- **Exclusion filter**: a sink rule that drops matching log entries before storage.
- **Cardinality**: the number of distinct time series a metric's labels create.
