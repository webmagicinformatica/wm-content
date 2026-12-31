# Lab: Investigate a planted fault from alert to root cause

**Goal**: switch on a fault hidden in the app, then find its cause using only telemetry, in the order you would during an incident: the alert, the dashboard, metrics split by service and route, an example trace, the span's logs. Finish with a three-line incident summary.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, mostly in Grafana. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the SLO lab. Try not to read the fault's code below closely before you have found the cause: the point is to practise the investigation.

## Step 1: Switch on the planted fault

Replace the whole of `app/app.py` with this version:

```python
"""A tiny two-service shop for observability labs.

ROLE=shop serves / and /checkout and calls the inventory service.
ROLE=inventory serves /reserve. Both expose /metrics and write JSON logs.
"""
import hashlib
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
PLANTED_FAULT = os.getenv("PLANTED_FAULT", "false") == "true"
# The planted fault for the investigation lab. Try to find it from the telemetry before you read this.
FAULT_ITEM = sorted(["book", "mug", "shirt"], key=lambda s: hashlib.sha256(s.encode()).hexdigest())[0]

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
    fields = {"route": route, "status": response.status_code, "duration_ms": round(elapsed * 1000, 1)}
    if "item" in request.args:
        fields["item"] = request.args["item"]
    log.log(level, "request handled", extra={"fields": fields})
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
        if PLANTED_FAULT and item == FAULT_ITEM:
            time.sleep(random.uniform(3.2, 4.0))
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

Besides the hidden fault, the request log now records the `item` a request asked for, a field that turns out to be useful.

Replace the whole of `compose.yaml` with this version, which sets `PLANTED_FAULT: "true"` on the inventory service:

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
      ERROR_RATE: "0.002"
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
      PLANTED_FAULT: "true"
      ERROR_RATE: "0.002"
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

Rebuild, start, and note the time:

```bash
docker compose up -d --build
date
```

## Step 2: Start from the alert

Follow the webhook receiver in a second terminal:

```bash
docker compose logs -f webhook
```

Within about five minutes `ShopHighErrorRatio` fires for the `shop` service. Depending on the recent history of your stack, the burn-rate alerts may join it later. Read what the alert tells you:

- Which service: `shop`, the one users call.
- What: the share of failed requests is above 10%.
- What it doesn't tell you: why.

Open **Dashboards** > **Shop** > **Shop RED**. The **Error ratio** panel shows the shop's line climbing while inventory's stays at zero. The **Latency p95 (seconds)** panel shows both services slower than before. The availability and burn-rate panels from the SLO lab confirm that checkout is losing budget.

## Step 3: Narrow it down with metrics

In **Explore** with **Prometheus**, split the traffic by route and status code:

```promql
sum by (service, route, code) (rate(shop_requests_total[5m]))
```

The shop's `/checkout` now returns `503` as well as `200`. In the app, 503 means "inventory unreachable", not a failure of the shop's own logic. The inventory service returns only `200`: it doesn't think it is failing.

Now latency by service and route:

```promql
histogram_quantile(0.95, sum by (service, route, le) (rate(shop_request_duration_seconds_bucket[5m])))
```

The inventory's `/reserve` p95 is around three seconds or more. The shop calls inventory with a three-second timeout, so a slow inventory becomes a shop error. You now have a hypothesis: some inventory requests got slow. The next question is which ones.

## Step 4: Pick example traces

In **Explore** with **Tempo**, choose **TraceQL** and find shop requests that failed while calling inventory. Set the time range to start at the time you noted in Step 1, so that failures from the SLO lab's outage don't show up:

```traceql
{ resource.service.name = "shop" && status = error } >> { resource.service.name = "inventory" }
```

Open one trace and read the waterfall:

- `GET /checkout` on the shop, marked as an error, about three seconds long.
- Under it, the outgoing `GET` from the `requests` library, also an error. Its events show an exception: `Read timed out. (read timeout=3)`.
- In the inventory service, `GET /reserve` and `reserve_stock` keep running after the shop gave up, for well over three seconds.

Select the `reserve_stock` span and look at its attributes. Note the value of `shop.item`. Open two or three more failing traces: is it the same each time?

Confirm it across all requests, not just a few examples, with TraceQL metrics (keep the **TraceQL** query type; a query that ends in `rate()` is drawn as a graph):

```traceql
{ resource.service.name = "inventory" && name = "reserve_stock" && duration > 3s } | rate() by (span.shop.item)
```

Only one item has reservations slower than three seconds.

## Step 5: Read the logs for the slow span

1. Back in a failing trace, select the inventory's `GET /reserve` span and select **Related logs**. Loki shows the line the inventory wrote for that request: `fields_status=200`, a `fields_duration_ms` above 3000, and the `fields_item`.
2. Select the shop's `GET /checkout` span and open its related logs: the shop logged `inventory unreachable` with the timeout error.
3. Check the whole picture in Loki, without a trace:

```logql
{service_name="inventory"} | fields_duration_ms > 3000
```

Every slow inventory line has the same `fields_item`.

You might think of a profile next. It wouldn't help here: Pyroscope shows CPU time, and a request that waits uses almost none. Profiles explain slowness caused by work; traces and logs explain slowness caused by waiting.

## Step 6: Write the incident summary

Create `INCIDENT.md` in your `obs-lab` folder with three lines:

- **Symptom**: what users saw and when (for example: "From 14:05, about a third of checkouts failed with 503; ShopHighErrorRatio fired at 14:10").
- **Cause**: the service, the condition and the item (for example: "inventory /reserve takes over 3 seconds for one item, longer than the shop's 3-second timeout").
- **Evidence**: the queries and one trace id that show it.

Now end the fault: remove the `PLANTED_FAULT: "true"` line from `compose.yaml` and run `docker compose up -d inventory`. Watch the error ratio fall and the alert resolve. Then read the `PLANTED_FAULT` lines in `app/app.py` to check your answer.

## Check your work

- Your summary names the inventory service, the item, and the timeout as the reason slow reservations became shop errors.
- You found the item from traces (the `shop.item` attribute and the TraceQL metrics query) and confirmed it in the logs.
- After removing `PLANTED_FAULT`, `ShopHighErrorRatio` resolved.

## Clean up

Make sure the `PLANTED_FAULT` line is gone from `compose.yaml` and the inventory has been recreated. Keep everything else for the capstone. When you stop for the day, run `docker compose down` and stop the Codespace.
