# Add health checks and metrics to the app

It is 2 a.m. and a message says "the site feels slow". You are on call. Is the app running at all? How many requests is it getting? How many fail? How long do they take? Without numbers you are guessing. A health endpoint and a handful of metrics turn the guess into a quick look at a graph, and they give you one of the best interview stories a portfolio project can have.

## Liveness and readiness

A health check answers one of two different questions.

| Check | Question | If it fails |
|---|---|---|
| **Liveness** | "Am I running?" | The orchestrator restarts the container |
| **Readiness** | "Can I serve traffic right now?" | The load balancer stops sending requests until it passes again |

The app's `/healthz` is a liveness check: if the process can answer, it is alive. An app with a database would add a readiness check, often `/readyz`, that also checks the database connection. Keep liveness cheap and free of dependencies: if a liveness check calls the database, a database blip restarts every container and makes the outage worse.

## The four golden signals

Google's SRE book names four signals worth watching for any service that users call:

- **Latency:** how long requests take. Watch slow percentiles, not just the average.
- **Traffic:** how many requests arrive, usually requests per second.
- **Errors:** how many requests fail, for example HTTP 5xx responses.
- **Saturation:** how full the service is: CPU, memory, worker threads, queue length.

Two metrics in your app cover the first three. Saturation comes from the container and host, which tools such as cAdvisor or node exporter report.

## Expose `/metrics` with the Prometheus client

Prometheus is an open-source monitoring system that pulls, or **scrapes**, metrics over HTTP from a `/metrics` endpoint. The official Python client, `prometheus_client`, creates that endpoint's text for you. Add it to `requirements.txt`:

```text
flask==3.1.3
gunicorn==27.0.1
prometheus-client==0.26.0
```

Here is the full `app.py`:

```python
import json
import logging
import sys
import time

from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(message)s")
log = logging.getLogger("app")

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
LATENCY = Histogram(
    "http_request_duration_seconds",
    "Time spent handling a request, in seconds",
    ["endpoint"],
)


@app.before_request
def start_timer():
    g.start = time.perf_counter()


@app.after_request
def record_request(response):
    if request.path == "/metrics":
        return response
    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    duration = time.perf_counter() - g.get("start", time.perf_counter())
    REQUESTS.labels(request.method, endpoint, str(response.status_code)).inc()
    LATENCY.labels(endpoint).observe(duration)
    log.info(json.dumps({
        "method": request.method,
        "endpoint": endpoint,
        "status": response.status_code,
        "duration_ms": round(duration * 1000, 2),
    }))
    return response


@app.get("/")
def home():
    return jsonify(message="Hello from devops-portfolio-app")


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


@app.get("/fail")
def fail():
    # A deliberate error, so the error-rate panel has something to show.
    return jsonify(error="deliberate failure for the demo"), 500


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
```

How it works:

- A **counter** only goes up. `http_requests_total` counts every request, labelled by method, endpoint and status code. Prometheus later turns it into a rate.
- A **histogram** counts observations in buckets (0.005 seconds, 0.01, 0.025 and so on up to 10 seconds by default). `http_request_duration_seconds` records how long each request took, so you can work out percentiles such as the 95th.
- `before_request` starts a timer and `after_request` records the result for every route. `/metrics` itself is skipped so scraping doesn't count as traffic.
- `/fail` returns a deliberate HTTP 500 so the error graph has something to show in a demo.

The container runs gunicorn with one worker process and four threads. That matters: the client keeps metrics in memory, per process. With several worker processes, each would report its own numbers. The client has a multiprocess mode for that case.

Calling `curl http://localhost:8000/metrics` returns plain text like this (trimmed):

```text
http_requests_total{endpoint="/",method="GET",status="200"} 30.0
http_requests_total{endpoint="/fail",method="GET",status="500"} 3.0
http_request_duration_seconds_bucket{endpoint="/healthz",le="0.005"} 32.0
http_request_duration_seconds_count{endpoint="/healthz"} 32.0
http_request_duration_seconds_sum{endpoint="/healthz"} 0.0031
```

## Labels and cardinality

Labels split one metric into many **time series**, one for each combination of label values. `endpoint` and `status` have a handful of values each, which is fine. A label such as user ID, full URL with query string, or request ID creates a new series for every value. That is called high cardinality, and it uses memory and storage in Prometheus until queries slow down or the server runs out of memory. That is why the code uses the route pattern (`request.url_rule.rule`) and groups unknown paths as `unmatched` instead of recording the raw path.

## Structured logs to standard output

Metrics tell you that something is wrong; logs tell you about one request. The app writes one JSON line per request to standard output, where `docker logs` and log collectors pick it up:

```text
{"method": "GET", "endpoint": "/fail", "status": 500, "duration_ms": 0.09}
```

JSON lines are easy to search and filter. Never log passwords, tokens or personal data.

## The interview angle: what would you alert on?

Alert on **symptoms users feel**, not on every cause. Good first alerts for this app:

- the app is down (`up == 0` in Prometheus) for a minute or two
- the error rate stays above a threshold you agree with the team for five minutes
- 95th percentile latency stays above your target

High CPU on its own is usually a dashboard panel, not a page: it only matters if users see slow or failed requests.

## Try it

1. In your Codespace, add `prometheus-client==0.26.0` to `requirements.txt` and replace `app.py` with the version above.
2. Run `pip install -r requirements.txt`, then `gunicorn --bind 0.0.0.0:8000 app:app`.
3. In a second terminal, call `/`, `/healthz` and `/fail` a few times with `curl`, then run `curl -s localhost:8000/metrics | grep http_`.
4. Find the counter and histogram lines and match them to your requests.
5. Clean up: press Ctrl+C to stop gunicorn.

## Common mistakes

- **A liveness check that calls the database**, so a dependency problem restarts every container.
- **Labels with unbounded values** such as user IDs or raw URLs.
- **Only watching the average latency**, which hides the slow requests users complain about.
- **Running several gunicorn workers** without multiprocess mode, so each scrape sees a different process's numbers.
- **Alerting on causes** such as CPU instead of symptoms such as errors and latency.

## Key terms

- **Liveness / readiness:** "am I running" versus "can I serve traffic now".
- **Golden signals:** latency, traffic, errors and saturation.
- **Counter:** a metric that only increases, such as a request count.
- **Histogram:** a metric that counts observations in buckets, used for latency.
- **Label:** a key-value pair that splits a metric into time series.
- **Cardinality:** the number of distinct time series a metric creates.
