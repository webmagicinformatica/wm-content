# Lab: Add Prometheus and Grafana to the project with Docker Compose

**Goal:** Add a `/metrics` endpoint with a request counter and a latency histogram to the app, run the app with Prometheus and Grafana using Docker Compose, check that Prometheus scrapes the app, and build a Grafana dashboard with request rate, error rate and latency panels.

**Where and cost:** Your `devops-portfolio-app` Codespace. Allow about 20 minutes. Everything runs inside the codespace, so it costs only Codespaces hours from your free allowance. Three containers use more memory than one; the default 2-core machine is enough.

## Before you start

Continue in your `devops-portfolio-app` Codespace from the previous section's labs, on an up-to-date `main`:

```bash
git switch main && git pull
git switch -c add-monitoring
```

## Step 1: Add the `/metrics` endpoint

1. Add the Prometheus client to `requirements.txt`. The file should now read:

   ```text
   flask==3.1.3
   gunicorn==27.0.1
   prometheus-client==0.26.0
   ```

2. Replace `app.py` with this version. It counts every request by method, endpoint and status, records each request's duration in a histogram, writes one JSON log line per request, and adds `/metrics` and a deliberate error route, `/fail`:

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

3. Add a test for the new endpoint. Replace `test_app.py` with:

   ```python
   from app import app


   def test_home():
       client = app.test_client()
       response = client.get("/")
       assert response.status_code == 200


   def test_healthz():
       client = app.test_client()
       response = client.get("/healthz")
       assert response.status_code == 200
       assert response.get_json() == {"status": "ok"}


   def test_metrics():
       client = app.test_client()
       client.get("/")
       response = client.get("/metrics")
       assert response.status_code == 200
       assert b"http_requests_total" in response.data
   ```

4. Run the tests:

   ```bash
   pip install -r requirements.txt pytest==9.2.0
   pytest -q
   ```

   You should see `3 passed`.

The Dockerfile does not change. It already runs one gunicorn worker with four threads, so all requests are counted in one process and every scrape sees the same totals.

## Step 2: Add the Compose file and the Prometheus configuration

1. Create `prometheus.yml` at the root of the repository:

   ```yaml
   global:
     scrape_interval: 5s

   scrape_configs:
     - job_name: devops-portfolio-app
       metrics_path: /metrics
       static_configs:
         - targets: ["app:8000"]
   ```

   Prometheus scrapes `app:8000/metrics` every 5 seconds. `app` is the Compose service name.

2. Create `docker-compose.yml`:

   ```yaml
   services:
     app:
       build: .
       ports:
         - "8000:8000"

     prometheus:
       image: prom/prometheus:v3.16.0
       volumes:
         - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
       ports:
         - "9090:9090"
       depends_on:
         - app

     grafana:
       image: grafana/grafana:12.4.16
       environment:
         GF_AUTH_ANONYMOUS_ENABLED: "true"
         GF_AUTH_ANONYMOUS_ORG_ROLE: Admin
         GF_AUTH_DISABLE_LOGIN_FORM: "true"
       ports:
         - "3000:3000"
       depends_on:
         - prometheus
   ```

   Grafana lets you in as an anonymous admin, with no login form. That is acceptable only because this stack runs in your codespace, whose forwarded ports are private to your GitHub account by default. Never use these settings on a server other people can reach. The image tags are pinned; to move to newer versions later, pick a stable tag from the Prometheus and Grafana release notes, not `latest`.

3. Start the stack:

   ```bash
   docker compose up -d --build
   docker compose ps
   ```

   The first run downloads the Prometheus and Grafana images, which takes a minute. `docker compose ps` lists three services. After about 10 seconds the app shows `(healthy)`.

## Step 3: Check the target and send traffic

