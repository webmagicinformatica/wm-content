# Lab: Probe the shop from the outside with the blackbox exporter

**Goal**: add the blackbox exporter, probe the shop over HTTP the way a user would, and see the difference between `probe_success` (is the shop answering?) and `up` (could Prometheus reach the exporter?).

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 25 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running.

## Step 1: Add the blackbox exporter to the stack

Open `compose.yaml` and add this service under `services:`, for example just above `grafana:` (keep the two-space indentation):

```yaml
  blackbox-exporter:
    image: prom/blackbox-exporter:v0.30.0
    ports:
      - "9115:9115"
```

Start it:

```bash
docker compose up -d blackbox-exporter
```

The image comes with a default configuration that includes a module called `http_2xx`: an HTTP GET that succeeds when the answer has a 2xx status code.

## Step 2: Try one probe by hand

The exporter probes whatever target you give it in the URL, then answers with metrics about that one probe:

```bash
curl -s 'localhost:9115/probe?target=http://shop:8080/&module=http_2xx' | grep -E '^probe_(success|http_status_code|duration_seconds)'
```

You see `probe_success 1`, `probe_http_status_code 200` and a `probe_duration_seconds` of a few milliseconds. The exporter runs inside the Compose network, so it reaches the shop by its service name, as an outside checker would reach a public URL.

## Step 3: Add a scrape job that passes the target

Replace the whole of `prometheus/prometheus.yml` with this version, which adds the `blackbox` job at the end:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - rules/*.yml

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

  - job_name: blackbox
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets: ["http://shop:8080/"]
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115
```

The three relabeling rules are the standard pattern for the blackbox exporter:

1. Copy the listed target (`http://shop:8080/`) from `__address__` into `__param_target`. Labels named `__param_<name>` become URL parameters, so the scrape asks for `?target=http://shop:8080/`.
2. Copy it into `instance`, so the series are labelled with the URL being probed instead of the exporter's address.
3. Set `__address__` to the exporter itself, `blackbox-exporter:9115`: that is where Prometheus actually sends the scrape.

`metrics_path: /probe` and `params: {module: [http_2xx]}` complete the URL.

Check and reload:

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

## Step 4: Query the probe results

In Prometheus (port 9090), on **Status > Target health**, the `blackbox` job shows one target, `http://shop:8080/`, UP. Then on the **Query** page:

```promql
probe_success
```

One series with `instance="http://shop:8080/"` and the value `1`.

```promql
probe_duration_seconds
```

How long the whole probe took, in seconds. The exporter also breaks the time down by phase:

```promql
probe_http_duration_seconds
```

One series per `phase`: `resolve`, `connect`, `tls` (zero for plain HTTP), `processing` and `transfer`.

## Step 5: Stop the shop and compare probe_success with up

```bash
docker compose stop shop
```

Wait about 30 seconds and run both queries:

```promql
probe_success
```

```promql
up{job="blackbox"}
```

`probe_success` is now `0`: the shop doesn't answer. But `up{job="blackbox"}` is still `1`, because `up` only says whether Prometheus could scrape the **exporter**, and the exporter is fine; it is reporting that its probe failed. Alert on `probe_success == 0` for a probe, never on `up` of the blackbox job.

Start the shop again:

```bash
docker compose start shop
```

Within a scrape or two, `probe_success` returns to `1`.

## Check your work

- `probe_success` for `http://shop:8080/` was `1` while the shop ran, and `0` while it was stopped.
- You can explain why `up{job="blackbox"}` stayed `1` the whole time.

## Clean up

Make sure the shop is running again (`docker compose ps`). Keep the blackbox exporter and the new configuration for later labs. When you stop for the day, run `docker compose down` and stop the Codespace.
