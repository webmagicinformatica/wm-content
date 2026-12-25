# Lab: Provision the Prometheus data source and a RED dashboard as code

**Goal**: make Grafana start with its Prometheus data source and a Shop RED dashboard already in place, from files in your `obs-lab` folder, so anyone who runs the stack gets the same Grafana.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 35 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running.

## Step 1: Provision the data source

Grafana reads YAML files from `/etc/grafana/provisioning` when it starts. Make the folders:

```bash
mkdir -p grafana/provisioning/datasources grafana/provisioning/dashboards grafana/dashboards
```

Create `grafana/provisioning/datasources/datasources.yaml`:

```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    uid: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    jsonData:
      timeInterval: 5s
```

- `uid: prometheus` is a fixed id. Dashboards refer to their data source by uid, so a fixed uid makes the dashboard file work on any Grafana that uses this provisioning.
- `url` is reached by the **Grafana server**, so it uses the Compose service name, not `localhost`.
- `timeInterval: 5s` tells Grafana the scrape interval, which it uses to work out `$__rate_interval`. The shop is scraped every 5 seconds.

## Step 2: Provision a dashboard

A **dashboard provider** tells Grafana where to find dashboard JSON files. Create `grafana/provisioning/dashboards/dashboards.yaml`:

```yaml
apiVersion: 1

providers:
  - name: obs-lab
    folder: Shop
    type: file
    allowUiUpdates: false
    options:
      path: /var/lib/grafana/dashboards
```

- Every JSON file in `/var/lib/grafana/dashboards` is loaded into the folder **Shop**.
- `allowUiUpdates: false` means the files are the source of truth: the dashboard can't be saved from the UI. Grafana also re-reads the folder regularly, so a changed file shows up without a restart.

Create `grafana/dashboards/shop-red.json`, the dashboard itself:

```json
{
  "uid": "shop-red",
  "title": "Shop RED",
  "tags": ["shop", "red"],
  "timezone": "browser",
  "refresh": "10s",
  "time": { "from": "now-30m", "to": "now" },
  "schemaVersion": 41,
  "templating": {
    "list": [
      {
        "name": "service",
        "label": "Service",
        "type": "query",
        "datasource": { "type": "prometheus", "uid": "prometheus" },
        "query": { "query": "label_values(shop_requests_total, service)", "refId": "service" },
        "refresh": 2,
        "includeAll": true,
        "multi": true,
        "current": { "text": "All", "value": "$__all" }
      }
    ]
  },
  "panels": [
    {
      "id": 1,
      "type": "timeseries",
      "title": "Requests per second",
      "gridPos": { "x": 0, "y": 0, "w": 8, "h": 8 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "fieldConfig": { "defaults": { "unit": "reqps" }, "overrides": [] },
      "targets": [
        {
          "refId": "A",
          "expr": "sum by (service) (rate(shop_requests_total{service=~\"$service\"}[$__rate_interval]))",
          "legendFormat": "{{service}}"
        }
      ]
    },
    {
      "id": 2,
      "type": "timeseries",
      "title": "Error ratio",
      "gridPos": { "x": 8, "y": 0, "w": 8, "h": 8 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit",
          "thresholds": { "mode": "absolute", "steps": [ { "color": "green", "value": null }, { "color": "red", "value": 0.1 } ] },
          "custom": { "thresholdsStyle": { "mode": "line" } }
        },
        "overrides": []
      },
      "targets": [
        {
          "refId": "A",
          "expr": "sum by (service) (rate(shop_requests_total{service=~\"$service\", code=~\"5..\"}[$__rate_interval])) / sum by (service) (rate(shop_requests_total{service=~\"$service\"}[$__rate_interval]))",
          "legendFormat": "{{service}}"
        }
      ]
    },
    {
      "id": 3,
      "type": "timeseries",
      "title": "Latency p95",
      "gridPos": { "x": 16, "y": 0, "w": 8, "h": 8 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "fieldConfig": { "defaults": { "unit": "s" }, "overrides": [] },
      "targets": [
        {
          "refId": "A",
          "expr": "histogram_quantile(0.95, sum by (service, le) (rate(shop_request_duration_seconds_bucket{service=~\"$service\"}[$__rate_interval])))",
          "legendFormat": "{{service}}"
        }
      ]
    }
  ]
}
```

What is in it:

