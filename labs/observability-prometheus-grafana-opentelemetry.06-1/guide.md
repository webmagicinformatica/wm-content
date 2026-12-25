# Lab: Alert on the shop's error ratio and route it with Alertmanager

**Goal**: write alerting rules for the shop, add Alertmanager and a small webhook receiver, watch an alert move from Pending to Firing and arrive as a grouped notification, then silence it and see it resolve.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 35 minutes, most of it waiting for the alert to fire. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running. The alert uses the recording rule `service:shop_errors:ratio_rate5m` from the recording rules lab, so that rule must be loaded (**Status > Rule health**).

## Step 1: Write the alerting rules

Create `prometheus/rules/shop-alerts.yml`:

```yaml
groups:
  - name: shop-alerts
    rules:
      - alert: ShopHighErrorRatio
        expr: service:shop_errors:ratio_rate5m{service="shop"} > 0.1
        for: 1m
        labels:
          severity: page
          team: shop
        annotations:
          summary: "High error ratio on {{ $labels.service }}"
          description: "{{ $value | humanizePercentage }} of requests to {{ $labels.service }} failed over the last 5 minutes."

      - alert: ShopTargetDown
        expr: up{job="shop"} == 0
        for: 30s
        labels:
          severity: page
          team: shop
        annotations:
          summary: "{{ $labels.instance }} is down"
          description: "Prometheus has not been able to scrape {{ $labels.instance }} for 30 seconds."
```

- `ShopHighErrorRatio` fires when more than 10% of the shop's requests failed over 5 minutes, and only after the condition has held for `for: 1m`. Until then the alert is **Pending**, which stops one bad scrape from paging anyone.
- It alerts on a **symptom** users feel (failed checkouts), not on a cause.
- `labels` are added to the alert and used for routing; `annotations` carry text for people. `{{ $labels.service }}` and `{{ $value | humanizePercentage }}` are filled in when the alert fires.
- `ShopTargetDown` catches a target Prometheus can't scrape for 30 seconds.

## Step 2: Write the Alertmanager configuration and a webhook receiver

Make the folders:

```bash
mkdir -p alertmanager webhook
```

Create `alertmanager/alertmanager.yml`:

```yaml
route:
  receiver: webhook
  group_by: [alertname, service]
  group_wait: 10s
  group_interval: 1m
  repeat_interval: 1h

receivers:
  - name: webhook
    webhook_configs:
      - url: http://webhook:9000/
```

- Every alert enters the **route** at the top. This one sends everything to the receiver `webhook`.
- `group_by: [alertname, service]` puts alerts with the same name and service into one notification.
- `group_wait: 10s` waits a little for more alerts of a new group before the first notification; `group_interval: 1m` is the wait before notifying about changes to a group; `repeat_interval: 1h` re-sends a still-firing alert every hour.

The receiver is a tiny Python program that prints each notification it gets. In a real team the receiver would be Slack, email, PagerDuty or similar. Create `webhook/receiver.py`:

```python
"""Prints every webhook notification it receives (Alertmanager or Grafana) as short lines."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            data = json.loads(body)
        except ValueError:
            print("received a non-JSON body:", body[:200], flush=True)
        else:
            print(f"notification: status={data.get('status')} receiver={data.get('receiver')} "
                  f"group={json.dumps(data.get('groupLabels', {}))}", flush=True)
            for alert in data.get("alerts", []):
                print(f"  alert {alert.get('status')}: {json.dumps(alert.get('labels', {}))} "
                      f"summary={alert.get('annotations', {}).get('summary', '')}", flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


print("webhook receiver listening on port 9000", flush=True)
HTTPServer(("", 9000), Handler).serve_forever()
```

## Step 3: Add both services and point Prometheus at Alertmanager

Replace the whole of `compose.yaml` with this version, which adds `alertmanager` and `webhook`:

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

