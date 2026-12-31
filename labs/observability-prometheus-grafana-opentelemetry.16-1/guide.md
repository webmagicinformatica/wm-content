# Lab: Capstone: the fully observed shop

**Goal**: prove that your `obs-lab` stack is complete and reproducible: start it from nothing with one command, check every signal and every link with a script, give the alerts a runbook, break the app on purpose and time how long it takes you to find the cause, then publish the folder as a portfolio piece.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 60 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder, with the Compose stack running (if you came from the Kubernetes labs, run `docker compose start` first). Everything you built over the previous labs is in this folder:

```text
obs-lab/
  compose.yaml            the whole stack
  app/                    shop and inventory (Flask, OpenTelemetry, Prometheus client, Pyroscope)
  prometheus/             scrape config, rules (recording, alerts, SLO) and rule tests
  alertmanager/ webhook/  alert routing and a receiver that prints notifications
  otel/                   the Collector: traces, metrics and logs pipelines
  tempo/ loki/ alloy/     trace storage, log storage and the log agent
  mimir/                  long-term metrics through remote write
  grafana/                data sources with links, and the Shop RED dashboard
  k8s/                    the Kubernetes version of the app
```

## Step 1: Write a check script

A checklist you run by hand gets skipped. Turn it into a script.

Create `check.sh`:

```bash
#!/usr/bin/env bash
# Checks that every part of the obs-lab stack is up and receiving data.
# Run it from the obs-lab folder: ./check.sh
# If you changed Grafana's admin password: GRAFANA_AUTH=admin:yourpassword ./check.sh
ok=0; bad=0
check() {  # check "description" command...
  if "${@:2}" >/dev/null 2>&1; then echo "OK    $1"; ok=$((ok+1)); else echo "FAIL  $1"; bad=$((bad+1)); fi
}
prom() { curl -sf localhost:9090/api/v1/query --data-urlencode "query=$1" | jq -e '.data.result | length > 0'; }
since=$(( $(date +%s) - 900 ))
auth=${GRAFANA_AUTH:-admin:admin}

check "Prometheus: every target is up"          sh -c "curl -sf localhost:9090/api/v1/targets | jq -e '[.data.activeTargets[].health] | all(. == \"up\")'"
check "Prometheus: recording rules have data"   prom 'service:shop_requests:rate5m'
check "Prometheus: SLO rules have data"         prom 'slo:checkout_errors:ratio_rate1h'
check "Prometheus: OTLP metrics arrive"         prom 'shop_items_sold_total'
check "Prometheus: exemplars are stored"        sh -c "curl -sf localhost:9090/api/v1/query_exemplars --data-urlencode 'query=http_server_request_duration_seconds_bucket' -d start=$since -d end=$(date +%s) | jq -e '.data | length > 0'"
check "Alertmanager: ready"                     curl -sf localhost:9093/-/ready
check "Loki: shop logs with trace ids"          sh -c "curl -sf -G localhost:3100/loki/api/v1/query_range --data-urlencode 'query={service_name=\"shop\"} | trace_id != \"\"' --data-urlencode limit=1 | jq -e '.data.result | length > 0'"
check "Loki: container logs from Alloy"         sh -c "curl -sf -G localhost:3100/loki/api/v1/label/service_name/values | jq -e '.data | index(\"prometheus\")'"
check "Tempo: shop traces"                      sh -c "curl -sf -G localhost:3200/api/search --data-urlencode 'q={ resource.service.name = \"shop\" }' -d limit=1 | jq -e '.traces | length > 0'"
check "Pyroscope: shop profiles"                sh -c "curl -sf -X POST localhost:4040/querier.v1.QuerierService/LabelValues -H 'content-type: application/json' -d '{\"name\":\"service_name\"}' | jq -e '.names | index(\"shop\")'"
check "Mimir: shop metrics via remote write"    sh -c "curl -sf localhost:9009/prometheus/api/v1/query --data-urlencode 'query=shop_requests_total' | jq -e '.data.result | length > 0'"
check "Grafana: every data source is healthy"   sh -c "for uid in prometheus tempo loki pyroscope mimir; do curl -sf -u $auth localhost:3000/api/datasources/uid/\$uid/health | jq -e '.status == \"OK\"' || exit 1; done"
check "Grafana: Shop RED dashboard provisioned" sh -c "curl -sf -u $auth localhost:3000/api/dashboards/uid/shop-red | jq -e '.dashboard.panels | length >= 6'"

echo "$ok passed, $bad failed"
[ "$bad" -eq 0 ]
```

