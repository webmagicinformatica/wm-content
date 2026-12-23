# Lab: Latency percentiles and recording rules

**Goal:** calculate a 90th percentile, an average and an "under 0.1 seconds" share from a real histogram, show an uptime from a timestamp metric, then save two of those queries as recording rules and find them in the Prometheus UI.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker), about 15 minutes. It uses your free monthly Codespaces hours and costs nothing else.

## Before you start

Continue in your `pca-lab` folder from the previous labs: Prometheus, `node-exporter`, `node-exporter-2` (found through `prometheus/targets/nodes.json`) and Grafana. Start the stack if it is stopped:

```bash
cd pca-lab
docker compose up -d
```

The histogram in this lab is `prometheus_http_request_duration_seconds`, which Prometheus exposes about its own web server. Its `handler` label is the URL path that was called, and its buckets end at 0.1, 0.2, 0.4, 1.0, 3.0 seconds and above.

## Step 1: Generate some requests

1. Open a second terminal (in a Codespace: the **+** icon in the terminal panel) and run a request loop against the Prometheus query API:

   ```bash
   while true; do curl -s 'localhost:9090/api/v1/query?query=up' > /dev/null; sleep 0.5; done
   ```

   It prints nothing. Leave it running and go back to the first terminal. Each call is counted under `handler="/api/v1/query"`.
2. Wait about a minute so the 5-minute rates have a few samples to work with.

## Step 2: Graph the 90th percentile per handler

1. Open port 9090 (in a Codespace: the **Ports** tab, then the globe icon next to 9090) and select **Query**.
2. Paste this into the expression box and select **Execute**, then open the **Graph** tab:

   ```promql
   histogram_quantile(0.9, sum by (le, handler) (rate(prometheus_http_request_duration_seconds_bucket[5m])))
   ```

   You get one line per handler. The `/api/v1/query` line sits at about `0.09`. These requests take well under a millisecond, but they all fall into the lowest bucket (0 to 0.1 seconds), so the function interpolates 90% of the way through it: 0.9 × 0.1 = 0.09. This is the bucket-width error from the histogram lesson, seen live.
3. Switch to the **Table** tab. Handlers with no requests in the last 5 minutes show `NaN`, because there is nothing to calculate.
4. Change `sum by (le, handler)` to `sum by (handler)` and select **Execute**. The result is empty and the UI shows a warning that the `le` label is missing. Change it back.

## Step 3: The average and the under-0.1s share

1. Run the average duration per handler, from `_sum` and `_count`:

   ```promql
   sum by (handler) (rate(prometheus_http_request_duration_seconds_sum[5m]))
   /
   sum by (handler) (rate(prometheus_http_request_duration_seconds_count[5m]))
   ```

   In **Table**, `/api/v1/query` shows a very small number, such as `0.0002` (0.2 milliseconds). The average comes from the real total time, so it is far more precise than the interpolated percentile in step 2.
2. Run the share of requests that finished within 0.1 seconds:

   ```promql
   sum by (handler) (rate(prometheus_http_request_duration_seconds_bucket{le="0.1"}[5m]))
   /
   sum by (handler) (rate(prometheus_http_request_duration_seconds_count[5m]))
   ```

   Expect `1` (100%) for `/api/v1/query`. Prometheus 3 stores `le` values in float form, so `le="0.1"` matches, while a whole-number bound must be written like `le="1.0"`.

## Step 4: Uptime from a timestamp

Run:

```promql
(time() - process_start_time_seconds{job="prometheus"}) / 60
```

You get one row, `{instance="localhost:9090", job="prometheus"}`, with the minutes since the Prometheus container started. Execute it again after a minute: it grows by about 1.

## Step 5: Write the recording rules

1. In the first terminal, create the rules folder. The whole `prometheus/` folder is already mounted into the container at `/etc/prometheus`, so nothing changes in `compose.yaml`.

   ```bash
   mkdir -p prometheus/rules
   ```

2. Create `prometheus/rules/recording.yml` (in a Codespace: **File > New File**, or `code prometheus/rules/recording.yml`):

   ```yaml
   groups:
     - name: prometheus_http
       rules:
         - record: job:prometheus_http_requests:rate5m
           expr: sum by (job) (rate(prometheus_http_requests_total[5m]))

         - record: handler:prometheus_http_request_duration_seconds:p90
           expr: histogram_quantile(0.9, sum by (le, handler) (rate(prometheus_http_request_duration_seconds_bucket[5m])))
   ```

   The group has no `interval`, so it runs at the global `evaluation_interval`, which defaults to 1 minute.
3. Edit `prometheus/prometheus.yml` and add the `rule_files` line. Your scrape jobs stay as they are. The whole file now reads:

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
   ```

4. Check the rules and the configuration inside the container, then reload:

   ```bash
   docker compose exec prometheus promtool check rules /etc/prometheus/rules/recording.yml
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   curl -X POST localhost:9090/-/reload
   ```

   The first command prints `SUCCESS: 2 rules found`. The second prints `SUCCESS: 1 rule files found`, says the configuration is valid, and checks the rule file again. The reload prints nothing when it works. If a check fails, it names the file and line; fix it before you reload.

## Step 6: Find the rules and query the recorded series

1. In the UI, choose **Status > Rule health**. You see the group `prometheus_http` with its two rules. After the first evaluation (up to a minute), each rule shows its health as ok, its last evaluation and how long it took.
2. In **Query**, run `job:prometheus_http_requests:rate5m`. You get one series, `job:prometheus_http_requests:rate5m{job="prometheus"}`, with the total requests per second.
3. Run `handler:prometheus_http_request_duration_seconds:p90`. You get one series per handler, with the same values as step 2, and the label `handler` only. The recorded series starts at the moment the rule started, so the **Graph** tab shows no history before the reload.

CLI fallback for the rules:

```bash
curl -s localhost:9090/api/v1/rules
```

The JSON lists the group with `"health":"ok"` for both rules.

## Check your work

- The p90 graph from step 2 returns values per handler.
- The average and the under-0.1s share from step 3 return values for `/api/v1/query`.
- The uptime query from step 4 shows minutes.
- **Status > Rule health** lists both rules, and both recorded series return data.

## Clean up

1. In the second terminal, stop the request loop with **Ctrl+C**.
2. Keep the `prometheus/rules` folder and the `rule_files` line: the alerting labs add more rule files next to `recording.yml`.
3. When you finish for the day, run `docker compose down` and stop the Codespace at **github.com/codespaces** (the **...** menu next to it, then **Stop codespace**) so it doesn't use your free monthly hours.
