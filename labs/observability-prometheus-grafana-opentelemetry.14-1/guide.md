# Lab: Find and drop expensive series, then remote write to Grafana Mimir

**Goal**: make the shop leak series on purpose, find the expensive metric with Prometheus's own tools, stop it at scrape time with `metric_relabel_configs`, then add Grafana Mimir as long-term storage with remote write and query the shop's metrics from it in Grafana.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, mostly in the terminal and the Prometheus UI. About 40 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the profiling lab. Every series Prometheus keeps costs memory and disk, and in a hosted service it costs money. The most common cause of a cost explosion is a label whose values never stop growing.

## Step 1: Add a label that grows without limit

Replace the whole of `app/app.py` with this version:

```python
"""A tiny two-service shop for observability labs.

ROLE=shop serves / and /checkout and calls the inventory service.
ROLE=inventory serves /reserve. Both expose /metrics and write JSON logs.
"""
import json
import logging
import os
import random
import time
import uuid

import pyroscope
import requests
from flask import Flask, g, jsonify, request
from opentelemetry import metrics, trace
from opentelemetry.trace import Status, StatusCode
from prometheus_client import Counter, Gauge, Histogram, make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware

ROLE = os.getenv("ROLE", "shop")
INVENTORY_URL = os.getenv("INVENTORY_URL", "http://inventory:8080")
ERROR_RATE = float(os.getenv("ERROR_RATE", "0.02"))
SLOW_RATE = float(os.getenv("SLOW_RATE", "0.05"))
CPU_HEAVY = os.getenv("CPU_HEAVY", "false") == "true"
DEBUG_LABELS = os.getenv("DEBUG_LABELS", "false") == "true"

pyroscope.configure(
    application_name=ROLE,
    server_address=os.getenv("PYROSCOPE_URL", "http://pyroscope:4040"),
    tags={"env": "lab"},
)

REQUESTS = Counter("shop_requests_total", "HTTP requests handled", ["service", "route", "code"])
LATENCY = Histogram(
    "shop_request_duration_seconds", "HTTP request duration in seconds", ["service", "route"],
    buckets=(0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5),
)
ORDERS = Counter("shop_orders", "Orders created", ["item"])
INFLIGHT = Gauge("shop_inflight_requests", "Requests being handled right now", ["service"])
# A mistake on purpose: a label with a new value for every request.
REQUESTS_BY_ID = Counter("shop_requests_by_id", "Requests by request id (debug)", ["service", "request_id"])

tracer = trace.get_tracer("shop.app")
meter = metrics.get_meter("shop.app")
ITEMS_SOLD = meter.create_counter("shop.items.sold", unit="{item}", description="Items sold")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {"ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"), "level": record.levelname,
                 "service": ROLE, "msg": record.getMessage()}
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
log = logging.getLogger("shop")
log.addHandler(handler)
log.setLevel(logging.INFO)
logging.getLogger("werkzeug").setLevel(logging.WARNING)

app = Flask(__name__)


@app.before_request
def start_timer():
    g.start = time.perf_counter()
    INFLIGHT.labels(ROLE).inc()


@app.teardown_request
def request_done(exc):
    INFLIGHT.labels(ROLE).dec()


@app.after_request
def record(response):
    route = request.url_rule.rule if request.url_rule else "unknown"
    elapsed = time.perf_counter() - g.start
    REQUESTS.labels(ROLE, route, str(response.status_code)).inc()
    LATENCY.labels(ROLE, route).observe(elapsed)
    if DEBUG_LABELS:
        REQUESTS_BY_ID.labels(ROLE, uuid.uuid4().hex[:12]).inc()
    level = logging.ERROR if response.status_code >= 500 else logging.INFO
    log.log(level, "request handled", extra={"fields": {
        "route": route, "status": response.status_code, "duration_ms": round(elapsed * 1000, 1)}})
    return response


def maybe_slow_or_fail():
    if random.random() < SLOW_RATE:
        time.sleep(random.uniform(0.5, 1.5))
    else:
        time.sleep(random.uniform(0.01, 0.08))
    return random.random() < ERROR_RATE


@app.get("/")
def home():
    return jsonify(service=ROLE, status="ok")


def apply_discounts(item):
    """A deliberately wasteful price calculation, used when CPU_HEAVY is on."""
    total = 0
    for i in range(400_000):
        total += (i * len(item)) % 7
    return total


@app.get("/checkout")
def checkout():
    item = random.choice(["book", "mug", "shirt"])
    if CPU_HEAVY:
        apply_discounts(item)
    try:
        r = requests.get(f"{INVENTORY_URL}/reserve", params={"item": item}, timeout=3)
    except requests.RequestException as exc:
        log.error("inventory unreachable", extra={"fields": {"error": str(exc)}})
        return jsonify(error="inventory unreachable"), 503
    if r.status_code != 200 or maybe_slow_or_fail():
        return jsonify(error="checkout failed", item=item), 500
    ORDERS.labels(item).inc()
    ITEMS_SOLD.add(1, {"shop.item": item})
    return jsonify(order="created", item=item)


@app.get("/reserve")
def reserve():
    item = request.args.get("item", "unknown")
    with tracer.start_as_current_span("reserve_stock") as span:
        span.set_attribute("shop.item", item)
        span.add_event("stock checked")
        if maybe_slow_or_fail():
            error = RuntimeError(f"no stock left for {item}")
            span.record_exception(error)
            span.set_status(Status(StatusCode.ERROR, "out of stock"))
            return jsonify(error="out of stock"), 500
    return jsonify(reserved=item)


app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
```