- `uid: shop-red` gives the dashboard a stable URL (`/d/shop-red`), so links to it never break.
- `templating` defines a variable `service` filled from `label_values(shop_requests_total, service)`, with **All** and multi-select allowed.
- Three time series panels, the RED set: requests per second, error ratio (with a red threshold line at 10%) and p95 latency. Every query filters with `service=~"$service"` and uses `$__rate_interval`, which stays correct whatever time range you pick.
- `{{service}}` in `legendFormat` names each line after its `service` label.

## Step 3: Mount the folders and recreate Grafana

Replace the whole of `compose.yaml` with this version, where the `grafana` service mounts both folders:

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "9090:9090"
  node-exporter:
    image: prom/node-exporter:v1.13.1
    ports:
      - "9100:9100"
  alertmanager:
    image: prom/alertmanager:v0.35.1
    volumes:
      - ./alertmanager:/etc/alertmanager:ro
    ports:
      - "9093:9093"
  webhook:
    image: python:3.13-slim
    command: ["python", "-u", "/receiver.py"]
    volumes:
      - ./webhook/receiver.py:/receiver.py:ro
  blackbox-exporter:
    image: prom/blackbox-exporter:v0.30.0
    ports:
      - "9115:9115"
  grafana:
    image: grafana/grafana:13.4.1
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
    ports:
      - "3000:3000"
  shop:
    build: ./app
    environment:
      ROLE: shop
    ports:
      - "8080:8080"
  inventory:
    build: ./app
    environment:
      ROLE: inventory
  loadgen:
    image: curlimages/curl:8.17.0
    entrypoint: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; curl -s -o /dev/null http://shop:8080/; sleep 0.5; done"]
```

Recreate Grafana:

```bash
docker compose up -d grafana
```

Check from the terminal that both arrived (use your Grafana password if you changed it from `admin`):

```bash
curl -s -u admin:admin localhost:3000/api/datasources | jq -c '.[] | [.name, .uid, .url]'
curl -s -u admin:admin 'localhost:3000/api/search?query=Shop' | jq -c '.[] | [.title, .uid]'
```

The first prints `["Prometheus","prometheus","http://prometheus:9090"]`; the second lists the folder **Shop** and the dashboard **Shop RED** with uid `shop-red`.

## Step 4: Use the dashboard

1. Open Grafana (port 3000) and log in.
2. Go to **Connections > Data sources**. **Prometheus** is there, marked as provisioned. Open it and select **Test** (at the bottom): it reports that it successfully queried the Prometheus API.
3. Go to **Dashboards**, open the **Shop** folder and then **Shop RED**. Three panels show the two services' traffic, error ratio and p95 latency.
4. Use the **Service** drop-down at the top: choose only `inventory`. Every panel now shows only the inventory service. Choose **All** again.
5. Change the time range (top right) from **Last 30 minutes** to **Last 5 minutes** and back. The lines stay smooth: that is `$__rate_interval` adapting the rate window.

## Step 5: Try to save a change from the UI

1. On the **Latency p95** panel, open its menu and select **Edit**. Change the title to `Latency p95 (seconds)`.
2. Try to save the dashboard. Grafana tells you that this dashboard is provisioned and can't be saved from the UI, and offers to copy the JSON or save it as a new dashboard instead. That is `allowUiUpdates: false` at work.
3. Discard the change (select **Discard** or leave the dashboard without saving).

The right way to change it is to edit `grafana/dashboards/shop-red.json`. Change `"title": "Latency p95"` to `"title": "Latency p95 (seconds)"` in the file, save it, wait about 30 seconds and reload the dashboard page: the new title appears.

## Step 6: Export the dashboard and compare

1. On the dashboard, select **Export > Export as JSON** (in some versions **Share > Export**).
2. Look at the exported JSON. It has your panels, variable and uid, plus fields Grafana adds (such as `id`, `version`, panel defaults and a newer schema version). Grafana 13 uses its dynamic dashboards and the newer dashboard schema by default and converts older JSON like yours when it opens it.
3. The option **Export the dashboard to use in another instance** (or **Export for sharing externally**) replaces the data source uid with an input you choose on import. Your provisioned file doesn't need that, because every copy of this stack has a data source with uid `prometheus`.

## Check your work

- After `docker compose up -d grafana`, Grafana has the **Prometheus** data source and the **Shop RED** dashboard without any clicks.
- Choosing a single value in the **Service** variable filters all three panels.
- A change to the JSON file shows up in Grafana, and the UI refuses to save over it.

## Clean up

Keep the `grafana/` folder and the new `compose.yaml`: later labs add more data sources and panels. When you stop for the day, run `docker compose down` and stop the Codespace.
