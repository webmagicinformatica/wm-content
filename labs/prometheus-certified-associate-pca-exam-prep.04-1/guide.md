# Lab: Add targets with file-based discovery and relabeling

**Goal:** add a second node exporter, discover both exporters from a JSON file instead of a static list, add an `owner` label with `relabel_configs`, and drop the `node_scrape_collector_*` series with `metric_relabel_configs`.

**Where and cost:** your `pca-lab` folder in a GitHub Codespace (free monthly hours) or on your own computer with Docker Compose. About 15 minutes. Free.

**Before you start:** continue in the `pca-lab` folder from the earlier labs, with the stack running (`docker compose ps` shows `prometheus`, `node-exporter` and `grafana`). The whole `prometheus/` folder is already mounted into the container at `/etc/prometheus`, so a new `prometheus/targets/` folder is visible inside it with no change to the volume.

## Add a second node exporter

1. Open `compose.yaml` and add the `node-exporter-2` service. It needs no published port: Prometheus reaches it on the Compose network as `node-exporter-2:9100`. The whole file after the change (keep any extra lines your file already has, such as a Grafana volume):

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
```

2. Start it:

```bash
docker compose up -d
docker compose ps
```

You should see four services running, including `node-exporter-2`. Compose leaves the other three as they are.

## Switch the node job to file-based discovery

3. Create the targets folder and a file that lists only the first exporter for now:

```bash
mkdir -p prometheus/targets
```

`prometheus/targets/nodes.json`:

```json
[
  {
    "targets": ["node-exporter:9100"],
    "labels": {
      "env": "lab",
      "team": "platform"
    }
  }
]
```

4. Replace `prometheus/prometheus.yml` with this. The `node` job now reads every JSON file in the targets folder instead of a static list:

```yaml
global:
  scrape_interval: 10s

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: node
    file_sd_configs:
      - files:
          - /etc/prometheus/targets/*.json
```

5. Check the file inside the container, then reload:

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

The check prints `SUCCESS: /etc/prometheus/prometheus.yml is valid prometheus config file syntax`. The reload prints nothing when it works.

6. Open port 9090 (in a Codespace, use the **Ports** tab) and go to **Status > Target health**. The `node` job shows one target, `node-exporter:9100`, UP, with the labels `env="lab"` and `team="platform"`.

7. Now edit `prometheus/targets/nodes.json` and add the second exporter, so the `targets` line reads:

```json
    "targets": ["node-exporter:9100", "node-exporter-2:9100"],
```

Save the file and **don't reload**. Refresh **Status > Target health** after a few seconds: `node-exporter-2:9100` appears in the `node` job with the same two labels. Prometheus watches the file. If it hasn't appeared after a minute, check the JSON is valid (a missing comma is the usual cause); it also re-reads the file every 5 minutes.

## Add the relabeling rules

8. Add a `relabel_configs` rule that copies `team` into a new label `owner`, and a `metric_relabel_configs` rule that drops every series whose name starts with `node_scrape_collector_`. The whole `prometheus/prometheus.yml`:

```yaml
global:
  scrape_interval: 10s

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: node
    file_sd_configs:
      - files:
          - /etc/prometheus/targets/*.json
    relabel_configs:
      - source_labels: [team]
        target_label: owner
    metric_relabel_configs:
      - source_labels: [__name__]
        regex: node_scrape_collector_.*
        action: drop
```

The first rule has no `action`, so it is a `replace` with the default regex `(.*)` and replacement `$1`: it copies the value as it is. The regex in the second rule is anchored at both ends, so it matches only names that start with `node_scrape_collector_`.

9. Check and reload again:

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

If you mistype an action, for example `dropp`, the check prints `FAILED: ... unknown relabel action "dropp"`, and a reload would be rejected while the old configuration keeps running.

10. Open **Status > Service discovery** and expand the `node` job. For each target, **Discovered labels** include `__address__`, `__meta_filepath`, `env` and `team`; **Target labels** show `instance`, `job`, `env`, `team` and the new `owner="platform"`. The `__` labels are gone after relabeling.

## Query the result

11. In the **Query** page, run:

```promql
count by (owner) (up)
```

You get two rows: `{owner="platform"}` with the value 2 (the two node exporters) and `{}` with the value 1 (the `prometheus` job, which has no `owner`).

12. Run `node_scrape_collector_duration_seconds`. Within a scrape or two of the reload it returns **Empty query result**: the series are dropped before storage, and Prometheus marked the old ones stale. Switch to the **Graph** tab with a 15-minute range to see the old lines stop at the reload. To see how many samples are dropped per target, run:

```promql
scrape_samples_scraped{job="node"} - scrape_samples_post_metric_relabeling{job="node"}
```

## Check your work

- **Status > Target health** shows both `node-exporter:9100` and `node-exporter-2:9100` UP in the `node` job, each with `owner="platform"`.
- `count by (owner) (up)` returns 2 for `owner="platform"`.
- Adding `node-exporter-2:9100` to `nodes.json` made it appear without a reload.
- `node_scrape_collector_duration_seconds` returns no current samples.

## Clean up

Keep `compose.yaml`, `prometheus/prometheus.yml` and `prometheus/targets/nodes.json`: later labs build on them. When you finish for the day, run `docker compose down`, and stop the Codespace at github.com/codespaces so it doesn't use your free monthly hours.