The new `shop_requests_by_id` counter has a `request_id` label with a new random value for every request. It is only recorded when `DEBUG_LABELS` is `true`. This is the kind of metric someone adds while debugging and forgets: every request creates a series that is used once and never again.

Replace the whole of `compose.yaml` with this version, which turns on `DEBUG_LABELS` for the shop:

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
  pyroscope:
    image: grafana/pyroscope:2.5.1
    ports:
      - "4040:4040"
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
      DEBUG_LABELS: "true"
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

Rebuild and start:

```bash
docker compose up -d --build
```

## Step 2: Find the expensive metric

Let it run for three minutes. Then open Prometheus on port **9090** and look from three angles.

1. Total series in memory. In **Query**, run:

```promql
prometheus_tsdb_head_series
```

Switch to the **Graph** tab: the line climbs steadily instead of staying flat.

2. Series per metric name. Run:

```promql
topk(10, count by (__name__) ({__name__=~".+"}))
```

`shop_requests_by_id_total` and `shop_requests_by_id_created` are near the top and growing each time you run the query. The Prometheus client exposes a `_created` series next to every counter, so the mistake costs twice. You also see `http_server_request_duration_seconds_bucket` high in the list: a histogram has one series per bucket for every label combination, which is expected but worth knowing.

3. The built-in report. Open **Status** > **TSDB status**. The table **Top 10 series count by metric names** shows the same metrics, and **Top 10 label names with value count** lists `request_id` at or near the top (only `__name__`, which holds the metric names, may be above it), with hundreds of values where most labels have a handful.

Finally, find which label is the problem:

```promql
count by (service) (shop_requests_by_id_total)
```

One service, hundreds of series, all different only in `request_id`. That label is the cause.

## Step 3: Drop it at scrape time, then fix the code

The real fix is to remove the label from the code. While that change is on its way, you can stop the damage in Prometheus.

Replace the whole of `prometheus/prometheus.yml` with this version. The `shop` job gets a `metric_relabel_configs` block:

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
    metric_relabel_configs:
      - source_labels: [__name__]
        regex: "shop_requests_by_id_.*"
        action: drop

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

- `metric_relabel_configs` runs after each scrape, on every sample, before anything is stored. `relabel_configs`, which you used earlier, runs before the scrape on the target.
- `action: drop` with `regex: "shop_requests_by_id_.*"` throws away both series of the metric.

Dropping only the `request_id` label with `labeldrop` would be wrong here: the remaining labels would be the same for every sample, and Prometheus would reject them as duplicates. `labeldrop` is safe only when the other labels still tell the series apart.

Check the file and reload Prometheus:

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -s -X POST localhost:9090/-/reload
```

After a minute, see how much each scrape now throws away:

```promql
scrape_samples_scraped{job="shop"} - scrape_samples_post_metric_relabeling{job="shop"}
```

The shop target drops hundreds of samples per scrape, and the number keeps rising, because the app is still producing them. `count(shop_requests_by_id_total)` returns nothing a few minutes later, once the old series go stale.

Now fix it where it starts. Remove the `DEBUG_LABELS: "true"` line from `compose.yaml` and recreate the shop:

```bash
docker compose up -d shop
```

The new shop process doesn't record the metric at all, so the dropped count falls to zero. A request id belongs in a log line or a trace attribute, where each value costs one entry instead of one series.

## Step 4: Add Grafana Mimir and remote write

One Prometheus keeps local data for a limited time and only knows its own targets. Grafana Mimir stores metrics from many Prometheus servers on object storage for as long as you want, and answers PromQL. Here it runs as one process with local disk, the same way Loki and Tempo do in this stack.

```bash
mkdir -p mimir
```

Create `mimir/mimir.yaml`:

```yaml
multitenancy_enabled: false

