# Lab: From a latency spike to the trace and its logs in Grafana

**Goal**: connect the three signals so that one click leads to the next: store exemplars in Prometheus, send the app's logs with their trace ids to Loki over OTLP, and configure the Grafana links from a latency chart to a trace, from the trace to its logs, and from a log line back to the trace.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, mostly in Grafana. About 40 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the Loki lab: Prometheus, Tempo and Loki are running, and Grafana has a data source for each. Each store works on its own; in this lab you link them.

## Step 1: Store exemplars in Prometheus

An exemplar is one sample's trace id, stored next to a metric. The OpenTelemetry SDK already attaches the current trace id to histogram and counter measurements made during a sampled span, and the Collector passes exemplars on over OTLP. Prometheus drops them unless you turn on exemplar storage, an in-memory buffer kept apart from the time series.

You will add `--enable-feature=exemplar-storage` to Prometheus's command in Step 3.

The histogram to use is `http_server_request_duration_seconds`, which the Flask instrumentation records for every request and sends over OTLP. The `shop_request_duration_seconds` histogram from the Prometheus client carries no exemplars, because the client only adds them when your code passes a trace id and Prometheus scrapes in the OpenMetrics format.

## Step 2: Send the app's logs to Loki over OTLP

So far the shop's logs travel from Docker through Alloy. Those lines have no trace id. The OpenTelemetry logging instrumentation, which `opentelemetry-bootstrap` installed in the image, adds a handler to Python's `logging` module once logs are exported over OTLP. Each record then carries the trace id and span id of the request that wrote it.

Older guides set `OTEL_PYTHON_LOGGING_AUTO_INSTRUMENTATION_ENABLED=true` for this. Current releases no longer support that variable: setting `OTEL_LOGS_EXPORTER: otlp` is enough.

Replace the whole of `otel/collector.yaml` with this version. It adds a `logs` pipeline, a `log_statements` line to the `transform/environment` processor, and an `otlp_http/loki` exporter that sends to Loki's native OTLP endpoint (the exporter adds `/v1/logs` itself):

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
    log_statements:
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

  otlp_http/loki:
    endpoint: http://loki:3100/otlp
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
    logs:
      receivers: [otlp]
      processors: [memory_limiter, transform/environment]
      exporters: [otlp_http/loki]
```

The app's logs would now reach Loki twice, once over OTLP and once from Docker through Alloy. In production you choose one path per service: OTLP for your instrumented apps, an agent for containers that can't send OTLP. Replace the whole of `alloy/config.alloy` with this version, which skips the shop, inventory and load generator and collects every other container instead:

```alloy
// Find the containers Docker is running.
discovery.docker "containers" {
  host = "unix:///var/run/docker.sock"
}

// The shop and inventory now send their logs over OTLP, so skip them here.
// Collect every other container and label it by Compose service.
discovery.relabel "apps" {
  targets = discovery.docker.containers.targets

  rule {
    source_labels = ["__meta_docker_container_label_com_docker_compose_service"]
    regex         = "shop|inventory|loadgen"
    action        = "drop"
  }

  rule {
    source_labels = ["__meta_docker_container_label_com_docker_compose_service"]
    target_label  = "service_name"
  }
}

// Read the containers' logs.
loki.source.docker "apps" {
  host       = "unix:///var/run/docker.sock"
  targets    = discovery.relabel.apps.output
  forward_to = [loki.write.local.receiver]
}

// Send them to Loki.
loki.write "local" {
  endpoint {
    url = "http://loki:3100/loki/api/v1/push"
  }
}
```

## Step 3: Update the stack

Replace the whole of `compose.yaml` with this version. Prometheus gets `--enable-feature=exemplar-storage`, and both services set `OTEL_LOGS_EXPORTER: otlp`:

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
      - --web.enable-otlp-receiver
      - --enable-feature=exemplar-storage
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
  loki:
    image: grafana/loki:3.7.11
    command: ["-config.file=/etc/loki/loki.yaml"]
    volumes:
      - ./loki/loki.yaml:/etc/loki/loki.yaml:ro
    ports:
      - "3100:3100"
  alloy:
    image: grafana/alloy:v1.23.0
    command:
      - run
      - --server.http.listen-addr=0.0.0.0:12345
      - --storage.path=/var/lib/alloy/data
      - /etc/alloy/config.alloy
    volumes:
      - ./alloy/config.alloy:/etc/alloy/config.alloy:ro
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "12345:12345"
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
      OTEL_LOGS_EXPORTER: otlp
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
      OTEL_LOGS_EXPORTER: otlp
      OTEL_SEMCONV_STABILITY_OPT_IN: http
  loadgen:
    image: curlimages/curl:8.17.0
    entrypoint: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; curl -s -o /dev/null http://shop:8080/; sleep 0.5; done"]
```

Validate the Collector configuration, then apply everything:

```bash
docker compose run --rm otel-collector validate --config=/etc/otelcol-contrib/config.yaml
docker compose up -d
docker compose restart otel-collector alloy
```

`docker compose up -d` recreates Prometheus, the shop and inventory, whose settings changed. The restart makes the Collector and Alloy read their new files.

After a minute, check both new paths from the terminal:

