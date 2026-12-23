# Lab: Instrument a small Python app with prometheus_client

**Goal:** write a small Python web app, add a counter, a histogram and a gauge with the official Python client library, run it next to Prometheus, and query its request rate and 95th percentile latency.

**Where and cost:** a GitHub Codespace (free monthly hours) or your own computer with Docker and Docker Compose v2. About 25 minutes. Everything runs in containers, so it costs nothing beyond your Codespace hours.

**Before you start:** continue in your `pca-lab` folder from the earlier labs, with the stack running (`docker compose up -d`). Open a terminal in `pca-lab`.

## Write the app

1. Create the app folder:

   ```bash
   mkdir -p app
   ```

2. Create `app/requirements.txt` with this one line:

   ```text
   prometheus-client==0.27.0
   ```

3. Create `app/app.py`. It uses only the Python standard library web server (`http.server`) plus `prometheus_client`:

   ```python
   import random
   import signal
   import sys
   import time
   from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

   from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

   REQUESTS = Counter(
       "demo_requests_total",
       "Requests handled by the demo app.",
       ["path", "code"],
   )
   DURATION = Histogram(
       "demo_request_duration_seconds",
       "Time spent handling a request.",
       ["path"],
       buckets=(0.05, 0.1, 0.25, 0.5, 1),
   )
   IN_PROGRESS = Gauge(
       "demo_in_progress_requests",
       "Requests being handled right now.",
   )

   ROUTES = {"/": 200, "/slow": 200, "/error": 500}

   # Create every known series up front so they show 0 instead of being missing.
   for route, status in ROUTES.items():
       REQUESTS.labels(path=route, code=str(status))
       DURATION.labels(path=route)


   class Handler(BaseHTTPRequestHandler):
       def do_GET(self):
           if self.path == "/metrics":
               self.reply(200, generate_latest(), CONTENT_TYPE_LATEST)
               return
           if self.path not in ROUTES:
               self.reply(404, b"not found\n")
               return
           status = ROUTES[self.path]
           IN_PROGRESS.inc()
           start = time.perf_counter()
           try:
               if self.path == "/slow":
                   time.sleep(random.uniform(0.2, 0.6))
               self.reply(status, b"ok\n" if status == 200 else b"error\n")
           finally:
               DURATION.labels(path=self.path).observe(time.perf_counter() - start)
               REQUESTS.labels(path=self.path, code=str(status)).inc()
               IN_PROGRESS.dec()

       def reply(self, status, body, content_type="text/plain; charset=utf-8"):
           self.send_response(status)
           self.send_header("Content-Type", content_type)
           self.send_header("Content-Length", str(len(body)))
           self.end_headers()
           self.wfile.write(body)

       def log_message(self, format, *args):
           pass  # keep the container log quiet


   if __name__ == "__main__":
       signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))  # stop quickly on docker compose stop
       print("demo app listening on port 8000", flush=True)
       ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
   ```

   What the instrumentation does:

   - `demo_requests_total` is a **Counter** with labels `path` and `code`. `inc()` adds one when a request finishes.
   - `demo_request_duration_seconds` is a **Histogram** with buckets 0.05, 0.1, 0.25, 0.5 and 1 second. `observe()` records each duration.
   - `demo_in_progress_requests` is a **Gauge**: `inc()` when a request starts, `dec()` when it ends.
   - The loop before the handler calls `labels()` once for every known path, so those series show `0` before any traffic.
   - `/` answers quickly, `/slow` sleeps 0.2 to 0.6 seconds, `/error` returns status 500, and `/metrics` returns `generate_latest()` with `CONTENT_TYPE_LATEST`, all on port 8000.

   The client library can also serve metrics on a separate port with `start_http_server(8000)`. Here the app and its metrics share one port, so Prometheus scrapes `demo:8000`.

4. Create `app/Dockerfile`:

   ```dockerfile
   FROM python:3.12-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY app.py .
   EXPOSE 8000
   CMD ["python", "app.py"]
   ```

## Add the app to the stack

