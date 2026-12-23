# Metrics Explorer, dashboards and PromQL

You've just rolled out a new revision of a service, and latency feels worse. Is it the new revision, or everything? A chart of average latency for the whole service won't tell you. You need to slice the data by revision, look at a high percentile, and then keep that view where the whole team can see it.

## Metrics Explorer

**Metrics Explorer** (**Monitoring > Metrics explorer**) is where you ask questions of any metric. You build a query in four parts:

1. **Metric**: pick the resource type and metric, for example *Cloud Run Revision > Request latencies*.
2. **Filter**: keep only the series you want, for example `service_name = checkout`.
3. **Alignment**: turn each time series into evenly spaced points.
4. **Aggregation**: combine many series into fewer, grouped by labels.

The last two are the ones people mix up:

| | Aligner | Reducer |
|---|---|---|
| Works on | one time series at a time | many series at once |
| Over | an **alignment period** (for example 1 minute) | the series in each group |
| Examples | rate, delta, mean, 95th percentile | sum, mean, max, 95th percentile |
| Question it answers | "What happened in each minute?" | "What is the total or typical value across instances?" |

For a counter such as request count, align with **rate** to get requests per second, then reduce with **sum**, grouped by `revision_name`. For a distribution such as latency, choose the **95th percentile**, grouped by revision. Each revision then gets its own line, and a slow one stands out.

You can switch the chart type (line, stacked area, bar, heatmap for distributions), change the time range, and compare with an earlier period.

## PromQL for any metric

Cloud Monitoring accepts **PromQL**, the Prometheus query language, for every metric it stores, not only Prometheus ones. It is the recommended way to write queries in code; the older Monitoring Query Language is being phased out, so check the documentation before using it for new work.

Cloud Monitoring metric names map to PromQL names: replace the first `/` with `:` and the other dots and slashes with underscores. `run.googleapis.com/request_count` becomes `run_googleapis_com:request_count`. Distributions add `_bucket`, `_sum` or `_count`.

```promql
sum by (revision_name) (
  rate(run_googleapis_com:request_count{monitored_resource="cloud_run_revision", service_name="checkout"}[5m])
)
```

```promql
histogram_quantile(0.95,
  sum by (le, revision_name) (
    rate(run_googleapis_com:request_latencies_bucket{monitored_resource="cloud_run_revision", service_name="checkout"}[5m])
  )
)
```

The first gives requests per second by revision. The second gives the 95th percentile latency by revision. In Metrics Explorer, switch from **Builder** to **Code** and choose **PromQL** to run them.

## Dashboards

A chart you only see once doesn't help the next person on call. A **custom dashboard** (**Monitoring > Dashboards > Create dashboard**) keeps the views your team needs. Google also provides predefined dashboards for many services.

- **Widgets**: line, stacked area and bar charts, heatmaps, scorecards, gauges, tables, **text** (Markdown), **logs panels**, alert charts and incident lists.
- **Filters**: a dashboard filter applies a label value, such as a revision or a region, to every chart that has that label. **Template variables** let a viewer pick the value from a drop-down and apply it to the widgets you choose.
- **Sharing**: a dashboard belongs to the project. Anyone with a Monitoring viewer role on the project can open it, and you can copy a link that keeps the current filters and time range.
- **Dashboards as code**: every dashboard is JSON. Export it, keep it in Git, review changes, and apply it with gcloud or Terraform (`google_monitoring_dashboard`).

```bash
gcloud monitoring dashboards list --format="value(name,displayName)"
gcloud monitoring dashboards describe DASHBOARD_ID --format=json > checkout.json
gcloud monitoring dashboards create --config-from-file=checkout.json
```

## Playbooks next to the charts

When a chart turns red, the responder needs to know what to do. Put a short **playbook** in a text widget at the top of the dashboard: what each chart means, the first three checks, how to roll back, and a link to the full runbook. Put the same link in the **documentation** of each alert policy, so the notification carries it.

## AI-assisted interpretation

**Gemini Cloud Assist** in the Google Cloud console can explain what a chart shows, point out unusual changes, and help start an investigation across metrics and logs. Treat it as a starting point and confirm with the data. Its features and where they appear change often, so check the current documentation.

## Worked example: latency by revision

1. In Metrics Explorer, choose *Cloud Run Revision > Request latencies* and filter on `service_name = checkout`.
2. Set the aggregation to the 95th percentile, grouped by `revision_name`. The newest revision's line sits clearly above the others.
3. Click **Save chart** and add it to a new dashboard called `checkout`.
4. Add a dashboard filter on `revision_name`, and a text widget with the playbook.
5. Copy the link and share it in the incident channel. Everyone now looks at the same view.

## Try it

You need a project with a Cloud Run service that has had some traffic. Dashboards cost nothing.

1. Open **Monitoring > Metrics explorer** and chart *Cloud Run Revision > Request count*, aligned as a rate and summed by `revision_name`.
2. Switch to **Code**, choose **PromQL**, and run the first query above with your service name.
3. Save the chart to a new dashboard named `try-dashboard`.
4. Clean up: open **Monitoring > Dashboards**, select `try-dashboard` and delete it.

## Exam tips

- The aligner works on each series over time; the reducer combines series across labels. "Total requests across all instances" needs a **sum** reducer.
- For latency, chart a **percentile** of the distribution, not the mean.
- "Keep dashboards consistent across projects and reviewed" points to **dashboard JSON in Git**, applied with gcloud or Terraform.
- PromQL works for **all** Cloud Monitoring metrics, not only Prometheus ones.
- Link the playbook from the dashboard and from the alert documentation.

## Key terms

- **Aligner**: turns one time series into evenly spaced points over an alignment period.
- **Reducer**: combines several time series into one per group.
- **PromQL**: the Prometheus query language, supported for every metric in Cloud Monitoring.
- **Template variable**: a dashboard setting that lets viewers choose a label value for selected widgets.
- **Playbook**: short, practical steps for responding to what a dashboard or alert shows.
