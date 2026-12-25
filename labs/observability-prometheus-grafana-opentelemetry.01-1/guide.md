# Lab: Start Prometheus, Grafana and the shop app with Docker Compose

**Goal**: build the `obs-lab` folder that every later lab grows, start Prometheus, the node exporter, Grafana and a small two-service shop app with Docker Compose, and check that every scrape target is UP.

**Where and cost**: a GitHub Codespace from the Blank template (it uses your free monthly Codespaces hours) or your own computer with Docker Desktop or Docker Engine and Docker Compose v2. About 25 minutes. No cost within the free hours.

**Before you start**

- A GitHub account for a Codespace, or Docker with Compose v2 on your computer. Check with `docker compose version`.
- On your own computer, ports 9090, 9100, 3000 and 8080 must be free.

## Step 1: Open a terminal and make the folders

1. Go to **github.com/codespaces/templates**, find **Blank** and select **Use this template**. The codespace opens in a browser editor with a terminal at the bottom. (On your own computer, open any terminal where `docker` works.)
2. Create the lab folder and its first two subfolders:

```bash
mkdir -p obs-lab/app obs-lab/prometheus
cd obs-lab
```

Every later lab starts in this `obs-lab` folder.

## Step 2: Write the shop app

The app is one Python file that runs as two services. With `ROLE=shop` it serves `/` and `/checkout`, and each checkout calls the second copy, `ROLE=inventory`, on `/reserve`. Both copies expose Prometheus metrics on `/metrics` and write one JSON log line per request. They fail and slow down a little on purpose (`ERROR_RATE` and `SLOW_RATE`), so there is always something to find.

Create `app/app.py` with this content (in a Codespace, run `code app/app.py`, paste, and save):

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
from prometheus_client import Counter, Histogram, make_wsgi_app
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


@app.after_request
def record(response):
    if request.path == "/metrics":
        return response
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

Create `app/requirements.txt`:

```text
flask==3.1.3
requests==2.34.2
prometheus-client==0.27.0
```

Create `app/Dockerfile`:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8080
CMD ["python", "app.py"]
```

## Step 3: Write the Prometheus configuration

Create `prometheus/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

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
```

- `scrape_interval: 15s` applies to every job unless a job sets its own; the `shop` job scrapes every 5 seconds so graphs move quickly.
- Inside its container, Prometheus reaches itself on `localhost:9090`. The other targets use their Compose service names.
- The `shop` job has two targets: the shop and the inventory copies of the app.

## Step 4: Write the Compose file and start everything

Create `compose.yaml` in the `obs-lab` folder:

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
  grafana:
    image: grafana/grafana:13.4.1
    ports:
      - "3000:3000"
  shop:
    build: ./app
    environment:
      ROLE: shop
    ports:
      - "8080:8080"
  inventory:
    build: ./app
    environment:
      ROLE: inventory
  loadgen:
    image: curlimages/curl:8.17.0
    entrypoint: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; curl -s -o /dev/null http://shop:8080/; sleep 0.5; done"]
```

- `--web.enable-lifecycle` lets you reload Prometheus's configuration with an HTTP POST instead of a restart. You use it in the next labs.
- `build: ./app` builds the shop image from your Dockerfile; both `shop` and `inventory` use it with a different `ROLE`.
- `loadgen` calls the checkout and the home page in a loop, about 1.4 times a second each, so there is always traffic.

Start the stack (the first run downloads images and builds the app, which takes a minute or two):

```bash
docker compose up -d --build
docker compose ps
```

`docker compose ps` lists six services, all with the status `running` (or `Up`).

## Step 5: Check the targets in Prometheus

1. In a Codespace, open the **Ports** tab, find port **9090** and select the globe icon (**Open in Browser**). On your own computer, open `http://localhost:9090`.
2. Select **Status > Target health**. You see three jobs, `node`, `prometheus` and `shop`, with four targets, all **UP**. If one shows DOWN, wait 15 seconds and refresh.
3. Select **Query**, type `up` and select **Execute**. The table shows four series, one per target, each with the value `1`.

You can check the same from the terminal:

```bash
curl -s localhost:9090/api/v1/query --data-urlencode 'query=up' | python3 -m json.tool | grep -c '"instance"'
```

It prints `4`.

## Step 6: Call the app and read its metrics and logs

1. Call the shop's checkout a few times. Most calls answer with an order; now and then one fails with an error, on purpose:

```bash
curl -s localhost:8080/checkout; echo
curl -s localhost:8080/checkout; echo
```

2. Read the shop's request counter on its metrics page. You see its `# HELP` and `# TYPE` lines, then one line per combination of `route` and `code` with the count so far:

```bash
curl -s localhost:8080/metrics | grep shop_requests_total
```

The page also has the `shop_request_duration_seconds` histogram; you read it closely in the next lab.

3. Read the shop's last log lines. Each one is a JSON object with `ts`, `level`, `service`, `route`, `status` and `duration_ms`:

```bash
docker compose logs shop --tail 5
```

4. Open Grafana: in the **Ports** tab open port **3000** (or `http://localhost:3000`). Log in with user `admin` and password `admin`, then set a new password when asked (or select **Skip**). Grafana is empty for now; you connect it to Prometheus in a later lab.

## Check your work

- **Status > Target health** shows four targets UP, and the query `up` returns four series with the value `1`.
- `curl localhost:8080/checkout` answers with JSON.
- `docker compose logs shop` shows JSON log lines.

If a target stays DOWN, run `docker compose logs <service>` for that service to read why, fix the file, and run `docker compose up -d --build` again.

## Clean up

Keep the `obs-lab` folder: every later lab builds on it. When you stop for the day, run `docker compose down` in `obs-lab` (it stops and removes the containers; your files stay), then stop the Codespace from **github.com/codespaces** (**...** menu > **Stop codespace**) so it doesn't use your free hours. Next time, run `docker compose up -d --build` again.
