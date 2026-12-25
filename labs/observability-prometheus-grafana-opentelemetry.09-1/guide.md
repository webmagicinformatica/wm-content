# Lab: Build a Collector pipeline with processors and two exporters

**Goal**: turn the Collector from a printer into a real pipeline: protect it with `memory_limiter`, drop the noisy home-page spans with `filter`, stamp every span and metric with `deployment.environment.name` using `transform` and OTTL, batch what the `debug` exporter sends, and send metrics to Prometheus through the Collector's `prometheus` exporter. Then watch the Collector's own metrics.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 35 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the manual instrumentation lab: both services send traces and metrics over OTLP to `otel-collector`.

## Step 1: Write the pipeline

Replace the whole of `otel/collector.yaml` with this version:

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20

  filter/drop-home:
    error_mode: ignore
    traces:
      span:
        - 'attributes["http.route"] == "/"'

  transform/environment:
    error_mode: ignore
    trace_statements:
      - set(resource.attributes["deployment.environment.name"], "lab")
    metric_statements:
      - set(resource.attributes["deployment.environment.name"], "lab")

exporters:
  debug:
    verbosity: detailed
    sending_queue:
      batch:
        flush_timeout: 5s

  prometheus:
    endpoint: 0.0.0.0:8889

service:
  telemetry:
    metrics:
      readers:
        - pull:
            exporter:
              prometheus:
                host: 0.0.0.0
                port: 8888
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, filter/drop-home, transform/environment]
      exporters: [debug]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter, transform/environment]
      exporters: [prometheus]
```

Read it from top to bottom:

- **`memory_limiter`** checks memory every second and starts refusing data when the Collector reaches 80% of its memory limit, so a burst can't crash it. It always comes **first** in a pipeline.
- **`filter/drop-home`** drops spans whose `http.route` is `/`. The load generator calls the home page as a health check, and those spans tell you nothing. The condition is written in OTTL, the OpenTelemetry Transformation Language. The part after the slash names this instance, so you can have several filters.
- **`transform/environment`** runs OTTL statements: `set(resource.attributes["deployment.environment.name"], "lab")` adds the environment to the resource of every span and metric. A real setup would set `production` or `staging` here, or let the SDK set it.
- **`sending_queue.batch`** on the `debug` exporter groups spans into bigger batches, flushed at least every 5 seconds, so the exporter sends fewer, bigger requests. Batching now lives in each exporter's sending queue: the old `batch` processor is deprecated in current Collector releases and planned for removal, although you will still see it in older configurations and guides.
- The **`prometheus` exporter** serves the metrics it receives on port 8889 for Prometheus to scrape.
- `service.telemetry.metrics` makes the Collector publish **its own** metrics on port 8888, on all interfaces so Prometheus can reach them.
- The **traces** pipeline uses all three processors and the `debug` exporter; the **metrics** pipeline uses two (no span filter) and the `prometheus` exporter. The `prometheus` exporter needs no batching, because Prometheus pulls from it.

Check it:

```bash
docker compose run --rm otel-collector validate --config=/etc/otelcol-contrib/config.yaml
```

No output means it is valid. A typo in a component name or an unused-but-referenced component is reported here, before it can break the running Collector.

## Step 2: Scrape the Collector from Prometheus

Replace the whole of `prometheus/prometheus.yml` with this version, which adds two jobs at the end:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - rules/*.yml

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: node
    static_configs:
      - targets: ["node-exporter:9100"]

  - job_name: shop
    scrape_interval: 5s
    static_configs:
      - targets: ["shop:8080", "inventory:8080"]
        labels:
          env: lab
    relabel_configs:
      - source_labels: [__address__]
        regex: "([^:]+):\\d+"
        target_label: app
        replacement: "$1"

  - job_name: blackbox
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets: ["http://shop:8080/"]
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115

  - job_name: otel-collector
    honor_labels: true
    static_configs:
      - targets: ["otel-collector:8889"]

  - job_name: otel-collector-internal
    static_configs:
      - targets: ["otel-collector:8888"]
```

- `otel-collector` scrapes the metrics the apps sent over OTLP. `honor_labels: true` keeps the `job` and `instance` labels the exporter sets from each service's resource (`service.name` and `service.instance.id`) instead of replacing them with the Collector's address.
- `otel-collector-internal` scrapes the Collector's own health metrics.

Apply both changes:

```bash
docker compose restart otel-collector
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

On **Status > Target health** in Prometheus, both new jobs show **UP** within 30 seconds.

## Step 3: Check the filter and the transform

1. The home-page spans are gone:

```bash
docker compose logs otel-collector --no-log-prefix --since 10s | grep -c 'Name           : GET /$'
```

It prints `0`, while `GET /checkout` and `GET /reserve` spans still appear.

2. Every span carries the environment:

```bash
docker compose logs otel-collector --no-log-prefix --since 10s | grep 'deployment.environment.name'
```

Each resource block shows `-> deployment.environment.name: Str(lab)`.

## Step 4: Query the OpenTelemetry metrics in Prometheus

On the Prometheus **Query** page:

```promql
shop_items_sold_total
```

The OpenTelemetry counter `shop.items.sold` arrives as `shop_items_sold_total`: dots became underscores and the exporter added `_total` for a counter. Its labels are `job="shop"` (from `service.name`), an `instance` that is the service instance id, `shop_item` and `otel_scope_name`.

```promql
sum by (job, http_route) (rate(http_server_request_duration_seconds_count[2m]))
```

Request rates from the Flask instrumentation's `http.server.request.duration` histogram, per service and route, with no Prometheus client code involved.

```promql
target_info{job="shop"}
```

The resource attributes that didn't become `job` or `instance` live on this one series per service, including `deployment_environment_name="lab"` from your transform.

## Step 5: Read the Collector's own metrics

```promql
rate(otelcol_receiver_accepted_spans[2m])
```

Spans per second the OTLP receiver accepted.

```promql
rate(otelcol_exporter_sent_spans[2m])
```

Spans per second the `debug` exporter sent: a little lower than accepted, because the filter dropped the home-page spans. You can see that count directly. The metric name contains a dot, which Prometheus 3 supports when you quote the name inside the braces:

```promql
{"otelcol_processor_filter_spans.filtered"}
```

In production you would alert on `otelcol_receiver_refused_spans` (the memory limiter pushing back) and on exporter failures, the same way you alert on any service.

## Check your work

- No `GET /` spans reach the `debug` exporter, and every span has `deployment.environment.name: Str(lab)`.
- `shop_items_sold_total` and `http_server_request_duration_seconds_count` return data in Prometheus.
- The `otel-collector-internal` target is UP and `otelcol_receiver_accepted_spans` returns data.

## Clean up

Keep everything for the next lab. When you stop for the day, run `docker compose down` and stop the Codespace.
