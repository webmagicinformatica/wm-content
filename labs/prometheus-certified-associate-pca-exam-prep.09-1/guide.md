# Lab: Write alerting rules and route them with Alertmanager

**Goal**: add Alertmanager to the lab stack, write two alerting rules, route page alerts to their own receiver, then stop a node exporter and follow `InstanceDown` from pending to firing to silenced.

**Where and cost**: your `pca-lab` folder in the same GitHub Codespace (free monthly hours) or on your own computer with Docker. About 15 minutes. No cost within the free hours.

**Before you start**

Continue in your `pca-lab` folder from the earlier labs, with the stack running (`docker compose up -d`). You need the demo app from the instrumentation lab (service `demo`) and the `rule_files` line from the recording rules lab. On your own computer, port 9093 must be free.

Alertmanager here uses two receivers, `default` and `pager`, that have **no notification settings**. A receiver with only a name sends nothing, so this lab needs no email server or chat account: you watch alerts and groups in the Alertmanager UI instead. In real use you would add email, Slack, PagerDuty or a webhook to each receiver.

## Step 1: Add Alertmanager

1. Create the folder and the Alertmanager configuration:

```bash
mkdir -p alertmanager
```

Create `alertmanager/alertmanager.yml`:

```yaml
route:
  receiver: default
  group_by: [alertname, job]
  group_wait: 10s
  group_interval: 1m
  repeat_interval: 1h
  routes:
    - matchers:
        - severity="page"
      receiver: pager

receivers:
  - name: default
  - name: pager
```

- Every alert enters at the root route and goes to `default`, unless it has `severity="page"`, which sends it to `pager`.
- `group_by: [alertname, job]` puts all alerts with the same name and job into one group.
- `group_wait: 10s` and `group_interval: 1m` are shorter than the defaults (30s and 5m) so you see results quickly in a lab.

2. Add the `alertmanager` service to `compose.yaml`. The whole file now reads:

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

  node-exporter-2:
    image: prom/node-exporter:v1.13.1

  grafana:
    image: grafana/grafana:13.0
    ports:
      - "3000:3000"

  demo:
    build: ./app
    ports:
      - "8000:8000"

  blackbox-exporter:
    image: prom/blackbox-exporter:v0.30.0
    ports:
      - "9115:9115"

  pushgateway:
    image: prom/pushgateway:v1.11.5
    ports:
      - "9091:9091"

  alertmanager:
    image: prom/alertmanager:v0.35.1
    command:
      - --config.file=/etc/alertmanager/alertmanager.yml
    ports:
      - "9093:9093"
    volumes:
      - ./alertmanager:/etc/alertmanager:ro
```

If you added other settings to a service in an earlier lab, keep them; only the `alertmanager` service is new.

3. Start it and check the configuration with `amtool`, which ships in the Alertmanager image:

```bash
docker compose up -d alertmanager
docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose exec alertmanager amtool config routes test --config.file=/etc/alertmanager/alertmanager.yml severity=page
```

`check-config` prints `SUCCESS` and lists what it found: the global config, the route, 0 inhibit rules, 2 receivers and 0 templates. `routes test` prints `pager`. Try it with `severity=ticket` and it prints `default`.

## Step 2: Write the alerting rules

Create `prometheus/rules/alerts.yml`:

```yaml
groups:
  - name: lab-alerts
    rules:
      - alert: InstanceDown
        expr: up == 0
        for: 1m
        labels:
          severity: page
        annotations:
          summary: "Instance {{ $labels.instance }} is down"
          description: "{{ $labels.instance }} of job {{ $labels.job }} has failed its scrapes for more than 1 minute (up = {{ $value }})."

      - alert: DemoHighErrorRatio
        expr: |
          sum by (job) (rate(demo_requests_total{code=~"5.."}[5m]))
            / sum by (job) (rate(demo_requests_total[5m])) > 0.05
        for: 2m
        labels:
          severity: ticket
        annotations:
          summary: "High error ratio on {{ $labels.job }}"
          description: "{{ $value | humanizePercentage }} of requests to {{ $labels.job }} failed over the last 5 minutes."
```

- `InstanceDown` returns one alert per target whose last scrape failed, and it must stay true for 1 minute before it fires.
- `DemoHighErrorRatio` divides the rate of 5xx responses by the rate of all responses of the demo app. `$value` is that ratio, shown as a percentage.

## Step 3: Point Prometheus at Alertmanager and reload

Edit `prometheus/prometheus.yml`. Two blocks change: `global` gets `evaluation_interval: 10s` (the default is 1m) so rules are checked as often as targets are scraped, and a new `alerting` block names Alertmanager by its service name. Your scrape jobs stay as they are. The whole file now reads:

```yaml
global:
  scrape_interval: 10s
  evaluation_interval: 10s

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

