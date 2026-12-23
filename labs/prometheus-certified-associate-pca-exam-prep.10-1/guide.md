# Lab: Build a Grafana dashboard and SLO rules

**Goal:** connect Grafana to Prometheus, build a dashboard with `job` and `instance` variables, record the demo app's availability SLI, add a fast-burn SLO alert, and save the dashboard as JSON in your lab folder.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker). About 25 minutes. Free within the Codespaces monthly hours.

**Before you start:** continue in your `pca-lab` folder from the Alertmanager lab, with every service running:

```bash
cd pca-lab
docker compose up -d
docker compose ps
```

All services, including `prometheus`, `grafana`, `demo` and `alertmanager`, should show a status of `Up`.

## 1. Add the Prometheus data source

1. Open port **3000** (in a Codespace, the **Ports** tab, then the globe icon). Sign in as `admin`. If Grafana asks you to change the password, set a new one (a recreated Grafana container starts again from `admin`/`admin`).
2. In the left menu, open **Connections > Add new connection**, search for `Prometheus`, select it and click **Add new data source**.
3. **Name:** `Prometheus`. In **Connection**, **Prometheus server URL:** `http://prometheus:9090`. Grafana's server makes this call inside the Compose network, so use the service name, not `localhost`.
4. Under **Interval behaviour**, **Scrape interval:** `10s` (the interval your `prometheus.yml` uses).
5. Click **Save & test**. You should see "Successfully queried the Prometheus API."

## 2. Create the dashboard and its variables

