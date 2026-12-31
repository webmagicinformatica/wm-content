# Lab: Add manual spans, attributes and metrics with the SDK

**Goal**: add what zero-code instrumentation can't know: a `reserve_stock` span with the item as an attribute, an event, a recorded exception and an error status when stock runs out, and an OpenTelemetry counter of items sold. Then find all of it in the Collector's output.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the zero-code lab: both services start with `opentelemetry-instrument` and send spans to the `otel-collector` service.

## Step 1: Add a span and a metric to the code

Your code uses only the OpenTelemetry **API** (`from opentelemetry import trace, metrics`). `opentelemetry-instrument` has already configured the **SDK** behind it, so your spans and metrics go to the same exporter as the automatic ones.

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


@app.get("/checkout")
def checkout():
    item = random.choice(["book", "mug", "shirt"])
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

- `tracer = trace.get_tracer("shop.app")` and `meter = metrics.get_meter("shop.app")` get a tracer and a meter named after your code (the instrumentation scope).
- In `reserve()`, `with tracer.start_as_current_span("reserve_stock") as span:` starts a span that becomes a **child** of the current span, the Flask `GET /reserve` server span, automatically through context. It ends when the `with` block ends.
- `span.set_attribute("shop.item", item)` adds the business detail that makes the span searchable later. Your own attributes get your own prefix (`shop.`), never a semantic convention name with a different meaning.
- `span.add_event("stock checked")` records a timestamped moment inside the span.
- When the reservation fails, `span.record_exception(error)` adds an `exception` event with the type and message, and `span.set_status(Status(StatusCode.ERROR, "out of stock"))` marks the span as failed. Without a status, an unhandled-looking failure would show as `Unset`.
- `meter.create_counter("shop.items.sold", unit="{item}", ...)` creates an OpenTelemetry counter; `ITEMS_SOLD.add(1, {"shop.item": item})` counts an item sold, with an attribute. It counts the same thing as the Prometheus counter `shop_orders_total`, under a different name so the two don't collide when both reach Prometheus later. Attributes on metrics are dimensions, like Prometheus labels, so keep their values few.

## Step 2: Export metrics too

Replace the whole of `otel/collector.yaml` with this version, which adds a `metrics` pipeline:

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

exporters:
  debug:
    verbosity: detailed

service:
  pipelines:
    traces:
      receivers: [otlp]
      exporters: [debug]
    metrics:
      receivers: [otlp]
      exporters: [debug]
```

Replace the whole of `compose.yaml` with this version. In both app services, `OTEL_METRICS_EXPORTER` is now `otlp`, and `OTEL_METRIC_EXPORT_INTERVAL` exports every 10 seconds (in milliseconds; the default is 60 seconds):

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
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

Rebuild and restart:

```bash
docker compose up -d --build
docker compose restart otel-collector
```

## Step 3: Find your span in the Collector's output

Wait 20 seconds. Find a `reserve_stock` span:

```bash
docker compose logs otel-collector --no-log-prefix --since 20s | grep -B3 -A9 'Name           : reserve_stock' | head -n 13
```

You see `Kind : Internal` (it is work inside the service, not a network call), its `Trace ID`, its own `ID` and a `Parent ID`, which is the id of the `GET /reserve` server span.

Now find a failed one:

```bash
docker compose logs otel-collector --no-log-prefix --since 60s | grep -B9 -A22 'Status message : out of stock' | head -n 32
```

Searching for the status message picks the `reserve_stock` span itself: the Flask and `requests` spans of a failed request are marked as errors too, but without that message. The output shows the span name `reserve_stock`, `Status code    : Error`, `Status message : out of stock`, the attribute `shop.item`, and two events: `stock checked` and `exception`, with `exception.type: Str(RuntimeError)` and `exception.message`. Failures happen about 1 request in 50, so if nothing shows yet, wait a minute and run it again.

## Step 4: Find your metric

```bash
docker compose logs otel-collector --no-log-prefix --since 20s | grep -A12 'Name: shop.items.sold' | head -n 14
```

You see `DataType: Sum`, `IsMonotonic: true` (a counter only goes up), `AggregationTemporality: Cumulative` (each value is the total since the start, which is what Prometheus expects) and one data point per `shop.item` value. The data point may also carry an **exemplar**: a trace id from a request that added to it. Exemplars link metrics to traces, which you use later in Grafana.

List every metric the Collector received:

```bash
docker compose logs otel-collector --no-log-prefix --since 20s | grep -E '^ +-> Name: ' | sort | uniq -c
```

Besides `shop.items.sold`, the instrumentations produce `http.server.request.duration`, `http.server.active_requests` and `http.client.request.duration`, named by the semantic conventions. (The list also contains the event names `stock checked` and `exception`, because the same `-> Name:` pattern appears in span events.)

## Check your work

- The Collector's output shows a `reserve_stock` span as a child of the `GET /reserve` span, with the `shop.item` attribute and the `stock checked` event.
- A failed `reserve_stock` span has `Status code : Error` and an `exception` event.
- The `shop.items.sold` metric arrives with a `shop.item` attribute.

## Clean up

Keep everything for the Collector labs. When you stop for the day, run `docker compose down` and stop the Codespace.
