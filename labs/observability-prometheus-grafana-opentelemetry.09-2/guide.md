# Lab: OTLP straight into Prometheus, and tail sampling for traces

**Goal**: send the apps' OpenTelemetry metrics straight into Prometheus over OTLP (no scrape in between), promote a resource attribute to a label, and add tail sampling to the traces pipeline so the Collector keeps every error and slow trace but only a tenth of the rest.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 35 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the Collector pipeline lab.

## Step 1: Turn on Prometheus's OTLP receiver

Prometheus 3 can receive OTLP metrics itself, at `/api/v1/otlp/v1/metrics`, once you start it with `--web.enable-otlp-receiver`.

Replace the whole of `compose.yaml` with this version (the only change is that flag on the `prometheus` service):

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
      - --web.enable-otlp-receiver
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "9090:9090"
  node-exporter:
    image: prom/node-exporter:v1.13.1
    ports:
      - "9100:9100"
  alertmanager:
    image: prom/alertmanager:v0.35.1
    volumes:
      - ./alertmanager:/etc/alertmanager:ro
    ports:
      - "9093:9093"
  webhook:
    image: python:3.13-slim
    command: ["python", "-u", "/receiver.py"]
    volumes:
      - ./webhook/receiver.py:/receiver.py:ro
  blackbox-exporter:
    image: prom/blackbox-exporter:v0.30.0
    ports:
      - "9115:9115"
  grafana:
    image: grafana/grafana:13.4.1
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
    ports:
      - "3000:3000"
  otel-collector:
    image: otel/opentelemetry-collector-contrib:0.167.0
    command: ["--config=/etc/otelcol-contrib/config.yaml"]
    volumes:
      - ./otel/collector.yaml:/etc/otelcol-contrib/config.yaml:ro
    ports:
      - "4317:4317"
      - "4318:4318"
  shop:
    build: ./app
    environment:
      ROLE: shop
      OTEL_SERVICE_NAME: shop
      OTEL_TRACES_EXPORTER: otlp
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
      OTEL_EXPORTER_OTLP_PROTOCOL: http/protobuf
      OTEL_METRICS_EXPORTER: otlp
      OTEL_METRIC_EXPORT_INTERVAL: "10000"
      OTEL_LOGS_EXPORTER: none
      OTEL_SEMCONV_STABILITY_OPT_IN: http
    ports:
      - "8080:8080"
  inventory:
    build: ./app
    environment:
      ROLE: inventory
      OTEL_SERVICE_NAME: inventory
      OTEL_TRACES_EXPORTER: otlp
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
      OTEL_EXPORTER_OTLP_PROTOCOL: http/protobuf
      OTEL_METRICS_EXPORTER: otlp
      OTEL_METRIC_EXPORT_INTERVAL: "10000"
      OTEL_LOGS_EXPORTER: none
      OTEL_SEMCONV_STABILITY_OPT_IN: http
  loadgen:
    image: curlimages/curl:8.17.0
    entrypoint: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; curl -s -o /dev/null http://shop:8080/; sleep 0.5; done"]
```

Replace the whole of `prometheus/prometheus.yml` with this version:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

otlp:
  promote_resource_attributes:
    - deployment.environment.name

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

  - job_name: otel-collector-internal
    static_configs:
      - targets: ["otel-collector:8888"]
```

- The `otlp` block configures OTLP ingestion. By default, `service.name` becomes `job`, `service.instance.id` becomes `instance`, and every other resource attribute goes only to `target_info`. `promote_resource_attributes` copies `deployment.environment.name` onto **every** series as a label, so you can filter any metric by environment without a join.
- The `otel-collector` scrape job on port 8889 is gone: metrics now arrive by push. The `otel-collector-internal` job stays.

Check the file first, in a throwaway container, then recreate Prometheus (the flag only applies at start-up). Checking first matters here: a recreated Prometheus with a broken file exits, and `docker compose exec` would then have nothing to run in.

```bash
docker compose run --rm --no-deps --entrypoint promtool prometheus check config /etc/prometheus/prometheus.yml
docker compose up -d prometheus
```