1. Open **Dashboards > New > New dashboard**. The new dashboard opens in edit mode.
2. Add a variable with the **Add variable** icon at the top of the dashboard (or the **Add new element** icon in the sidebar, then **Variable**). Choose **Query**.
3. In the variable pane on the right, set **Name:** `job`. Under **Query options**, click **Open variable editor**. In the **Query Variable** window set **Target data source:** `Prometheus`, **Query type:** `Label values`, **Label:** `job`, **Metric:** `up`. Click **Preview**: you should see `blackbox`, `demo`, `node`, `prometheus` and `pushgateway` (Prometheus doesn't scrape Alertmanager in this lab, so there is no `alertmanager` job). Click **Close**.
4. Add a second **Query** variable (the **Add variable** icon next to the `job` picker), **Name:** `instance`. In its **Query Variable** window set **Query type:** `Label values`, **Label:** `instance`, **Metric:** `up`, and a **Label filters** row `job` `=` `$job`, then click **Close**. Back in the pane, under **Selection options**, turn on **Multi-value** and **Include All value**.

The classic text form of the two queries, if your editor offers **Classic query**, is `label_values(up, job)` and `label_values(up{job="$job"}, instance)`.

Pick `node` in the job picker: the instance list should show `node-exporter:9100` and `node-exporter-2:9100`. Pick `demo`: it should show `demo:8000`.

## 3. Add the panels

For each panel, open the **Add new element** icon (the **+** in the sidebar on the right), click the **Panel** card, then **Configure visualization** on the new panel. The query editor uses the `Prometheus` data source (pick it if Grafana asks); switch it from **Builder** to **Code** and paste the query. Set the title, visualization and options, then click **Back to dashboard**.

| Title | Visualization | Query | Options |
|---|---|---|---|
| Targets up | Stat | `up{job="$job", instance=~"$instance"}` | Legend: Custom `{{instance}}`; Thresholds: base red, `1` green |
| CPU busy % | Time series | `100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle", job="$job", instance=~"$instance"}[$__rate_interval])))` | Legend `{{instance}}`; Unit: Percent (0-100) |
| Demo request rate | Time series | `sum by (path) (rate(demo_requests_total[$__rate_interval]))` | Legend `{{path}}`; Unit: requests/sec (rps) |
| Demo p95 latency | Time series | `histogram_quantile(0.95, sum by (le) (rate(demo_request_duration_seconds_bucket[$__rate_interval])))` | Unit: seconds (s) |

The CPU panel shows data when the `node` job is selected; the multi-value `instance` variable is used with `=~`. Click **Save**, **Title:** `PCA lab`, then **Save** again.

## 4. Add the SLO rules

Create `prometheus/rules/slo.yml`. The demo app's SLO here is 99% of requests without a server error, so the error budget is 0.01 and the fast-burn threshold is 14.4 × 0.01 = 14.4% errors over both 1 hour and 5 minutes.

```yaml
groups:
  - name: demo-slo
    rules:
      - record: job:sli_availability:ratio_rate5m
        expr: |
          sum by (job) (rate(demo_requests_total{job="demo", code!~"5.."}[5m]))
          /
          sum by (job) (rate(demo_requests_total{job="demo"}[5m]))
      - record: job:sli_availability:ratio_rate1h
        expr: |
          sum by (job) (rate(demo_requests_total{job="demo", code!~"5.."}[1h]))
          /
          sum by (job) (rate(demo_requests_total{job="demo"}[1h]))
      - alert: DemoErrorBudgetFastBurn
        expr: |
          (1 - job:sli_availability:ratio_rate1h{job="demo"}) > (14.4 * 0.01)
          and
          (1 - job:sli_availability:ratio_rate5m{job="demo"}) > (14.4 * 0.01)
        labels:
          severity: page
        annotations:
          summary: "{{ $labels.job }} is burning its 99% error budget fast"
          description: "The error ratio over 1h is {{ $value | humanizePercentage }}, above the 14.4x burn-rate threshold."
```

`prometheus.yml` already loads every file in `/etc/prometheus/rules/`, so it needs no change. Check and reload:

```bash
docker compose exec prometheus promtool check rules /etc/prometheus/rules/slo.yml
curl -X POST localhost:9090/-/reload
```

`promtool` should print `SUCCESS: 3 rules found`. Open port **9090**, **Alerts**: `DemoErrorBudgetFastBurn` is listed as inactive (if you sent error traffic in the alerting lab in the last few minutes, it can be firing already; it turns inactive once those errors are more than 5 minutes old).

In Grafana, add one more panel: **Title:** `Demo availability SLI (5m)`, **Time series**, query `job:sli_availability:ratio_rate5m`, **Unit:** Percent (0.0-1.0), and save the dashboard.

## 5. Send traffic with errors

In a second terminal, send a mix of good and failing requests for about three minutes:

```bash
for i in $(seq 1 300); do
  curl -s -o /dev/null localhost:8000/
  curl -s -o /dev/null localhost:8000/error
  sleep 0.5
done
```

About half the requests return 500. Within a minute or two, the SLI panel falls towards 50%, and on the Prometheus **Alerts** page `DemoErrorBudgetFastBurn` turns **firing** (the rule has no `for`, so it goes straight to firing). It also appears in Alertmanager on port **9093**, under the `pager` receiver. `DemoHighErrorRatio` from the alerting lab also fires after its 2-minute `for`, in a separate group under the `default` receiver. When the loop ends and errors stop, the 5-minute ratio recovers first and the alert resolves within about five minutes, even though the 1-hour ratio stays high.

## 6. Export the dashboard

1. In Grafana, open the `PCA lab` dashboard, click **Export > Export as code**.
2. Open **Advanced options** and set **Model** to **Classic** (the default can be **V2 Resource**), keep **Format** as **JSON**, then click **Copy to clipboard**.
3. In the Codespace terminal, create the folder:

   ```bash
   mkdir -p grafana
   ```

4. Create the file `grafana/pca-lab.json` in the editor, paste the JSON and save it. Then check it is valid:

   ```bash
   python3 -m json.tool grafana/pca-lab.json > /dev/null && echo "valid JSON"
   ```

   The command prints `valid JSON`. Keeping the dashboard as a file means you can version it in Git or provision it into another Grafana.

## Check your work

- Switching the **job** picker changes the **instance** list, and the panels follow both.
- `job:sli_availability:ratio_rate5m` and `job:sli_availability:ratio_rate1h` return values in the Query page.
- `DemoErrorBudgetFastBurn` is listed on the **Alerts** page (and fired during the error traffic).
- `grafana/pca-lab.json` exists and is valid JSON.

## Clean up

This is the last lab in the series, so remove everything:

```bash
docker compose down -v
```

This stops and removes the containers and their volumes. If you want to keep your `pca-lab` files, download the folder first (right-click it in the Explorer, then **Download**). Then go to github.com/codespaces, open the **...** menu next to the Codespace and choose **Delete**, so it stops using your free monthly hours and storage.