5. Replace `compose.yaml` with this file. Only the `demo` service at the end is new; keep any extra lines your file already has, such as a Grafana volume.

   ```yaml
   services:
     prometheus:
       image: prom/prometheus:v3.17.0
       command:
         - --config.file=/etc/prometheus/prometheus.yml
         - --storage.tsdb.path=/prometheus
         - --web.enable-lifecycle
       ports:
         - "9090:9090"
       volumes:
         - ./prometheus:/etc/prometheus:ro

     node-exporter:
       image: prom/node-exporter:v1.13.1
       ports:
         - "9100:9100"

     grafana:
       image: grafana/grafana:13.0
       ports:
         - "3000:3000"

     node-exporter-2:
       image: prom/node-exporter:v1.13.1

     demo:
       build: ./app
       ports:
         - "8000:8000"
   ```

6. Replace `prometheus/prometheus.yml` with this file. Only the `demo` job at the end is new:

   ```yaml
   global:
     scrape_interval: 10s

   rule_files: ["/etc/prometheus/rules/*.yml"]

   scrape_configs:
     - job_name: prometheus
       static_configs:
         - targets: ["localhost:9090"]

     - job_name: node
       file_sd_configs:
         - files: ["/etc/prometheus/targets/*.json"]
       relabel_configs:
         - source_labels: [team]
           target_label: owner
       metric_relabel_configs:
         - source_labels: [__name__]
           regex: node_scrape_collector_.*
           action: drop

     - job_name: demo
       static_configs:
         - targets: ["demo:8000"]
   ```

7. Build and start the app, check the configuration and reload Prometheus:

   ```bash
   docker compose up -d --build
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   curl -X POST localhost:9090/-/reload
   ```

   The build installs `prometheus-client` and ends with `demo` started. `promtool` prints `SUCCESS`. `docker compose logs demo` shows `demo app listening on port 8000`.

## Send traffic and read /metrics

8. Start a traffic loop in the terminal:

   ```bash
   while true; do curl -s -o /dev/null localhost:8000/; curl -s -o /dev/null localhost:8000/slow; sleep 0.5; done
   ```

9. Open a second terminal (the **+** button in the terminal panel) and read the app's metrics:

   ```bash
   curl -s localhost:8000/metrics | grep ^demo_
   ```

   You see `demo_requests_total{code="200",path="/"}` and `{code="200",path="/slow"}` growing, `{code="500",path="/error"}` at `0.0`, `_bucket` lines for each `le` value plus `+Inf`, `_count` and `_sum` lines, and `demo_in_progress_requests`. You can also open port 8000 from the **Ports** tab and add `/metrics` to the address. Run `curl -s localhost:8000/error` once and the 500 counter becomes `1.0`.

## Query the app in Prometheus

10. In the **Ports** tab, open port **9090** in the browser (on your own computer, `http://localhost:9090`).
11. Go to **Status > Target health**. The `demo` job shows the endpoint `http://demo:8000/metrics` with state **UP**.
12. Go to **Query**, type this expression and select **Execute**:

    ```promql
    sum by (path) (rate(demo_requests_total[1m]))
    ```

    In the **Table** tab you get one row per path. `/` and `/slow` each settle at about 1 request per second after a minute (one pass of the loop takes about a second: the half-second pause plus the `/slow` delay). `/error` shows `0`, because its series was initialised (for a minute after your test call to `/error`, it shows a small value instead).

13. Run the 95th percentile latency per path:

    ```promql
    histogram_quantile(0.95, sum by (le, path) (rate(demo_request_duration_seconds_bucket[1m])))
    ```

    `/` returns a value just under `0.05`, inside the first bucket. `/slow` returns a value between `0.5` and `1`, because its slowest requests fall in that bucket and the quantile is interpolated within it. `/error` shows `NaN` once a minute has passed since your test call, since it then has no requests in the window. Switch to the **Graph** tab to see both lines over time.

## Check your work

- **Status > Target health** shows the `demo` target **UP**.
- `sum by (path) (rate(demo_requests_total[1m]))` returns values for `/` and `/slow`.
- The `histogram_quantile(0.95, ...)` query returns values for `/` and `/slow`.

## Clean up

- Stop the traffic loop with **Ctrl+C**.
- Keep the app and the `demo` job: the alerting lab uses it. If you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces so it doesn't use your free monthly hours.
