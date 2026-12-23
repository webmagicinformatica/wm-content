# Grafana with Prometheus: data source, panels and queries

Your team keeps opening the Prometheus web UI, typing the same three queries, and squinting at one graph at a time. It works for a quick question, but nobody can share it, and nobody sees the whole picture at once. That is the gap Grafana fills. This page shows how Grafana connects to Prometheus, which panel types to pick, and how to write queries in the panel editor that stay correct when someone zooms out.

## Prometheus UI or Grafana?

The Prometheus UI (the **Query** page) is for ad-hoc work: test a selector, check a recording rule, look at one expression. It keeps nothing you build there.

Grafana is the common dashboard tool for Prometheus. It saves dashboards, shares them with your team, mixes many panels on one screen and adds variables, units and thresholds. Grafana does not store your metrics: every panel sends a PromQL query to the Prometheus HTTP API when the dashboard loads or refreshes, and draws what comes back.

## Add a Prometheus data source

A **data source** is Grafana's saved connection to a backend.

1. In the left menu, open **Connections**, then **Add new connection**.
2. Search for `Prometheus`, select it, and click **Add new data source**.
3. In the **Connection** section, set **Prometheus server URL**, for example `http://prometheus:9090`.
4. Under **Interval behaviour**, set **Scrape interval** to the same value as your Prometheus scrape interval (Grafana assumes `15s` when it is empty).
5. Click **Save & test**. A working connection shows "Successfully queried the Prometheus API."

The URL is reached **by the Grafana server**, not by your browser. If Grafana and Prometheus run as containers on one network, use the service name (`http://prometheus:9090`). `http://localhost:9090` inside the Grafana container points at Grafana itself, which is a common reason the test fails.

## Panel types

| Panel | Good for |
|---|---|
| Time series | Rates, latencies and anything over time (the default) |
| Stat | One big number, such as current error ratio or targets up |
| Gauge | One value against a range, such as disk used of 100% |
| Bar gauge | Several values side by side, such as usage per instance |
| Table | Many series with their labels, often with an instant query |
| Heatmap | Histogram buckets over time: where latency is concentrated |

For a histogram heatmap, query the `_bucket` series with `rate()`, set the query **Format** to **Heatmap**, and choose the Heatmap visualization.

## The query editor

Each panel has one or more queries. The Prometheus query editor has two modes:

- **Builder** mode: pick a metric, label filters and operations from lists. Good while you learn the metric names.
- **Code** mode: type PromQL directly, with autocomplete. Grafana keeps the two modes in sync.

Under **Options** you set:

- **Legend**: **Auto**, **Verbose**, or **Custom**. A custom legend uses label templates, so `{{instance}}` shows each series by its `instance` label value.
- **Min step**: the smallest gap between returned points. Raise it when a panel draws more detail than your data has.
- **Format**: Time series, Table or Heatmap.
- **Type**: Range (points over time, for graphs), Instant (the latest value, for stat, gauge and table panels) or Both.

### `$__rate_interval`

Writing `rate(x[1m])` in a dashboard is fragile: when you zoom out, Grafana asks for fewer points, and a fixed short window starts skipping data. Grafana's `$__rate_interval` variable picks the window for you. It is `max($__interval + scrape interval, 4 * scrape interval)`, where the scrape interval is the panel's Min step if set, otherwise the data source's **Scrape interval** setting. The window always covers at least four scrapes, so `rate()` has enough samples. That is why the data source's scrape interval should match Prometheus.

## Units, decimals and thresholds

In the panel options, **Standard options** holds **Unit** (for example *seconds (s)*, *requests/sec (rps)* or *Percent (0-100)*) and **Decimals**. Set the unit and Grafana formats axes and values for you: 0.25 seconds shows as `250 ms`. **Thresholds** colour a value when it crosses a step, for example green below 80 and red from 90. Stat and gauge panels use them for their colour; time series panels can draw them as lines or bands.

## Worked example: request rate per instance

Create a dashboard (**Dashboards > New > New dashboard > + Add visualization**), pick the Prometheus data source, switch to **Code** mode and enter:

```promql
sum by (instance) (rate(http_requests_total[$__rate_interval]))
```

Then:

1. Leave the visualization as **Time series**.
2. Set **Legend** to **Custom** with `{{instance}}`.
3. Set **Unit** to *requests/sec (rps)* and **Decimals** to 1.
4. Give the panel a title, such as *Requests per second by instance*, and save the dashboard.

You get one line per instance, labelled by name, with a readable unit, and the window adapts when you change the time range.

## Importing community dashboards

You do not have to build everything. On grafana.com, the dashboard library lists community dashboards with an ID. To import one, go to **Dashboards > New > Import dashboard**, paste the ID (for example 1860, *Node Exporter Full*) and click **Load**, choose your Prometheus data source, then click **Import**.

Before you trust it, open a few panels in edit mode and read their queries. Check that the metric names and labels match the exporter version you run, that the `job` label matches your scrape config, and that the panels use `$__rate_interval` or a sensible window.

## Try it

1. Add a Prometheus data source to a Grafana instance you control and click **Save & test**.
2. Create a dashboard with a time series panel of `rate(prometheus_http_requests_total[$__rate_interval])`, which Prometheus exposes about itself.
3. Set the legend to `{{handler}}` and the unit to *requests/sec (rps)*.
4. Change the time range from 15 minutes to 24 hours and watch the window adapt.
5. Clean up: delete the test dashboard if you don't want to keep it.

## Exam tips

- Grafana queries Prometheus through its HTTP API and stores no metric data itself.
- A heatmap is the panel for histogram buckets over time.
- `$__rate_interval` exists so `rate()` windows always cover at least four scrape intervals.
- `{{label}}` in a legend inserts that label's value into each series name.
- The Prometheus UI is for ad-hoc queries; dashboards for teams belong in Grafana.

## Key terms

- **Data source**: Grafana's saved connection to a backend such as Prometheus.
- **Panel**: one visualization on a dashboard, with its own queries and options.
- **Builder and Code modes**: the two ways to write a Prometheus query in Grafana.
- **`$__rate_interval`**: a Grafana variable that sizes `rate()` windows from the scrape interval.
- **Threshold**: a value step that changes a panel's colour.