Each line asks one component's API a question that only has a good answer when data is flowing: targets up, recorded series present, exemplars stored, logs with trace ids, traces, profiles, metrics in Mimir, healthy Grafana data sources and the provisioned dashboard. Make it executable and run it:

```bash
chmod +x check.sh
./check.sh
```

You see 13 lines starting with `OK` and `13 passed, 0 failed`. If you changed Grafana's admin password in an earlier lab, run it as `GRAFANA_AUTH=admin:yourpassword ./check.sh`. If a line fails, the description tells you which lab's part to look at.

## Step 2: Start from nothing

A stack you can only run on the machine where you built it isn't finished. Remove every container and anonymous volume, then bring it all back with one command:

```bash
docker compose down -v
docker compose up -d --build
```

Wait two minutes for the services to start and data to arrive, then run `./check.sh` again. All 13 checks pass: data sources, dashboards and rules came back from files, with nothing clicked in a UI.

If you created anything in a UI during earlier labs, for example a Grafana-managed alert rule, it is gone now. That is the lesson of provisioning: what isn't in a file doesn't survive a rebuild.

## Step 3: Give the alerts a runbook

An alert at three in the morning should say what to do first.

Create `RUNBOOK.md`:

```markdown
# Shop runbook

## Checkout error budget

Alerts: `CheckoutErrorBudgetFastBurn`, `CheckoutErrorBudgetSlowBurn` (SLO: 99% of checkouts succeed over 30 days).

1. Open Grafana > Dashboards > Shop > Shop RED. Check the burn rate panel: how fast, since when.
2. In Explore (Prometheus), split errors by service, route and code:
   `sum by (service, route, code) (rate(shop_requests_total[5m]))`.
   A 503 from the shop means the inventory call failed or timed out.
3. In Explore (Tempo), find failing checkouts:
   `{ resource.service.name = "shop" && status = error }`. Open one trace and find the first span with an error or a long duration.
4. From that span, open Related logs to read the error message.
5. If the cause is a recent change, roll it back. Watch the 5-minute burn rate drop below 1.

## Target down

Alert: `ShopTargetDown`. Run `docker compose ps` and `docker compose logs <service>`; restart with `docker compose up -d <service>`.
```

Replace the whole of `prometheus/rules/shop-slo.yml` with this version, which adds a `runbook` annotation to both burn-rate alerts:

