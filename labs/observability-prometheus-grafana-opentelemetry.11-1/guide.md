# Lab: Ship the shop's logs to Loki with Grafana Alloy and query them with LogQL

**Goal**: run Grafana Loki and Grafana Alloy next to the shop, collect the shop's and inventory's container logs with a `service_name` label, and query them in Grafana with LogQL: filters, the `json` parser, field comparisons and an error rate chart.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, half in the terminal and half in Grafana. About 40 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the Tempo lab. The shop and inventory already write one JSON object per log line to standard output, so Docker keeps their logs; now they get a store you can search.

## Step 1: Configure Loki in monolithic mode

Like Tempo, Loki can run every component in one process, which suits a lab. It indexes only the labels of each log stream and stores the lines themselves in compressed chunks.

```bash
mkdir -p loki alloy
```

Create `loki/loki.yaml`:

```yaml
auth_enabled: false

server:
  http_listen_port: 3100

common:
  instance_addr: 127.0.0.1
  path_prefix: /loki
  replication_factor: 1
  ring:
    kvstore:
      store: inmemory
  storage:
    filesystem:
      chunks_directory: /loki/chunks
      rules_directory: /loki/rules

schema_config:
  configs:
    - from: "2024-01-01"
      store: tsdb
      object_store: filesystem
      schema: v13
      index:
        prefix: index_
        period: 24h

limits_config:
  allow_structured_metadata: true
  retention_period: 168h

compactor:
  working_directory: /loki/compactor
  retention_enabled: true
  delete_request_store: filesystem
```

- `auth_enabled: false` runs Loki with a single tenant, so clients need no tenant header.
- `common.storage.filesystem` keeps chunks and the index on the container's disk. In production this would be object storage.
- `schema_config` uses the `tsdb` index and schema `v13`, the current defaults. The date only marks when this schema starts.
- `allow_structured_metadata: true` lets Loki keep extra per-line fields that are not labels, such as trace ids. You will use it in the correlation lab.
- `retention_period: 168h` keeps logs for seven days. The limit alone deletes nothing: the `compactor` block with `retention_enabled: true` is what removes old chunks, and `delete_request_store` tells it where to keep delete requests.

## Step 2: Tell Alloy which logs to collect

Grafana Alloy is Grafana's distribution of the OpenTelemetry Collector with its own configuration language. It replaced Promtail, which reached end of life in March 2026. An Alloy configuration is a set of components, each with a type and a name, wired together by referring to each other's exports.

Create `alloy/config.alloy`:

```alloy
// Find the containers Docker is running.
discovery.docker "containers" {
  host = "unix:///var/run/docker.sock"
}

// Keep only the shop and inventory containers, and label them by Compose service.
discovery.relabel "apps" {
  targets = discovery.docker.containers.targets

  rule {
    source_labels = ["__meta_docker_container_label_com_docker_compose_service"]
    regex         = "shop|inventory"
    action        = "keep"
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

Read it top to bottom as a pipeline:

- `discovery.docker` asks the Docker API for running containers. Each target carries `__meta_docker_*` labels, including the Compose service name.
- `discovery.relabel` keeps only the `shop` and `inventory` containers and copies the Compose service name into a `service_name` label. Labels that start with `__` are dropped after relabeling, so only `service_name` reaches Loki.
- `loki.source.docker` reads those containers' logs from the Docker API and forwards them.
- `loki.write` pushes the lines to Loki's push API.

Keep labels few and stable. `service_name` has two values here; a label for the request route or the user id would create one stream per value and make Loki slow and expensive. Values like those belong in the log line, where LogQL can still parse them.

## Step 3: Add Loki and Alloy to the stack

Replace the whole of `compose.yaml` with this version, which adds the `loki` and `alloy` services:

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

Alloy mounts the Docker socket read-only so it can discover containers and read their logs, and serves its web UI on port 12345.

Replace the whole of `grafana/provisioning/datasources/datasources.yaml` with this version, which adds a Loki data source:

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

  - name: Loki
    type: loki
    uid: loki
    access: proxy
    url: http://loki:3100
```

Start the new services and restart Grafana so it reads the new data source:

```bash
docker compose up -d
docker compose restart grafana
```

Loki needs about 15 seconds after start-up before it accepts data. Check that it is ready and that the labels arrived:

```bash
curl -s localhost:3100/ready
curl -s localhost:3100/loki/api/v1/label/service_name/values
```

The first command prints `ready` (if it says the ingester is not ready yet, wait a few seconds and run it again). The second lists `inventory` and `shop`.

## Step 4: Look at Alloy's components

Open port **12345** (in a Codespace, from the **Ports** tab; on your computer, http://localhost:12345). The Alloy UI lists the four components from your configuration, each marked healthy.

1. Click `discovery.relabel.apps` and look at its **Exports**: two targets, one for each container, with the `service_name` label.
2. Click **Graph** to see the pipeline drawn as boxes and arrows, from discovery to `loki.write.local`.

When logs don't arrive, this page is the first place to look: a component in error shows the reason here.

## Step 5: Query the shop's logs with LogQL

In Grafana, open **Explore**, choose the **Loki** data source and switch the query editor to **Code**. Run each query and read the result.

All lines from the shop service (a stream selector, the only required part of a query):

```logql
{service_name="shop"}
```

Lines that contain `ERROR` (a line filter, a fast text search over the selected streams):

```logql
{service_name="shop"} |= "ERROR"
```

Parse each line as JSON so its fields become labels for this query, and keep failed requests from both services:

```logql
{service_name=~"shop|inventory"} | json | status >= 500
```

Slow requests, rewritten as short readable lines with `line_format`:

```logql
{service_name="shop"} | json | duration_ms > 500 | line_format "{{.route}} took {{.duration_ms}} ms"
```

Line filters run on raw text before parsing; label filters such as `status >= 500` run on fields after `json`. Put a line filter first when you can, because it cuts the lines the parser has to read.

Expand one log line: Grafana shows its labels and parsed fields. You will also see `detected_level`, which Loki fills in from the `level` field it found in the line.

## Step 6: Chart error lines per minute by service

LogQL can turn logs into numbers. Run this query and switch the result to the time series view:

```logql
sum by (service_name) (count_over_time({service_name=~"shop|inventory"} | json | status >= 500 [1m]))
```

`count_over_time` counts the matching lines in each one-minute window, and `sum by (service_name)` gives one line per service. Raise the error rate to see the chart move:

1. In `compose.yaml`, add `ERROR_RATE: "0.3"` to the shop's environment, under `ROLE: shop`.
2. Recreate the shop:

```bash
docker compose up -d shop
```

3. Wait two minutes and run the query again: the shop's line climbs.
4. Remove the `ERROR_RATE: "0.3"` line from `compose.yaml` and recreate the shop with the same command.

You already have an error ratio from Prometheus, which is cheaper to keep and alert on. A log-based metric is useful when the number you need exists only in the logs, for example a count of a specific error message.

## Check your work

- `curl -s localhost:3100/loki/api/v1/label/service_name/values` lists `inventory` and `shop`.
- The Alloy UI shows four healthy components.
- In Grafana Explore, your LogQL queries return the shop's error lines, failed requests over 500 and slow requests.
- The error count query draws one line per service.

## Clean up

Keep Loki, Alloy and the new configuration for the correlation lab. Logs are stored inside the Loki container, so `docker compose down` removes them, which is fine for a lab. When you stop for the day, run `docker compose down` and stop the Codespace.