## Step 2: Point the Collector's metrics at Prometheus, and add tail sampling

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

  tail_sampling:
    decision_wait: 10s
    policies:
      - name: keep-errors
        type: status_code
        status_code:
          status_codes: [ERROR]
      - name: keep-slow
        type: latency
        latency:
          threshold_ms: 500
      - name: keep-some-of-the-rest
        type: probabilistic
        probabilistic:
          sampling_percentage: 10

exporters:
  debug:
    verbosity: detailed
    sending_queue:
      batch:
        flush_timeout: 5s

  otlp_http/prometheus:
    metrics_endpoint: http://prometheus:9090/api/v1/otlp/v1/metrics
    sending_queue:
      batch:
        flush_timeout: 5s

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
      processors: [memory_limiter, filter/drop-home, transform/environment, tail_sampling]
      exporters: [debug]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter, transform/environment]
      exporters: [otlp_http/prometheus]
```

What changed:

- The `prometheus` exporter is replaced by **`otlp_http/prometheus`**, which sends metrics over OTLP/HTTP to Prometheus's endpoint. `metrics_endpoint` sets the full URL for the metrics signal, and `sending_queue.batch` batches the pushes. Older configurations call this exporter `otlphttp`, a name that still works but is deprecated.
- **`tail_sampling`** waits `decision_wait: 10s` after a trace's first span, so the trace's spans from both services arrive, then keeps the trace if **any** policy says yes:
  - `keep-errors`: any span has the status `ERROR` (Flask marks server spans with a 5xx response as errors, and your `reserve_stock` span sets it too);
  - `keep-slow`: the trace took longer than 500 ms;
  - `keep-some-of-the-rest`: a random 10%.
- It sits after the filter and transform as the last processor in the traces pipeline. Tail sampling needs every span of a trace in **one** Collector. With several Collector replicas, you would put a load-balancing exporter (routing by trace id) in front.

Validate and restart:

```bash
docker compose run --rm otel-collector validate --config=/etc/otelcol-contrib/config.yaml
docker compose restart otel-collector
```

## Step 3: Check the metrics arrive over OTLP

Wait a minute, then on the Prometheus **Query** page:

```promql
shop_items_sold_total{deployment_environment_name="lab"}
```

The counter arrives with the promoted label `deployment_environment_name`. The attribute's dots became underscores, the default translation for names that also work in older tools.

```promql
target_info{job="shop", deployment_environment_name="lab"}
```

Compare the label sets: `target_info` holds every resource attribute (`telemetry_sdk_language`, `telemetry_sdk_version` and so on), while ordinary series carry only `job`, `instance` and the promoted label.

On **Status > Target health** there is no target for these metrics: OTLP is a push. If metrics stop arriving, look at the Collector's log for exporter errors instead of at a target page.

## Step 4: Count traces before and after sampling

1. How many checkouts happened in the last minute (from the Flask instrumentation's metric, which is not sampled):

```promql
sum(increase(http_server_request_duration_seconds_count{job="shop", http_route="/checkout"}[1m]))
```

2. How many checkout traces the Collector kept in the last minute:

```bash
docker compose logs otel-collector --no-log-prefix --since 60s | grep -c 'Name           : GET /checkout'
```

The second number is about a fifth of the first: the errors, the slow ones (the app is slow on purpose for about 1 request in 20 in each service), and 10% of the rest.

3. Ask the sampler itself, on the Prometheus **Query** page:

```promql
sum by (policy, sampled) (increase(otelcol_processor_tail_sampling_count_traces_sampled[5m]))
```

For each policy you see how many traces it voted to keep (`sampled="true"`) and to drop.

4. Check that kept traces include the errors. Every failed `reserve_stock` span still reaches the `debug` exporter:

```bash
docker compose logs otel-collector --no-log-prefix --since 120s | grep -c 'Status message : out of stock'
```

Notice what sampling did **not** change: the request-rate metric in step 1 counts every checkout. That is why span-derived metrics must be computed before sampling, or from metrics the app produces itself.

## Check your work

- `shop_items_sold_total{deployment_environment_name="lab"}` returns data that arrived over OTLP.
- The `debug` exporter prints far fewer checkout traces than there were checkouts, and failed `reserve_stock` spans are among them.

## Clean up

Keep everything: the next lab sends these sampled traces to Grafana Tempo. When you stop for the day, run `docker compose down` and stop the Codespace.
