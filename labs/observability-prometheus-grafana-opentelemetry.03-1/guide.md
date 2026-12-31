# Lab: Configure scraping, labels and relabeling for the shop

**Goal**: give the shop's targets extra labels, one static and one built by relabeling, read the metrics Prometheus writes about every scrape, check the configuration with `promtool`, reload it without a restart, and find the metrics with the most series.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running (`docker compose up -d --build` if it is stopped).

## Step 1: Add a static label and a relabeling rule

Replace the whole of `prometheus/prometheus.yml` with this content:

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
        labels:
          env: lab
    relabel_configs:
      - source_labels: [__address__]
        regex: "([^:]+):\\d+"
        target_label: app
        replacement: "$1"
```

What changed, all in the `shop` job:

- `labels: {env: lab}` under the static targets adds `env="lab"` to every series scraped from these two targets. Static labels are a simple way to say where data comes from.
- `relabel_configs` runs **before** each scrape, on the target's labels. This rule reads `__address__` (for example `inventory:8080`), keeps the part before the colon with the regular expression `([^:]+):\d+`, and writes it to a new label `app`. Labels that start with `__` are internal and are dropped after relabeling, so you copy what you need into a normal label.
- The app's own metrics already carry a label called `service`. A target label with the same name would clash with it (Prometheus would rename the scraped one to `exported_service`), so the new label is called `app`.

## Step 2: Check the file with promtool

`promtool` ships inside the Prometheus image. Run it in the running container (your folder is mounted at `/etc/prometheus`):

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
```

It prints `SUCCESS: /etc/prometheus/prometheus.yml is valid prometheus config file syntax`. If it prints an error, it names the line: fix it and run the check again. Always check before you reload; a broken file is refused on reload and Prometheus keeps the old configuration.

## Step 3: Reload Prometheus without a restart

```bash
curl -X POST localhost:9090/-/reload
```

It prints nothing when the reload works. This works because the stack starts Prometheus with `--web.enable-lifecycle`.

1. Open Prometheus (port 9090) and select **Status > Configuration**. You see your new `relabel_configs` block.
2. Select **Status > Target health** and expand the `shop` job. Each target now shows the labels `app`, `env`, `instance` and `job`.
3. In **Query**, run:

```promql
up{job="shop"}
```

Both series have `app="shop"` or `app="inventory"` and `env="lab"`.

## Step 4: Read the scrape metadata

Every scrape also writes a few series about itself. Run each query in **Query**:

```promql
scrape_duration_seconds{job="shop"}
```

How long each scrape took, in seconds; a few milliseconds for the shop.

```promql
scrape_samples_scraped
```

How many samples each target returned in its last scrape. Prometheus's own page and the node exporter return hundreds; each copy of the shop returns a few dozen.

```promql
up == 0
```

The targets whose last scrape failed. It returns **Empty query result** while everything is healthy. Stop the inventory service to see it change:

```bash
docker compose stop inventory
```

Wait 10 seconds and run `up == 0` again: it returns `inventory:8080`. Start it again:

```bash
docker compose start inventory
```

## Step 5: Find the metrics with the most series

1. Select **Status > TSDB status**.
2. Under **Top 10 series count by metric names**, note the three metric names with the most series. In this lab they are usually Prometheus's own metrics, such as `prometheus_http_requests_total`, node exporter metrics, and `shop_request_duration_seconds_bucket`. The shop's histogram has 27 live series, 9 buckets (8 bounds plus `+Inf`) for each of the 3 service and route pairs. You will probably see 54 here: TSDB status also counts the 27 series from before you added the `env` and `app` labels in Step 1, until Prometheus removes them from memory a few hours later. A new target label means new series.
3. Under **Top 10 label names with high memory usage** and **Top 10 series count by label value pairs**, look at which labels and values create the most series.

The same numbers are in the API:

```bash
curl -s localhost:9090/api/v1/status/tsdb | jq -c '.data.seriesCountByMetricName[:3]'
```

Look at `shop_request_duration_seconds_bucket`: every combination of `service`, `route` and `le` (nine buckets with `+Inf`) is its own series, multiplied by every target. That is why a label with many values, such as a user id, must never be added to a histogram.

## Check your work

- `up{job="shop"}` returns two series with `app` and `env="lab"` labels.
- `promtool check config` reports `SUCCESS`.
- You can name the three metric names with the most series from **TSDB status**.

## Clean up

Nothing to remove: keep the new `prometheus.yml` and the `obs-lab` folder for the next lab. Make sure `inventory` is running again (`docker compose ps`). When you stop for the day, run `docker compose down` and stop the Codespace.