rule_files:
  - /etc/prometheus/rules/*.yml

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

  - job_name: demo
    static_configs:
      - targets: ["demo:8000"]

  - job_name: blackbox
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets: ["https://prometheus.io", "http://demo:8000/"]
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115

  - job_name: pushgateway
    honor_labels: true
    static_configs:
      - targets: ["pushgateway:9091"]
```

Check both files, then reload:

```bash
docker compose exec prometheus promtool check rules /etc/prometheus/rules/alerts.yml
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
curl -X POST localhost:9090/-/reload
```

`check rules` prints `SUCCESS: 2 rules found`. `check config` prints `SUCCESS` for the config and for each rule file it finds.

In the Prometheus UI (port 9090), select **Alerts** in the top menu. The group `lab-alerts` lists `InstanceDown` and `DemoHighErrorRatio`, both **Inactive**. Then choose **Status > Configuration** and check that the `alerting` block is there.

## Step 4: Break a target and watch the alert

1. Stop the second node exporter:

```bash
docker compose stop node-exporter-2
```

2. Within about 20 seconds, the **Alerts** page shows `InstanceDown` as **Pending** for `instance="node-exporter-2:9100"`. Refresh the page; after 1 minute it turns **Firing**. You can also run the query `ALERTS` on the **Query** page and watch `alertstate` change from `pending` to `firing`.
3. Open Alertmanager on port **9093** (in a Codespace, the **Ports** tab; if 9093 is not listed, select **Add Port** and type `9093`). On the **Alerts** page you see one group with the labels `alertname="InstanceDown"` and `job="node"`, holding one alert. Select **Info** on the alert to read the summary and description you wrote.
4. Confirm the group went to the `pager` receiver with the API:

```bash
curl -s localhost:9093/api/v2/alerts/groups | python3 -c 'import json,sys; [print(g["receiver"]["name"], g["labels"], [a["status"]["state"] for a in g["alerts"]]) for g in json.load(sys.stdin)]'
```

Expected: `pager {'alertname': 'InstanceDown', 'job': 'node'} ['active']`.

Optional: send some failing requests to see the ticket route too: `for i in $(seq 1 60); do curl -s localhost:8000/ > /dev/null; curl -s localhost:8000/error > /dev/null; sleep 1; done`. After about 2 minutes, `DemoHighErrorRatio` fires and appears in a second group whose receiver is `default`.

## Step 5: Silence the alert

1. In the Alertmanager UI, on the `InstanceDown` alert, select **Silence**. The **New Silence** form opens with the alert's labels filled in as matchers. (You can also start from **New Silence** in the top menu and add the matchers `alertname` = `InstanceDown` and `instance` = `node-exporter-2:9100`.)
2. Fill in:
   - **Duration**: `30m`
   - **Creator**: your name
   - **Comment**: `Lab: node-exporter-2 stopped on purpose`
3. Select **Create**. The silence appears on the **Silences** page.
4. Back on **Alerts**, the alert is gone from the default view, because silenced alerts are hidden. Run the API command from step 4 again: the state is now `['suppressed']`, so no notification is sent. In Prometheus, the alert still shows **Firing**: a silence stops notifications, not the alert.

CLI fallback for the silence:

```bash
docker compose exec alertmanager amtool silence add alertname=InstanceDown instance=node-exporter-2:9100 \
  --duration=30m --author=lab --comment="Lab: node-exporter-2 stopped on purpose" \
  --alertmanager.url=http://localhost:9093
docker compose exec alertmanager amtool silence query --alertmanager.url=http://localhost:9093
```

`silence add` prints the silence ID; `silence query` lists it with its matchers, end time and comment.

## Check your work

- The Prometheus **Alerts** page showed `InstanceDown` as **Pending** and then **Firing**.
- Alertmanager showed it in a group labelled `alertname="InstanceDown"` and `job="node"`, and the API showed the receiver `pager`.
- After you created the silence, the alert's state in Alertmanager was `suppressed` while Prometheus still showed it firing.

## Clean up

1. Start the exporter again:

```bash
docker compose start node-exporter-2
```

Within about a minute, `InstanceDown` returns to **Inactive** in Prometheus and leaves Alertmanager.

2. Expire the silence: in the Alertmanager UI open **Silences**, find yours and select **Expire**. Or from the terminal:

```bash
docker compose exec alertmanager sh -c 'amtool silence expire $(amtool silence query -q --alertmanager.url=http://localhost:9093) --alertmanager.url=http://localhost:9093'
```

3. Keep `alertmanager/alertmanager.yml`, `prometheus/rules/alerts.yml` and the changes to `prometheus.yml` and `compose.yaml`: the next lab adds SLO rules next to them. When you finish for the day, run `docker compose down` and stop the Codespace at **github.com/codespaces** (the **...** menu next to it, then **Stop codespace**) so it doesn't use your free hours.