```yaml
groups:
  - name: shop-slo
    interval: 30s
    rules:
      # SLI: the share of checkouts that fail, over four windows.
      - record: slo:checkout_errors:ratio_rate5m
        expr: |
          (sum(rate(shop_requests_total{service="shop", route="/checkout", code=~"5.."}[5m])) or vector(0))
            /
          sum(rate(shop_requests_total{service="shop", route="/checkout"}[5m]))
      - record: slo:checkout_errors:ratio_rate30m
        expr: |
          (sum(rate(shop_requests_total{service="shop", route="/checkout", code=~"5.."}[30m])) or vector(0))
            /
          sum(rate(shop_requests_total{service="shop", route="/checkout"}[30m]))
      - record: slo:checkout_errors:ratio_rate1h
        expr: |
          (sum(rate(shop_requests_total{service="shop", route="/checkout", code=~"5.."}[1h])) or vector(0))
            /
          sum(rate(shop_requests_total{service="shop", route="/checkout"}[1h]))
      - record: slo:checkout_errors:ratio_rate6h
        expr: |
          (sum(rate(shop_requests_total{service="shop", route="/checkout", code=~"5.."}[6h])) or vector(0))
            /
          sum(rate(shop_requests_total{service="shop", route="/checkout"}[6h]))

      # SLO: 99% of checkouts succeed over 30 days, so the error budget is 1%.
      - alert: CheckoutErrorBudgetFastBurn
        expr: |
          slo:checkout_errors:ratio_rate1h > (14.4 * 0.01)
            and
          slo:checkout_errors:ratio_rate5m > (14.4 * 0.01)
        for: 2m
        labels:
          severity: page
          team: shop
        annotations:
          summary: "Checkout is burning its error budget 14.4 times too fast"
          description: "{{ $value | humanizePercentage }} of checkouts failed over the last hour. At this rate the 30-day budget is gone in about two days."
          runbook: "RUNBOOK.md, section Checkout error budget: open Shop RED, split errors by route and code, then find failing traces in Tempo."

      - alert: CheckoutErrorBudgetSlowBurn
        expr: |
          slo:checkout_errors:ratio_rate6h > (6 * 0.01)
            and
          slo:checkout_errors:ratio_rate30m > (6 * 0.01)
        for: 15m
        labels:
          severity: page
          team: shop
        annotations:
          summary: "Checkout is burning its error budget 6 times too fast"
          description: "{{ $value | humanizePercentage }} of checkouts failed over the last 6 hours. At this rate the 30-day budget is gone in five days."
          runbook: "RUNBOOK.md, section Checkout error budget: open Shop RED, split errors by route and code, then find failing traces in Tempo."
```

Run the rule tests:

```bash
docker compose exec prometheus sh -c 'cd /etc/prometheus && promtool test rules tests/*.yml'
```

The SLO test fails. The expected annotations in the test don't include `runbook`, and `promtool` compares annotations exactly. That is useful: a test notices any change to what an alert says. Replace the whole of `prometheus/tests/shop-slo-test.yml` with this version, which expects the new annotation:

```yaml
rule_files:
  - ../rules/shop-slo.yml

evaluation_interval: 30s

tests:
  # Half of all checkouts fail: the fast-burn alert fires, the slow one is still pending.
  - interval: 1m
    input_series:
      - series: 'shop_requests_total{service="shop", route="/checkout", code="200"}'
        values: "0+30x60"
      - series: 'shop_requests_total{service="shop", route="/checkout", code="500"}'
        values: "0+30x60"
    alert_rule_test:
      - eval_time: 10m
        alertname: CheckoutErrorBudgetFastBurn
        exp_alerts:
          - exp_labels:
              severity: page
              team: shop
            exp_annotations:
              summary: "Checkout is burning its error budget 14.4 times too fast"
              description: "50% of checkouts failed over the last hour. At this rate the 30-day budget is gone in about two days."
              runbook: "RUNBOOK.md, section Checkout error budget: open Shop RED, split errors by route and code, then find failing traces in Tempo."
      - eval_time: 10m
        alertname: CheckoutErrorBudgetSlowBurn
        exp_alerts: []

  # A healthy shop: 1 failure in 200 checkouts is within budget, so nothing fires.
  - interval: 1m
    input_series:
      - series: 'shop_requests_total{service="shop", route="/checkout", code="200"}'
        values: "0+199x60"
      - series: 'shop_requests_total{service="shop", route="/checkout", code="500"}'
        values: "0+1x60"
    alert_rule_test:
      - eval_time: 30m
        alertname: CheckoutErrorBudgetFastBurn
        exp_alerts: []
      - eval_time: 30m
        alertname: CheckoutErrorBudgetSlowBurn
        exp_alerts: []
```

Run the tests again (both files print `SUCCESS`) and reload Prometheus:

