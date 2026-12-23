# Prometheus and Grafana with Docker Compose

Your app now exposes `/metrics`, but a page of numbers is not something you can show in an interview. A reviewer wants to see the app, a monitoring system collecting from it and a dashboard that tells a story: traffic, errors and latency over time. Docker Compose lets you start all three with one command in your Codespace, and a screenshot of the result makes the project memorable.

## Three services in one file

Docker Compose runs several containers from one YAML file. Compose puts the services on one private network, where each can reach the others by service name. Save this as `docker-compose.yml` at the root of `devops-portfolio-app`:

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

- **app** is built from your Dockerfile and listens on port 8000.
- **prometheus** uses the official image with an explicit version tag and reads its configuration from your file, mounted read-only.
- **grafana** is the dashboard tool on port 3000. For this local demo it lets you in as an anonymous admin with no login form. Codespaces forwarded ports are private to your GitHub account by default, but never use these settings on a server other people can reach.

The image tags are pinned for the same reason as the Python base image. Newer versions appear often; to choose a newer tag, check the Docker Hub tag list or the release notes for Prometheus and Grafana and pick a stable release, not `latest`.

## How Prometheus collects metrics

Prometheus **pulls**: every scrape interval it sends an HTTP request to each target's `/metrics` and stores the numbers with a timestamp. Save this as `prometheus.yml`:

```yaml
global:
  scrape_interval: 5s

scrape_configs:
  - job_name: devops-portfolio-app
    metrics_path: /metrics
    static_configs:
      - targets: ["app:8000"]
```

The target `app:8000` uses the Compose service name and the container port. Five seconds is short so that the demo reacts quickly; 15 to 60 seconds is common in production. For every target, Prometheus also records a metric called `up`: 1 if the last scrape worked, 0 if it failed.

Start everything:

```bash
docker compose up -d --build
docker compose ps
```

Open the **Ports** tab in your Codespace and open port 9090. In Prometheus, go to **Status > Target health**: the `devops-portfolio-app` target should show **UP**.

## PromQL for the dashboard

PromQL is Prometheus's query language. Counters only go up, so on their own they are not useful on a graph. `rate()` turns a counter into a per-second rate over a time window.

| Panel | PromQL |
|---|---|
| Request rate (requests per second, by endpoint) | `sum by (endpoint) (rate(http_requests_total[1m]))` |
| Error rate (share of requests that are 5xx) | `sum(rate(http_requests_total{status=~"5.."}[1m])) / sum(rate(http_requests_total[1m]))` |
| Latency, 95th percentile (seconds) | `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))` |

`histogram_quantile()` estimates a percentile from histogram buckets: the value below which 95% of requests finished. The `le` label ("less than or equal") holds each bucket's upper limit, so the query must keep it.

## Build the Grafana dashboard

1. Open port 3000 from the **Ports** tab.
2. Go to **Connections > Data sources > Add new data source** and choose **Prometheus**.
3. Set **Prometheus server URL** to `http://prometheus:9090`. Grafana runs inside the Compose network, so it uses the service name, not `localhost`. Click **Save & test**.
4. Go to **Dashboards > New > New dashboard > Add visualization**, pick the Prometheus data source, switch the query editor to **Code** and paste the request rate query. Give the panel a title and save the dashboard.
5. Add panels for error rate and latency the same way.

## An alert rule idea

A dashboard needs someone watching it. An alert rule watches for you. In Prometheus, a rule like this fires when more than 5% of requests fail for five minutes (the threshold is an example; agree a real one with your team):

```yaml
groups:
  - name: devops-portfolio-app
    rules:
      - alert: HighErrorRate
        expr: sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.05
        for: 5m
        labels:
          severity: page
        annotations:
          summary: More than 5% of requests are failing
```

`for: 5m` stops a single bad scrape from paging anyone. Sending the alert to email or chat needs Alertmanager, which the site's observability material covers. Here the goal is a portfolio screenshot and the story behind it: what you measured, why, and what you would alert on.

## Try it

1. Add `docker-compose.yml` and `prometheus.yml` and run `docker compose up -d --build`.
2. Check the target is **UP**, then send traffic: `for i in $(seq 1 200); do curl -s -o /dev/null localhost:8000/; curl -s -o /dev/null localhost:8000/fail; sleep 0.2; done`.
3. Run the three queries in Prometheus's **Query** page, then build the three Grafana panels.
4. Clean up: `docker compose down`, then stop the codespace.

## Common mistakes

- **Using `localhost` inside a container** to reach another service; use the service name, such as `prometheus` or `app`.
- **Graphing a raw counter** instead of `rate()` of it.
- **Dropping the `le` label** in a latency query, so `histogram_quantile()` returns nothing.
- **Using `latest` image tags**, so the stack changes under you.
- **Exposing anonymous admin Grafana** anywhere outside a private demo.

## Key terms

- **Docker Compose:** a tool that runs several containers from one YAML file.
- **Scrape:** Prometheus pulling metrics from a target over HTTP.
- **Target:** an endpoint Prometheus scrapes.
- **PromQL:** Prometheus's query language.
- **`rate()`:** the per-second increase of a counter over a time window.
- **`histogram_quantile()`:** estimates a percentile from histogram buckets.
- **Data source:** a connection Grafana queries, such as Prometheus.