server:
  http_listen_port: 9009
  log_level: warn

common:
  storage:
    backend: filesystem
    filesystem:
      dir: /data/mimir

blocks_storage:
  storage_prefix: blocks
  tsdb:
    dir: /data/ingester

ingester:
  ring:
    replication_factor: 1

store_gateway:
  sharding_ring:
    replication_factor: 1
```

- `multitenancy_enabled: false` uses one tenant, so Prometheus needs no tenant header.
- `common.storage` keeps blocks on the container's disk instead of object storage.
- The replication factors of 1 suit a single process; a production cluster uses 3.

Replace the whole of `compose.yaml` with this version, which adds the `mimir` service (and no longer has `DEBUG_LABELS`):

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
  mimir:
    image: grafana/mimir:3.2.7
    command: ["-config.file=/etc/mimir.yaml", "-target=all"]
    volumes:
      - ./mimir/mimir.yaml:/etc/mimir.yaml:ro
    ports:
      - "9009:9009"
  pyroscope:
    image: grafana/pyroscope:2.5.1
    ports:
      - "4040:4040"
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

Replace the whole of `prometheus/prometheus.yml` with this version, which adds a `remote_write` block:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

otlp:
  promote_resource_attributes:
    - deployment.environment.name

remote_write:
  - url: http://mimir:9009/api/v1/push
    write_relabel_configs:
      - source_labels: [job]
        regex: shop
        action: keep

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
    metric_relabel_configs:
      - source_labels: [__name__]
        regex: "shop_requests_by_id_.*"
        action: drop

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

`write_relabel_configs` filters what leaves Prometheus: here only the `shop` job's series. Sending only what you need to keep for months is the cheapest cost control there is. It also avoids a real error in this stack: the Collector's own metrics have label names with dots, such as `server.address`. Prometheus 3 accepts those, but Mimir validates names with the older rules by default and would reject the whole batch with `err-mimir-label-invalid`.

Replace the whole of `grafana/provisioning/datasources/datasources.yaml` with this version, which adds Mimir as a Prometheus-type data source (Mimir serves the Prometheus API under `/prometheus`):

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

  - name: Pyroscope
    type: grafana-pyroscope-datasource
    uid: pyroscope
    access: proxy
    url: http://pyroscope:4040

  - name: Mimir
    type: prometheus
    uid: mimir
    access: proxy
    url: http://mimir:9009/prometheus
    jsonData:
      timeInterval: 15s
```

Start Mimir, reload Prometheus and restart Grafana:

```bash
docker compose up -d
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -s -X POST localhost:9090/-/reload
docker compose restart grafana
```

Mimir takes about 30 seconds to report ready. Check it with `curl -s localhost:9009/ready`, which prints `ready`.

## Step 5: Query the shop from Mimir

1. In Prometheus, check that remote write is working. Both queries should return a value; the first should be above zero and the second zero:

```promql
rate(prometheus_remote_storage_samples_total[1m])
```

```promql
rate(prometheus_remote_storage_samples_failed_total[1m])
```

2. In Grafana, open **Explore**, choose the **Mimir** data source and run:

```promql
sum by (service) (rate(shop_requests_total[1m]))
```

You see one line per service, the same as from Prometheus. Try `up`: only the shop and inventory targets appear, because the write filter kept only the `shop` job.

3. From the terminal, the same query goes straight to Mimir's API:

```bash
curl -s localhost:9009/prometheus/api/v1/query \
  --data-urlencode 'query=sum by (service) (rate(shop_requests_total[1m]))' | jq '.data.result'
```

In a real setup, several Prometheus servers or Collectors write to one Mimir, and Grafana's dashboards point at Mimir for history across all of them, while each Prometheus keeps a short local window.

## Check your work

- You found `shop_requests_by_id` with `topk` and the TSDB status page, and named `request_id` as the cause.
- `scrape_samples_scraped - scrape_samples_post_metric_relabeling` showed samples being dropped, and fell to zero after the code fix.
- Grafana's Mimir data source returns the shop's request rate, and `prometheus_remote_storage_samples_failed_total` is not growing.

## Clean up

Make sure the `DEBUG_LABELS` line is gone from `compose.yaml`. Keep Mimir and remote write for the later labs. When you stop for the day, run `docker compose down` and stop the Codespace.
