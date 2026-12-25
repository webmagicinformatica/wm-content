# Lab: Add business metrics to the shop with the Prometheus client

**Goal**: instrument the shop's code with two new metrics, a counter of orders per item and a gauge of requests in flight, check their names against the naming rules, and query them in Prometheus.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running. The app already uses the Prometheus Python client (`prometheus-client`) for its request counter and latency histogram; you add two more metrics with the same library.

## Step 1: Add a counter and a gauge to the code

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
    return jsonify(order="created", item=item)


@app.get("/reserve")
def reserve():
    if maybe_slow_or_fail():
        return jsonify(error="out of stock"), 500
    return jsonify(reserved=request.args.get("item", "unknown"))


app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {"/metrics": make_wsgi_app()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
```

What changed:

- `ORDERS = Counter("shop_orders", "Orders created", ["item"])` counts orders per item. It is incremented only after a checkout succeeds (`ORDERS.labels(item).inc()`), so failed checkouts are not counted as orders. The `item` label has three possible values, which keeps the number of series small.
- `INFLIGHT = Gauge("shop_inflight_requests", ...)` goes up when a request starts (`before_request`) and down when it finishes. `teardown_request` runs even when a handler raises an exception, so the gauge can't drift upwards.
- The `/metrics` path is served by the client library's own app (`make_wsgi_app`), outside Flask, so scrapes don't count as requests or change the gauge.

## Step 2: Rebuild and read the new series

```bash
docker compose up -d --build shop inventory
```

Wait 30 seconds for a few orders, then read them:

```bash
curl -s localhost:8080/metrics | grep -E 'shop_(orders|inflight)'
```

You see:

- `shop_orders_total{item="book"}` and the other items. The client library added the `_total` suffix to the counter's name for you, as the OpenMetrics format requires.
- `shop_orders_created{item="book"}`: the time each counter series was created, which the Python client adds to every counter. You can ignore it (setting the environment variable `PROMETHEUS_DISABLE_CREATED_SERIES=True` turns these off).
- `shop_inflight_requests{service="shop"}`, usually `0.0`: at the moment of a scrape, the shop is rarely in the middle of a request.

## Step 3: Check the names against the rules

Look at each name and answer the questions:

| Rule | `shop_orders_total` | `shop_inflight_requests` | `shop_request_duration_seconds` |
|---|---|---|---|
| Starts with a prefix for the app or domain | `shop_` | `shop_` | `shop_` |
| A counter ends in `_total` | yes | not a counter | not a counter |
| The unit is in the name, in base units (seconds, bytes) | no unit needed | no unit needed | `_seconds`, not `_ms` |
| Labels describe dimensions, never units or ids | `item` | `service` | `service`, `route` |

A name like `shop_request_duration_ms` or a label like `unit="ms"` would break the rules: Prometheus metrics use base units, and each metric has one unit.

## Step 4: Query the new metrics

Open Prometheus (port 9090) and run these on the **Query** page.

1. Orders per item per minute:

```promql
sum by (item) (rate(shop_orders_total[5m])) * 60
```

Three series, each roughly 20 to 30 orders a minute with the load generator's traffic.

2. All orders per minute, and how it compares with checkouts:

```promql
sum(rate(shop_orders_total[5m])) * 60
```

It is a little lower than the checkout rate times 60, because failed checkouts don't create orders.

3. The in-flight gauge. A gauge is read as it is, or summarised over time, never with `rate()`:

```promql
max_over_time(shop_inflight_requests[5m])
```

Both services show `1`: at least one scrape in the last five minutes happened while a request was running. With one request at a time from the load generator, the gauge never goes higher. An in-flight gauge is most useful under real load, where it shows saturation building up.

## Check your work

- `shop_orders_total` (with an `item` label) and `shop_inflight_requests` appear on the shop's `/metrics` page.
- Both queries in Step 4 return data in Prometheus with sensible values: roughly 20 to 30 orders per item per minute, and an in-flight value of 0 or 1.

## Clean up

Keep the new `app.py`: later labs build on it. Keep the `obs-lab` folder. When you stop for the day, run `docker compose down` and stop the Codespace.
