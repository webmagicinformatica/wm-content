# Lab: Read /metrics pages and explore series in the Prometheus UI

**Goal:** read a real `/metrics` page line by line (HELP, TYPE, a counter, a gauge and a histogram), see which labels make each series unique, prove that the metric name is the `__name__` label, find the biggest metrics on the TSDB status page and lint a page with `promtool`.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker) from the first lab. About 15 minutes. Free: it uses only your Codespace's free monthly hours. You don't change any files.

## Before you start

- Continue in your `pca-lab` Codespace from the first lab, where Prometheus, node exporter and Grafana run with Docker Compose.
- Open a terminal in the `pca-lab` folder and make sure the stack is running:

```bash
cd pca-lab
docker compose up -d
docker compose ps
```

`prometheus`, `node-exporter` and `grafana` should show a status of `Up`.

## Step 1: Read the node exporter's /metrics page

1. Print the first 40 lines of the node exporter's page:

   ```bash
   curl -s localhost:9100/metrics | head -40
   ```

   The page is sorted by metric name, so it starts with `go_` metrics about the exporter's own Go runtime.
2. Find a **HELP** line, for example `# HELP go_goroutines Number of goroutines that currently exist.` It describes the metric.
3. Find the **TYPE** line under it, `# TYPE go_goroutines gauge`, and the sample line `go_goroutines` followed by a number. That is a **gauge**: it goes up and down.
4. Find a **counter**. If none is in the first 40 lines, list a few:

   ```bash
   curl -s localhost:9100/metrics | grep '^# TYPE' | grep counter | head -5
   ```

   You should see names ending in `_total`, such as `node_cpu_seconds_total`.
5. You may also see `go_gc_duration_seconds` with `quantile` labels near the top. That is a summary.

## Step 2: Find a histogram on the Prometheus page

Prometheus exposes its own metrics on port 9090.

1. Show the HELP and TYPE lines of the HTTP request duration histogram:

   ```bash
   curl -s localhost:9090/metrics | grep -E '^# (HELP|TYPE) prometheus_http_request_duration_seconds '
   ```

   The TYPE line ends in `histogram`.
2. List every line for one handler, `/metrics` (Prometheus scrapes itself, so this handler always has data):

   ```bash
   curl -s localhost:9090/metrics | grep 'prometheus_http_request_duration_seconds' | grep 'handler="/metrics"'
   ```

3. Read the output:
   - several `prometheus_http_request_duration_seconds_bucket{handler="/metrics",le="..."}` lines, one per upper bound, ending with `le="+Inf"`;
   - one `..._sum` line (total seconds spent) and one `..._count` line (number of requests).
4. Check that the bucket values never go down as `le` grows (buckets are cumulative) and that the `le="+Inf"` value equals the `_count` value.

## Step 3: Count the series of one metric

1. Open the Prometheus web UI: in a Codespace, open the **Ports** tab and select the globe icon next to port **9090**; on your computer, browse to `http://localhost:9090`.
2. On the **Query** page, type `node_cpu_seconds_total` in the expression box and select **Execute**. Stay on the **Table** tab.
3. Read the labels of a few rows: `cpu`, `mode`, `instance` and `job`. Every row has the same metric name, `job="node"` and `instance="node-exporter:9100"`. What makes each row unique is the pair of `cpu` and `mode` values.
4. Count the rows with a query instead of by hand:

   ```promql
   count(node_cpu_seconds_total)
   ```

   The result is the number of CPUs times the number of CPU modes (on Linux, eight modes such as `idle`, `user`, `system` and `iowait`). On a 2-core Codespace that is 16.

## Step 4: Select by name with `__name__`

1. Run this query and note the number of rows (one per CPU):

   ```promql
   node_cpu_seconds_total{mode="idle"}
   ```

2. Now run the same selection with the metric name written as a label:

   ```promql
   {__name__="node_cpu_seconds_total", mode="idle"}
   ```

3. Compare the two tables. They have the same rows with the same labels and values, because the metric name is stored as the label `__name__`.

## Step 5: Find the biggest metrics on TSDB status

1. In the Prometheus UI, open **Status > TSDB status**.
2. Read the head statistics at the top, including the number of series in the head block.
3. Find the table of series count by metric name and write down the top three metric names and their series counts. Histogram metrics, with one series per bucket per label set, are usually near the top.

## Step 6: Lint a page with promtool

1. Pipe the node exporter's page into `promtool` inside the Prometheus container. The `-T` flag lets `docker compose exec` read from the pipe:

   ```bash
   curl -s localhost:9100/metrics | docker compose exec -T prometheus promtool check metrics
   ```

2. Read the result. No output means the page passed every check. Each line printed names a metric and a style problem. The node exporter page prints several, for example `node_memory_MemTotal_bytes metric names should be written in 'snake_case' not 'camelCase'` (it keeps the kernel's own field names) and `node_entropy_available_bits use base unit "bytes" instead of "bits"`. These are naming warnings: the metrics still work.
3. Optional: run the same check against Prometheus's own page with `curl -s localhost:9090/metrics | docker compose exec -T prometheus promtool check metrics`.

## Check your work

You are done when:

- you can point to a HELP line, a TYPE line, a counter and a gauge on the node exporter page;
- you listed the `_bucket` lines (with `le`, including `le="+Inf"`), the `_sum` and the `_count` of `prometheus_http_request_duration_seconds` for one handler;
- `node_cpu_seconds_total{mode="idle"}` and `{__name__="node_cpu_seconds_total", mode="idle"}` return the same series;
- you wrote down the top metric names from **Status > TSDB status**.

## Clean up

Nothing was created in this lab, so there is nothing to delete. Keep the `pca-lab` folder: every later lab builds on it. Either keep the lab running for the next lab or stop it:

```bash
docker compose down
```

If you're using a Codespace and are done for the day, stop it at github.com/codespaces so it doesn't use your free monthly hours.
