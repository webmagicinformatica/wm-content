# Lab: Profile the shop continuously with Grafana Pyroscope

**Goal**: run Grafana Pyroscope, send CPU profiles from the shop and inventory with the Pyroscope Python SDK, then switch on a wasteful code path and find it in a flame graph by comparing the time before and after the change.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, half in the terminal and half in Grafana. About 25 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the correlation lab. Traces tell you which service and span are slow; a profile tells you which function inside them uses the CPU.

## Step 1: Add the Pyroscope SDK and a wasteful code path to the app

Replace the whole of `app/requirements.txt` with this version, which adds the Pyroscope SDK:

```text
flask==3.1.3
requests==2.34.2
prometheus-client==0.27.0
opentelemetry-distro==0.67b2
opentelemetry-exporter-otlp==1.46.2
pyroscope-io==2.0.1
```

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

What changed:

- `pyroscope.configure` starts a sampling profiler inside the process. Many times a second it records the stack of every thread, and every 10 seconds it uploads the result to Pyroscope. `application_name` becomes the `service_name` label, so the shop and inventory show up separately, and `tags` adds labels of your own.
- `apply_discounts` is a deliberately wasteful loop, called from `/checkout` only when the `CPU_HEAVY` environment variable is `true`. It stands in for the kind of change that slips into a release: correct results, but far more CPU than needed.

## Step 2: Add Pyroscope to the stack

Replace the whole of `compose.yaml` with this version, which adds the `pyroscope` service:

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

Pyroscope runs as one process here, with profiles stored on the container's disk, and serves its API and a basic UI on port 4040.

Replace the whole of `grafana/provisioning/datasources/datasources.yaml` with this version, which adds a Pyroscope data source:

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
```

Build the new image, start everything and restart Grafana:

```bash
docker compose up -d --build
docker compose restart grafana
```

Pyroscope takes about a minute before it reports ready. Check, then list the services it has profiles for:

```bash
curl -s localhost:4040/ready
curl -s -X POST localhost:4040/querier.v1.QuerierService/LabelValues \
  -H 'content-type: application/json' -d '{"name":"service_name"}'
```

The first command prints `ready` (if it says a component is still waiting, run it again after a few seconds). The second lists `inventory`, `shop` and `pyroscope`, which profiles itself.

## Step 3: Read the shop's normal flame graph

Let the stack run for three minutes so there is a baseline, and write down the time.

1. In Grafana, open **Explore** and choose **Pyroscope**.
2. Choose the profile type **process_cpu** > **cpu**, and enter the label selector `{service_name="shop"}`.
3. Set the time range to **Last 5 minutes** and run the query.

You see a table of functions on the left and a flame graph on the right. In Grafana the whole program is the bar at the top, and each row below is a function called by the one above it. The **width** of a bar is the share of CPU time spent in that function and everything it calls; the order from left to right means nothing.

The shop does little work for itself: the bars spread across Flask's request handling, the `requests` library calling inventory, and the OpenTelemetry exporters. No single function of the app's own is wide.

## Step 4: Switch on the wasteful path

1. In `compose.yaml`, add `CPU_HEAVY: "true"` to the shop's environment, under `ROLE: shop`.
2. Recreate the shop:

```bash
docker compose up -d shop
```

3. Wait three minutes, then run the same query in Explore for **Last 2 minutes**.

A new wide bar appears under `Flask.dispatch_request`: `apply_discounts`. In the table, sort by **Self**: `apply_discounts` is at the top with most of the shop's CPU time. Self time is the time spent in the function's own code, not in what it calls, so a function with a high self time is where the work actually happens.

Type `apply_discounts` in the search box above the table to highlight it in the flame graph.

## Step 5: Compare with the time before the change

1. Select **Split** at the top of Explore. A second pane opens with the same query.
2. In the left pane, set the time range to a few minutes before you switched on `CPU_HEAVY` (use the time you wrote down). Keep the right pane on the last two minutes.
3. Run both queries.

The left flame graph has no `apply_discounts`; the right one is dominated by it. That comparison is how you prove a change made things worse: same service, same load, different time range.

Grafana's **Drilldown** > **Profiles** app offers a diff view that colours what grew and what shrank between two ranges. It is installed from the internet when Grafana starts, so it appears in a Codespace but may be missing on a network without internet access. Explore is enough for this lab.

## Check your work

- Pyroscope lists profiles for `shop` and `inventory`.
- With `CPU_HEAVY` on, the shop's flame graph shows `apply_discounts` as a wide bar, at the top of the table sorted by **Self**.
- In split view, the range before the change has no `apply_discounts`.

## Clean up

Remove the `CPU_HEAVY: "true"` line from `compose.yaml` and run `docker compose up -d shop`. Keep Pyroscope and the SDK for the later labs. When you stop for the day, run `docker compose down` and stop the Codespace.