1. Open the **Ports** tab. Find port `9090` and click the globe icon to open Prometheus.
2. In Prometheus, go to **Status > Target health**. The `devops-portfolio-app` target with endpoint `http://app:8000/metrics` shows **UP**.
3. In the terminal, send traffic for about a minute. Every tenth round also calls `/fail`, so there are some errors:

   ```bash
   for i in $(seq 1 300); do
     curl -s -o /dev/null http://localhost:8000/
     curl -s -o /dev/null http://localhost:8000/healthz
     if [ $((i % 10)) -eq 0 ]; then curl -s -o /dev/null http://localhost:8000/fail; fi
     sleep 0.2
   done
   ```

4. While it runs, check the raw metrics in a second terminal:

   ```bash
   curl -s http://localhost:8000/metrics | grep '^http_requests_total'
   ```

   You see one line per endpoint and status, for example `http_requests_total{endpoint="/fail",method="GET",status="500"} 3.0`.

5. In Prometheus, open **Query**, type `up{job="devops-portfolio-app"}` and click **Execute**. The value is `1`.

## Step 4: Build the Grafana dashboard

1. In the **Ports** tab, open port `3000`. Grafana opens on its home page.
2. Go to **Connections > Data sources** (from the menu at the top left) and click **Add new data source**. Choose **Prometheus**.
3. **Prometheus server URL:** `http://prometheus:9090`. Leave the other fields as they are, scroll down and click **Save & test**. You should see a message that the data source is working.
4. Go to **Dashboards > New > New dashboard** and click **Add visualization**. Select the **prometheus** data source.
5. In the query editor, switch from **Builder** to **Code**, paste the query below and click **Run queries**. In the panel options on the right set **Title:** `Request rate (req/s)`. Click **Back to dashboard** (or **Save dashboard**).

   ```text
   sum by (endpoint) (rate(http_requests_total[1m]))
   ```

6. Click **Add > Visualization** and repeat for the error rate. Title: `Error rate (share of 5xx)`.

   ```text
   sum(rate(http_requests_total{status=~"5.."}[1m])) / sum(rate(http_requests_total[1m]))
   ```

7. Add a third panel for latency. Title: `Latency p95 (seconds)`.

   ```text
   histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))
   ```

8. Click **Save dashboard**, set **Title:** `devops-portfolio-app` and click **Save**. Set the time range at the top right to **Last 15 minutes**. Run the traffic loop again if the graphs look empty. The error rate should be close to 0.05, because one request in about twenty is a `/fail`.

## Step 5: Save a screenshot and commit

1. Take a screenshot of the dashboard with your computer's screenshot tool. Check it shows no personal details.
2. In the Codespace **Explorer**, right-click the repository root, choose **New Folder** and name it `docs`. Drag the screenshot file into `docs` and rename it `grafana-dashboard.png`.
3. In `README.md`, replace "Coming soon" in the monitoring part with a short description and the image: `![Grafana dashboard](docs/grafana-dashboard.png)`.
4. Commit, push and merge:

   ```bash
   git add app.py requirements.txt test_app.py docker-compose.yml prometheus.yml docs/grafana-dashboard.png README.md
   git commit -m "Add metrics, Prometheus and Grafana"
   git push -u origin add-monitoring
   ```

   Open a pull request for `add-monitoring`, wait for **ci / test** to pass, then merge it and delete the branch. The pipeline publishes a new image with the metrics endpoint.

## Check your work

- Prometheus **Status > Target health** shows the `devops-portfolio-app` target as **UP**.
- The Grafana dashboard shows traffic in the request rate panel, plus error rate and latency panels.
- `docker-compose.yml`, `prometheus.yml` and `docs/grafana-dashboard.png` are on `main`.

If the target shows **DOWN**, run `docker compose logs app` and check the app started. If Grafana's **Save & test** fails, check the URL uses `prometheus`, not `localhost`.

## Clean up

- Stop and remove the containers and their network:

  ```bash
  docker compose down
  ```

  The Grafana dashboard is lost with the container; your screenshot is the record. The next lab starts the stack again and uses `up` in Prometheus, so you don't need to rebuild the dashboard unless you want it.
- Stop the codespace: **Code > Codespaces**, **...** menu, **Stop codespace**.
