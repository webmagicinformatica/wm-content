# OpenTelemetry and Prometheus together: OTLP ingestion, metric names and resource attributes

You instrument a checkout service with OpenTelemetry and create a counter called `checkout.orders`. In Prometheus you search for it and find nothing, until a colleague points out `checkout_orders_total`. And where did `service.name` go? OpenTelemetry and Prometheus have different data models, and a translation happens between them. Like moving between countries with different plugs: the adapter keeps the appliance working, but you need to know which pins map to which.

## Three ways to get OpenTelemetry metrics into Prometheus

| Way | How it works | Notes |
|---|---|---|
| **Scrape the Collector** | The Collector's `prometheus` exporter exposes a `/metrics` endpoint; Prometheus scrapes it | Pull model, familiar to Prometheus users |
| **Remote write** | The Collector's `prometheusremotewrite` exporter pushes to Prometheus | Prometheus must run with `--web.enable-remote-write-receiver` |
| **Native OTLP** | Prometheus 3 receives OTLP itself | Start with `--web.enable-otlp-receiver`; endpoint `/api/v1/otlp/v1/metrics` |

With native OTLP, an SDK or Collector sends metrics straight to Prometheus. From a Collector, use the `otlp_http` exporter with `endpoint: http://prometheus:9090/api/v1/otlp`; it adds `/v1/metrics` itself. The Prometheus documentation also recommends allowing out-of-order samples for OTLP, because pushed data can arrive slightly late:

```yaml
# prometheus.yml
storage:
  tsdb:
    out_of_order_time_window: 30m
otlp:
  promote_resource_attributes:
    - service.instance.id
    - deployment.environment.name
```

## The other direction

The Collector's **`prometheus` receiver** uses the same `scrape_configs` syntax as Prometheus to scrape existing `/metrics` endpoints. Applications already instrumented with a Prometheus client library can join an OpenTelemetry pipeline without changes.

## Names: dots, units and suffixes

By default, translation makes OpenTelemetry names look like classic Prometheus names:

- dots and other unsupported characters become **underscores**: `checkout.orders` becomes `checkout_orders`;
- the **unit** is added as a suffix: a histogram `http.server.request.duration` with unit `s` becomes `http_server_request_duration_seconds`;
- monotonic counters get **`_total`**: `checkout_orders_total`;
- units in curly braces, such as `{order}`, are annotations and add no suffix.

Prometheus 3 supports **UTF-8** metric and label names, so the dots could be kept. The `otlp.translation_strategy` setting chooses the behaviour. The default, `UnderscoreEscapingWithSuffixes`, gives the names above; other strategies keep UTF-8 names with suffixes (`NoUTF8EscapingWithSuffixes`) or skip translation (`NoTranslation`). With UTF-8 names, PromQL needs the quoted form, such as `{"checkout.orders"}`. Pick one strategy and keep it, because changing it renames every series and breaks dashboards.

## Resource attributes: job, instance and target_info

A Prometheus series has labels, but no separate resource. So:

- `service.name` (with `service.namespace` in front, if set) becomes the **`job`** label;
- `service.instance.id` becomes the **`instance`** label;
- all other resource attributes go to one extra series per target, **`target_info`**, with those attributes as labels and the same `job` and `instance`.

To use another resource attribute on every series, for example `deployment.environment.name`, list it under **`otlp.promote_resource_attributes`**. Promote only a few: each promoted attribute is a label on every series. For the rest, join with `target_info` in PromQL when you need it.

## Temporality

Prometheus stores **cumulative** values: each sample is the running total. Some SDKs and backends use **delta** temporality, where each export carries only the change. Delta metrics must be converted, for example with the Collector's **`deltatocumulative`** processor before export, or by configuring the SDK to export cumulative values.

## Histograms

OpenTelemetry **exponential histograms** map to Prometheus **native histograms**, which store many buckets efficiently in one series. Explicit-bucket histograms map to classic histograms with `_bucket`, `_sum` and `_count` series. Check the Prometheus documentation for the native histogram settings your version needs.

## Worked example: one counter, end to end

1. The checkout service creates `meter.create_counter("checkout.orders", unit="{order}")` with resource `service.name=checkout`, `service.instance.id=pod-7f9c`, `deployment.environment.name=production`.
2. It sends OTLP to a Collector, which exports with `otlp_http` to `http://prometheus:9090/api/v1/otlp`.
3. Prometheus, started with `--web.enable-otlp-receiver` and the configuration above, stores:

```text
checkout_orders_total{job="checkout", instance="pod-7f9c", deployment_environment_name="production"}
target_info{job="checkout", instance="pod-7f9c", ...other resource attributes...}
```

4. Your query is `sum by (job) (rate(checkout_orders_total[5m]))`.

## Try it

1. Run Prometheus with the OTLP receiver: `docker run --rm -p 9090:9090 prom/prometheus:v3.17.0 --config.file=/etc/prometheus/prometheus.yml --web.enable-otlp-receiver`.
2. Point an OpenTelemetry SDK's metrics exporter at `http://localhost:9090/api/v1/otlp/v1/metrics` (for example with `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`), with `OTEL_SERVICE_NAME=demo`.
3. In the Prometheus UI, search for your metric name with underscores and suffixes, then query `target_info{job="demo"}`.
4. Clean up: stop the container with Ctrl+C.

## Common mistakes

- Searching for the dotted name and concluding the data never arrived.
- Promoting many resource attributes and creating high cardinality.
- Sending delta metrics to Prometheus without converting them.
- Changing the translation strategy after dashboards are built.
- Forgetting the receiver flag, so Prometheus rejects OTLP requests.

## Key terms

- **OTLP receiver**: Prometheus' built-in endpoint for OTLP metrics.
- **Translation strategy**: how OpenTelemetry names become Prometheus names.
- **`target_info`**: the series that carries resource attributes.
- **Promoted resource attribute**: a resource attribute copied as a label onto every series.
- **Temporality**: cumulative or delta reporting.