```bash
curl -s -G localhost:3100/loki/api/v1/query_range \
  --data-urlencode 'query={service_name="shop"} | trace_id != ""' \
  --data-urlencode 'limit=1' | jq '.data.result[0].stream | {service_name, trace_id, span_id, fields_route}'
```

You see a log record from the shop with a `trace_id`, a `span_id` and the request's route. Loki keeps `service_name` as a label and stores the other attributes as structured metadata: searchable fields that don't create new streams. The app's `fields` dictionary arrives as `fields_route`, `fields_status` and `fields_duration_ms`.

```bash
curl -s localhost:9090/api/v1/query_exemplars \
  --data-urlencode 'query=http_server_request_duration_seconds_bucket{job="shop"}' \
  -d start=$(date -d '-5 min' +%s) -d end=$(date +%s) | jq '.data[0].exemplars[0]'
```

You see one exemplar: a `trace_id`, a `span_id`, the measured duration and a timestamp. (On macOS, `date -d` doesn't exist: run it inside the Codespace, or use `date -v-5M +%s`.)

## Step 4: Link the data sources in Grafana

Replace the whole of `grafana/provisioning/datasources/datasources.yaml` with this version:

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
      exemplarTraceIdDestinations:
        - name: trace_id
          datasourceUid: tempo
          urlDisplayLabel: View trace

  - name: Tempo
    type: tempo
    uid: tempo
    access: proxy
    url: http://tempo:3200
    jsonData:
      tracesToLogsV2:
        datasourceUid: loki
        spanStartTimeShift: -5m
        spanEndTimeShift: 5m
        tags:
          - key: service.name
            value: service_name
        customQuery: true
        query: '{$${__tags}} | trace_id="$${__trace.traceId}"'

  - name: Loki
    type: loki
    uid: loki
    access: proxy
    url: http://loki:3100
    jsonData:
      derivedFields:
        - name: TraceID
          matcherType: label
          matcherRegex: trace_id
          url: '$${__value.raw}'
          datasourceUid: tempo
          urlDisplayLabel: View trace
```

- **Prometheus, `exemplarTraceIdDestinations`**: an exemplar's `trace_id` label opens that trace in the Tempo data source.
- **Tempo, `tracesToLogsV2`**: a span gets a **Related logs** button. The query maps the span's `service.name` to Loki's `service_name` label (`${__tags}`), filters by the trace id, and searches five minutes either side of the span.
- **Loki, `derivedFields`**: `matcherType: label` reads the `trace_id` field of each line and turns it into a **View trace** link to Tempo.

Grafana treats `$NAME` and `${NAME}` in provisioning files as environment variables, so a single `$` would be replaced by an empty string. `$$` escapes it: Grafana stores `${__tags}` and fills it in when you click. If a link opens an empty query, a missing `$$` is the first thing to check.

Restart Grafana so it reads the file:

```bash
docker compose restart grafana
```

## Step 5: Follow a slow request with clicks only

1. In `compose.yaml`, add `SLOW_RATE: "0.3"` to the shop's environment, under `ROLE: shop`, and recreate it with `docker compose up -d shop`. About a third of checkouts now take between half a second and a second and a half longer.
2. Wait two minutes. In Grafana, open **Explore**, choose **Prometheus**, switch to **Code** and enter:

```promql
histogram_quantile(0.95, sum by (le) (rate(http_server_request_duration_seconds_bucket{job="shop"}[1m])))
```

3. Open **Options** under the query, turn on **Exemplars**, and run the query. The p95 line climbs, and green dots appear: each dot is one exemplar, placed at its measured duration.
4. Hover over a dot near the top of the chart and select **View trace**. Grafana opens the trace in Tempo next to the chart: a slow `GET /checkout` with the inventory call under it.
5. Select the `GET /checkout` span to open its details, then select **Related logs**. A Loki pane opens with the log line the shop wrote for this request, with its route, status and duration.
6. Expand that log line and select **View trace**: it brings you back to the same trace.

You went from a spike on a chart to one slow request, and from there to its log line, without copying an id.

Now hover over a dot near the bottom of the chart and select **View trace**. Often Tempo finds nothing. The tail sampling policy in the Collector keeps every slow or failed trace but only 10% of the rest, while the SDK attached exemplars before that decision. Exemplars for slow requests always lead to a trace, which is the case you care about in an investigation.

## Step 6: Write down what each link needs

Add a file `LINKS.md` to your `obs-lab` folder with three lines, one for each link: where it starts, where it lands, and what has to match. For example:

- Exemplar to trace: needs exemplar storage in Prometheus, a `trace_id` exemplar label, and the trace kept by sampling.
- Trace to logs: needs the same service name in both stores (`service.name` mapped to `service_name`), trace ids on the log lines, and a time range that covers the span.
- Log to trace: needs the `trace_id` field on the line and the Tempo data source uid in the derived field.

When a link comes up empty in real life, these are the things to check.

## Check your work

- The Loki query in Step 3 returns shop log records with a `trace_id`, and the Prometheus API returns exemplars.
- From an exemplar near the top of the p95 chart, you opened a trace, then its log line, then the trace again, with clicks only.
- `LINKS.md` lists the three links and what each needs.

## Clean up

Remove the `SLOW_RATE: "0.3"` line from `compose.yaml` and run `docker compose up -d shop`. Keep everything else for the next labs. When you stop for the day, run `docker compose down` and stop the Codespace.