Replace the whole of `prometheus/prometheus.yml` with this version, which adds the `alerting` block:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - rules/*.yml

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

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

Start the new services and check every file:

```bash
docker compose up -d
docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose exec prometheus promtool check rules /etc/prometheus/rules/shop-alerts.yml
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

`amtool` reports `SUCCESS` and finds 1 receiver; `promtool` finds 2 rules and 2 rule files. Then:

1. In Prometheus (port 9090), open **Alerts**: both alerts are listed as **Inactive**.
2. Check that Prometheus found Alertmanager:

```bash
curl -s localhost:9090/api/v1/alertmanagers | jq -c '.data.activeAlertmanagers'
```

It prints one entry with the URL `http://alertmanager:9093/api/v2/alerts`.
3. Open Alertmanager on port 9093: its **Alerts** page is empty.

## Step 4: Make the shop fail and watch the alert fire

1. In `compose.yaml`, add `ERROR_RATE: "0.5"` to the shop's environment:

```yaml
    environment:
      ROLE: shop
      ERROR_RATE: "0.5"
```

2. Recreate the shop and follow the webhook's output in a second terminal (in a Codespace, select **+** in the terminal panel):

```bash
docker compose up -d shop
docker compose logs -f webhook
```

3. Refresh Prometheus's **Alerts** page every 30 seconds. After 2 to 3 minutes, `ShopHighErrorRatio` turns **Pending** (yellow): the 5-minute error ratio crossed 10%. A minute later it turns **Firing** (red).
4. About 10 seconds after it fires (`group_wait`), the webhook prints the notification:

```text
notification: status=firing receiver=webhook group={"alertname": "ShopHighErrorRatio", "service": "shop"}
  alert firing: {"alertname": "ShopHighErrorRatio", "service": "shop", "severity": "page", "team": "shop"} summary=High error ratio on shop
```

The group labels are exactly the `group_by` labels, and the alert carries the labels from the rule. Open Alertmanager (port 9093) to see the same alert on its **Alerts** page.

## Step 5: Silence the alert, then let it resolve

A silence mutes matching alerts for a time, for example while you work on a known problem.

1. Create a silence for one hour with `amtool` inside the Alertmanager container:

```bash
docker compose exec alertmanager amtool silence add alertname=ShopHighErrorRatio --duration=1h --comment="working on the fix" --author=me --alertmanager.url=http://localhost:9093
```

It prints the silence's id. You can create the same in the Alertmanager web page with **New Silence**.

2. List silences and active alerts:

```bash
docker compose exec alertmanager amtool silence query --alertmanager.url=http://localhost:9093
docker compose exec alertmanager amtool alert query --alertmanager.url=http://localhost:9093
docker compose exec alertmanager amtool alert query --silenced --alertmanager.url=http://localhost:9093
```

The plain `alert query` now lists nothing: it shows only active alerts. With `--silenced` you see `ShopHighErrorRatio` in the state `suppressed`. Prometheus still shows it as Firing; silencing happens only in Alertmanager.

3. Expire the silence, then fix the shop: remove the `ERROR_RATE: "0.5"` line from `compose.yaml` and recreate it.

```bash
docker compose exec alertmanager sh -c 'amtool silence expire $(amtool silence query -q --alertmanager.url=http://localhost:9093) --alertmanager.url=http://localhost:9093'
docker compose up -d shop
```

4. After about 3 to 4 minutes (the 5-minute window has to drop below 10%, then `group_interval` passes), the webhook prints a `status=resolved` notification.

## Check your work

- `ShopHighErrorRatio` reached **Firing** in Prometheus.
- The webhook printed a notification with `group={"alertname": "ShopHighErrorRatio", "service": "shop"}`.
- While the silence was active, `amtool alert query --silenced` showed the alert as `suppressed`.

## Clean up

Make sure the `ERROR_RATE: "0.5"` line is gone from `compose.yaml` and the shop has been recreated. Keep Alertmanager, the webhook receiver and the rules: later labs use them. When you stop for the day, run `docker compose down` and stop the Codespace.