```bash
docker compose exec prometheus sh -c 'cd /etc/prometheus && promtool test rules tests/*.yml'
curl -s -X POST localhost:9090/-/reload
```

In Prometheus, open **Alerts** and expand `CheckoutErrorBudgetFastBurn`: the `runbook` annotation is shown with the summary and description. Alertmanager passes it on to every notification.

## Step 4: Break something and time yourself

Ask someone else to do this part if you can, without telling you what they did. Otherwise, pick one of these and do it yourself:

- Stop the inventory service: `docker compose stop inventory`.
- Bring back the planted fault: add `PLANTED_FAULT: "true"` to the inventory's environment in `compose.yaml` and run `docker compose up -d inventory`.
- Make the shop fail: add `ERROR_RATE: "0.5"` to the shop's environment instead of `"0.002"` and run `docker compose up -d shop`.

Note the time, then investigate with the order from the investigation lab and your runbook: the alert (watch `docker compose logs -f webhook`), the dashboard, metrics split by route and code, a trace, its logs. Stop the clock when you can name the cause.

As a reference, stopping inventory makes `ShopTargetDown` fire in under a minute, and `./check.sh` reports a failed target. A fault you can find in under five minutes means your telemetry works; if it took longer, write down what you were missing and add it: a panel, an alert, a label, a log field.

Undo the change and run `./check.sh` until all checks pass again.

## Step 5: Write a README and publish

Create `README.md`:

````markdown
# obs-lab: a fully observed two-service shop

A Flask shop and inventory service with metrics, logs, traces and profiles, and the open-source
stack to store and explore them: Prometheus, Alertmanager, Grafana, the OpenTelemetry Collector,
Tempo, Loki with Alloy, Pyroscope and Mimir. Everything is configured from files in this folder.

## Run it

```bash
docker compose up -d --build
./check.sh
```

Grafana: http://localhost:3000 (admin / admin). Prometheus: http://localhost:9090.

## What is where

| Folder | What it holds |
| --- | --- |
| `app/` | The shop and inventory services (one `app.py`, `ROLE` picks the service) |
| `prometheus/` | Scrape configuration, recording, alerting and SLO rules, and their tests |
| `alertmanager/`, `webhook/` | Alert routing and a receiver that prints notifications |
| `otel/` | The Collector: one pipeline each for traces, metrics and logs |
| `tempo/`, `loki/`, `alloy/`, `mimir/` | Trace, log and long-term metric storage, and the log agent |
| `grafana/` | Data sources with links between them, and the Shop RED dashboard |
| `k8s/` | The same app on Kubernetes with kube-prometheus-stack and the OpenTelemetry Operator |

## Alerts and runbook

See `RUNBOOK.md`. Test the rules with:

```bash
docker compose exec prometheus sh -c 'cd /etc/prometheus && promtool test rules tests/*.yml'
```
````

Then put the folder in a Git repository on your own GitHub account:

1. Initialise the repository and make the first commit:

```bash
git init -b main
git add .
git commit -m "Observability lab: a fully observed two-service shop"
```

2. Publish it:
   - **In VS Code (including a Codespace)**: open **Source Control** and select **Publish Branch**, then choose a private or public repository named `obs-lab`.
   - **With the GitHub CLI on your computer**: `gh repo create obs-lab --private --source=. --push`.

The repository contains only configuration and code, no passwords other than the lab's default Grafana `admin`. Before you share any repository, check it for real secrets.

## Check your work

- `docker compose down -v` followed by `docker compose up -d --build` brings everything back, and `./check.sh` prints `13 passed, 0 failed`.
- `promtool test rules tests/*.yml` passes, and the burn-rate alerts show a `runbook` annotation.
- You broke something, found the cause from the telemetry, and noted how long it took.
- `obs-lab` is in a repository on your GitHub account with a README.

## Clean up

Run `docker compose down -v` when you have finished, and stop or delete the Codespace. Your work is safe in your GitHub repository.
