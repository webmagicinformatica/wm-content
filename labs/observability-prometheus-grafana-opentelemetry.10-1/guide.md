# Lab: Send traces to Grafana Tempo and query them with TraceQL

**Goal**: run Grafana Tempo, send the Collector's sampled traces to it, open a checkout's waterfall across the shop and inventory services in Grafana, and write TraceQL queries for errors, slow spans, a parent-child relationship and a p95 latency chart.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, half in the terminal and half in Grafana. About 35 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the tail sampling lab. Traces reach the Collector and are sampled there; now they get somewhere to live.

## Step 1: Configure Tempo in monolithic mode

Tempo can run every component in one process (monolithic mode, the default target `all`), which is right for a lab or a small setup. Larger setups split it into microservices with a Kafka-compatible queue between the write and read paths.

```bash
mkdir -p tempo
```

Create `tempo/tempo.yaml`:

```yaml
server:
  http_listen_port: 3200

distributor:
  receivers:
    otlp:
      protocols:
        grpc:
          endpoint: 0.0.0.0:4317
        http:
          endpoint: 0.0.0.0:4318

storage:
  trace:
    backend: local
    local:
      path: /var/tempo/blocks
    wal:
      path: /var/tempo/wal
```

- `server.http_listen_port: 3200` is Tempo's HTTP API, which Grafana queries.
- `distributor.receivers` accepts OTLP over gRPC and HTTP, the same receiver settings as in the Collector.
- `storage.trace.backend: local` keeps trace blocks on the container's disk. In production this would be object storage (`s3`, `gcs` or `azure`); Tempo needs no other database.

## Step 2: Add Tempo to the stack and send it the traces

Replace the whole of `compose.yaml` with this version, which adds the `tempo` service:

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
  tempo:
    image: grafana/tempo:3.1.2
    command: ["-config.file=/etc/tempo.yaml"]
    volumes:
      - ./tempo/tempo.yaml:/etc/tempo.yaml:ro
    ports:
      - "3200:3200"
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

Replace the whole of `otel/collector.yaml` with this version. It adds an `otlp_grpc/tempo` exporter (OTLP over gRPC to `tempo:4317`; `tls.insecure` because the lab network has no certificates; batching in its sending queue) and uses it in the traces pipeline instead of `debug`:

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

  otlp_grpc/tempo:
    endpoint: tempo:4317
    tls:
      insecure: true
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
      exporters: [otlp_grpc/tempo]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter, transform/environment]
      exporters: [otlp_http/prometheus]
```

The traces pipeline now ends at `otlp_grpc/tempo` instead of `debug`. The `debug` exporter stays defined for quick troubleshooting, without its `sending_queue` block: nothing sends to it, so it has nothing to batch.

Add Tempo as a Grafana data source. Replace the whole of `grafana/provisioning/datasources/datasources.yaml` with:

```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    uid: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    jsonData:
      timeInterval: 5s

  - name: Tempo
    type: tempo
    uid: tempo
    access: proxy
    url: http://tempo:3200
```

Start Tempo, then restart the Collector and Grafana so they read their new files (Grafana reads provisioning only at start-up):

```bash
docker compose run --rm otel-collector validate --config=/etc/otelcol-contrib/config.yaml
docker compose up -d tempo
docker compose restart otel-collector grafana
curl -s localhost:3200/ready; echo
```

`/ready` answers `ready` once Tempo has started (repeat it after a few seconds if it says otherwise). Tempo warns in its log that the metrics-generator is not configured: that is expected, because this lab doesn't use it.

## Step 3: Find a checkout trace in Grafana

Wait a minute for traces to arrive, then:

1. Open Grafana (port 3000), select **Explore**, and choose the **Tempo** data source at the top.
2. Select the **Search** query type. Set **Service Name** to `shop` and **Span Name** to `GET /checkout`, then select **Run query**. A table lists traces with their start time, service, name and duration.
3. Select a **Trace ID**. The trace view opens beside the table: a waterfall with `GET /checkout` (shop) at the top, the `GET` client span under it, `GET /reserve` (inventory) under that, and your `reserve_stock` span at the bottom.
4. Select the `reserve_stock` span. Its details show the attribute `shop.item`, the resource attributes (`service.name`, `deployment.environment.name`) and the event `stock checked`.

Every span is a bar on a shared time axis: the gap between the client span and the inventory's server span is network time, and the longest bar shows where the request spent its time.

## Step 4: Query with TraceQL

Switch the query type to **TraceQL** and run each query. TraceQL selects **spans** with conditions in braces; the results are the traces that contain them.

1. Every shop trace with an error:

```traceql
{ resource.service.name = "shop" && status = error }
```

`resource.` reads a resource attribute; `status` is an intrinsic (a field every span has, like `name`, `kind` and `duration`). Because the Collector keeps every error trace, these are all there.

2. Every span slower than half a second:

```traceql
{ duration > 500ms }
```

3. Reservations of mugs only, using your own span attribute:

```traceql
{ name = "reserve_stock" && span.shop.item = "mug" }
```

4. A structural query: shop spans that have a `reserve_stock` span somewhere below them in the same trace (`>>` means descendant):

```traceql
{ resource.service.name = "shop" } >> { name = "reserve_stock" && status = error }
```

It finds checkouts whose stock reservation failed, which is a different question from "any error": it ignores checkouts that failed in the shop itself.

The same queries work from the terminal through Tempo's API:

```bash
curl -s -G localhost:3200/api/search --data-urlencode 'q={ duration > 500ms }' --data-urlencode limit=3 | jq -c '.traces[] | [.rootServiceName, .rootTraceName, .durationMs]'
```

## Step 5: Draw a TraceQL metrics chart

TraceQL metrics turn spans into time series, without any Prometheus metric.

1. In Explore with Tempo, choose the **TraceQL** query type. There is no separate switch for metrics: a query that ends in a metrics function such as `rate()` is drawn as a graph instead of a trace table, and **Metrics Options** under the editor sets the step and **Range** or **Instant**.
2. Enter:

```traceql
{ } | quantile_over_time(duration, .95) by (resource.service.name)
```

3. Run it: a chart with one line per service, the 95th percentile duration of their spans over time.

Remember that these traces are **sampled**: Tempo keeps every error and slow trace but only 10% of the rest, so this p95 is higher than the real one. For latency targets, use the metrics the app produces; use TraceQL metrics to slice by attributes you don't have as metric labels, such as `span.shop.item`:

```traceql
{ name = "reserve_stock" } | rate() by (span.shop.item)
```

Grafana 13 also offers **Drilldown > Traces**, which builds such charts and breakdowns without writing queries.

## Check your work

- Grafana shows shop traces from Tempo, and you opened one waterfall that spans both services.
- Your TraceQL queries return error traces, spans over 500 ms and failed reservations under a shop span.
- The TraceQL metrics query draws a p95 line per service.

## Clean up

Keep Tempo and the new configuration for the correlation lab. Traces are stored inside the Tempo container, so `docker compose down` removes them, which is fine for a lab. When you stop for the day, run `docker compose down` and stop the Codespace.
