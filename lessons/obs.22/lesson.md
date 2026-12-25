# Cost and cardinality: keeping telemetry useful and affordable

The observability bill doubled last quarter, and nobody added a service. Prometheus needs twice the memory it did. When you look, one metric that someone added for debugging has a label holding the full request path, and it makes up a third of all series. Telemetry is like a phone plan: the useful calls are cheap; the bill comes from the apps you forgot were running in the background.

## What you pay for

| Signal | Main cost driver |
|---|---|
| Metrics | **Active series**: every unique combination of metric name and label values |
| Logs | **GB ingested** and **GB retained** |
| Traces | **GB ingested** and retained, driven by traffic and spans per request |
| All | **Query load**: heavy dashboards and wide queries |

For metrics, **cardinality** (the number of series) is the key number. A metric with labels `method` (5 values), `route` (20) and `code` (10) can have up to 1,000 series per instance. Replace `route` with a raw path that contains ids and the number has no limit. Self-run Prometheus pays in memory and disk; managed services usually bill by series or samples. Check your provider's current pricing page.

## Finding expensive metrics

- **Status > TSDB Status** in the Prometheus UI lists the metric names and label names with the most series, and the label pairs with the most values.
- A PromQL query shows the top metric names by series count:

```promql
topk(10, count by (__name__)({__name__=~".+"}))
```

- For one metric, count series per label to find the culprit:

```promql
count(count by (path) (http_requests_by_path_total))
```

- Watch the total over time with `prometheus_tsdb_head_series`.

Run the wide query rarely and on a quiet server: it touches every series.

## Cutting metrics

1. **Fix the source**: use the route template (`/orders/{id}`) instead of the raw path, and remove debug metrics. This is the best fix.
2. **Drop at ingestion** with `metric_relabel_configs`, which run after the scrape and before storage:

```yaml
metric_relabel_configs:
  - source_labels: [__name__]
    regex: http_requests_by_path_total
    action: drop
```

   The Collector can do the same with the `filter` processor. Dropping a single label with `labeldrop` is only safe when the remaining labels still make every series unique; otherwise series collide.

3. **Aggregate** with recording rules, for example request rate by service and route, and keep dashboards on the aggregated series.
4. **Shorter retention** for raw data, with longer retention for aggregated or downsampled data in a long-term store.

## Cutting logs and traces

- **Logs**: drop debug and health-check lines at the agent (Alloy or the Collector), keep labels low in cardinality, and set retention per stream or tenant where your backend allows it.
- **Traces**: sample. Head sampling keeps a fixed share cheaply; tail sampling keeps every error and slow trace and a small share of the rest.
- **Keep errors**: whatever you cut, keep failures in full; they are what you need during an incident.

## Adaptive approaches

Some tools find telemetry nobody uses. **Grafana Cloud's Adaptive Metrics** looks at which series are queried and suggests aggregations for the rest; **Adaptive Logs** suggests which log patterns to drop or sample. Most backends also have **usage reports** showing series and volume by team or service. Use them to find owners before you cut.

## Habits that keep costs down

- **A label budget**: agree on allowed labels and a limit on values per label.
- **Review new metrics like code**: a reviewer asks "what is the cardinality of each label?"
- **Alert on series growth**: for example when `prometheus_tsdb_head_series` grows sharply in a day.
- **Delete what nobody queries**, after checking with its owner.

## Worked example: one huge bar

1. TSDB Status shows `http_requests_by_path_total` with far more series than any other metric. A bar chart of series per metric has one bar towering over the rest.
2. `count(count by (path) (http_requests_by_path_total))` shows tens of thousands of distinct paths: each contains an order id.
3. The service already exports `http_requests_total` with a `route` label, so the path metric adds nothing useful.
4. You add the `drop` rule above, then remove the metric from the code in the next release.
5. After the next scrapes, the bar disappears from the chart, total head series falls by about a third, and Prometheus memory follows over the following hours.

## Try it

1. Run `docker run --rm -p 9090:9090 prom/prometheus:v3.17.0` and open `http://localhost:9090`.
2. Open **Status > TSDB Status** and note the top metric names by series count.
3. Run `topk(10, count by (__name__)({__name__=~".+"}))` and compare.
4. Clean up: stop the container with Ctrl+C.

## Common mistakes

- Labels with ids, emails, raw paths or timestamps.
- Dropping a label with `labeldrop` and causing duplicate series.
- Cutting error logs and failed traces along with the noise.
- Optimizing without knowing who uses the data.

## Key terms

- **Active series**: series that received samples recently and are held in memory.
- **Cardinality**: the number of distinct series, or values of a label.
- **metric_relabel_configs**: rules that change or drop scraped series before storage.
- **Recording rule**: a precomputed query stored as a new series.
- **Label budget**: an agreed limit on labels and their values.
