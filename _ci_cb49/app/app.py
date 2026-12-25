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
