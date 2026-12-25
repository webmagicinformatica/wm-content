# Lab: One service, three signals: Prometheus's own metrics, logs and traces

**Goal:** look at one service, Prometheus itself, through all three signals: its metrics on `/metrics`, its logs and query log, and its traces in Jaeger. Then follow one query from a log line to its trace.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). Jaeger runs as one more container. No cost beyond your Codespace hours. About 20 minutes.

**Before you start:** continue in your `pca-lab` folder from the lab "Start Prometheus, node exporter and Grafana with Docker Compose", with the stack running (`docker compose ps` shows `prometheus`, `node-exporter` and `grafana` as `Up`). Watch the lessons "Monitoring vs observability: metrics, logs and traces" and "Distributed tracing and OpenTelemetry in one picture" first.

## 1. Add Jaeger

1. Add a `jaeger` service at the end of `compose.yaml`, under `services:` (keep everything else):

   ```yaml
     jaeger:
       image: cr.jaegertracing.io/jaegertracing/jaeger:2.23.0
       ports:
         - "16686:16686"
   ```

   Jaeger's all-in-one image receives traces over OTLP on ports 4317 (gRPC) and 4318 (HTTP) and serves its UI on 16686. Only the UI port is published; Prometheus reaches port 4317 on the Compose network.
2. Start it:

   ```bash
   docker compose up -d jaeger
   docker compose ps jaeger
   ```

   The status starts with `Up`.

## 2. Turn on tracing and the query log

3. Replace `prometheus/prometheus.yml` with this. Two things are new: a `query_log_file` in `global`, and a `tracing` block that sends Prometheus's own spans to Jaeger with OTLP:

   ```yaml
   global:
     scrape_interval: 10s
     query_log_file: /prometheus/query.log

   tracing:
     endpoint: jaeger:4317
     insecure: true
     sampling_fraction: 1.0

   scrape_configs:
     - job_name: prometheus
       static_configs:
         - targets: ["localhost:9090"]
     - job_name: node
       static_configs:
         - targets: ["node-exporter:9100"]
   ```

   `sampling_fraction: 1.0` keeps every trace, which is fine in a lab; production systems sample a fraction. The query log goes in the data folder because `/etc/prometheus` is mounted read-only.
4. Check and reload:

   ```bash
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   curl -X POST localhost:9090/-/reload
   ```

   `promtool` prints `SUCCESS`. The reload prints nothing.

## 3. The three signals

5. **Metrics.** Read a few lines of Prometheus's own metrics:

   ```bash
   curl -s localhost:9090/metrics | grep -E '^prometheus_http_requests_total\{.*query"' | head -3
   ```

   Counters per HTTP handler and status code. Metrics are numbers over time: cheap to store and good for dashboards and alerts, but they don't say what happened to one request.
6. Send a query, then read the **logs** and the **query log**:

   ```bash
   curl -sG localhost:9090/api/v1/query --data-urlencode 'query=rate(node_cpu_seconds_total{mode="idle"}[1m])' > /dev/null
   docker compose logs prometheus --tail 3
   docker compose exec prometheus tail -1 /prometheus/query.log
   ```

   The service log lines are structured `key=value` pairs (logfmt) with `time`, `level` and `msg`, such as the reload you just did. The query log line is JSON: the query, its timings and sample counts, and a `traceID`. Logs are events with detail; structured logs can be searched by field.
7. **Traces.** Open port 16686 in the browser (in a Codespace: **Ports** tab, globe icon). In Jaeger's **Search**, choose the service `prometheus` and select **Find Traces**. You see traces for queries (`GET /api/v1/query`) and for scrapes (`scrape`). Open a query trace: its spans show where the time went, such as `promqlPrepare`, `promqlInnerEval` and `querierSelect`, nested under the HTTP request.

## 4. From a log line to its trace

8. Copy the `traceID` value from the query log line in step 6. In Jaeger, paste it into the **Lookup by Trace ID** box at the top and press **Enter**. The trace for exactly that query opens. This is how the signals work together: an alert on a **metric** tells you something is wrong, a **log** line tells you which request, and its **trace** shows where the time went.

## Check your work

- Jaeger lists the service `prometheus` with query and scrape traces.
- The query log has a JSON line with your query and a `traceID`.
- Looking up that trace ID in Jaeger opened the matching trace.

## Clean up

Put the lab back as it was, because later labs replace `prometheus.yml` and expect no tracing:

1. Remove the `query_log_file` line and the `tracing` block from `prometheus/prometheus.yml`, check it with `promtool` and reload (`curl -X POST localhost:9090/-/reload`).
2. Stop and remove Jaeger, then delete its service from `compose.yaml`:

   ```bash
   docker compose rm -sf jaeger
   ```

When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Troubleshooting

- **No `prometheus` service in Jaeger.** Send a few more queries and wait 10 seconds. Check `docker compose logs prometheus | grep -i trac` for export errors, and that the endpoint is `jaeger:4317` with `insecure: true`.
- **`tail: can't open '/prometheus/query.log'`.** The reload didn't apply. Run `promtool check config` again and read `docker compose logs prometheus --tail 5`.
- **The trace ID isn't found.** Jaeger may not have received the span yet; wait a few seconds and look it up again.
