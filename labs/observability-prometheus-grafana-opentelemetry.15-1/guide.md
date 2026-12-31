# Lab: SLOs and multi-window burn-rate alerts for the shop

**Goal**: define a 99% availability SLO for checkout, record its error ratio over four windows, write fast-burn and slow-burn alerts, prove them with `promtool test rules`, watch the fast-burn alert fire during an outage and clear after the fix, and add SLO panels to the dashboard.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer, half in the terminal and half in Prometheus and Grafana. About 35 minutes, of which 15 are waiting for alerts. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder from the Mimir lab. The SLO in this lab: **99% of checkouts succeed, measured over 30 days**. The error budget is the other 1%.

## Step 1: Make the shop healthy first

An SLO should describe a service that normally meets it. Today the shop and inventory each fail about 2% of requests on purpose, so about 4% of checkouts fail: four times the budget, all the time. A team would fix that before agreeing to 99%.

You will stand in for those fixes by setting `ERROR_RATE` to `0.002` for both services in Step 4. With that, about 0.4% of checkouts fail, well inside the budget.

## Step 2: Record the SLI over four windows

The SLI (service level indicator) is the share of checkouts that fail. Burn-rate alerts compare it over a long and a short window, so you need it over 5 minutes, 30 minutes, 1 hour and 6 hours.

Create `prometheus/rules/shop-slo.yml`:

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
```

How to read the alerts:

- `or vector(0)` counts zero failures when there are none yet. A service that has just started has no `5..` series at all, and without this the recorded ratio would be empty instead of 0.
- A **burn rate** is the error ratio divided by the budget. A burn rate of 1 spends the budget exactly over 30 days. At 14.4, two percent of a month's budget goes in one hour, and the whole budget in about two days.
- **Fast burn**: the ratio is above 14.4% (14.4 times the 1% budget) over the last hour **and** over the last 5 minutes. The long window makes sure the problem is big enough to matter; the short window makes the alert clear quickly once the problem is fixed.
- **Slow burn**: above 6% over 6 hours and over 30 minutes, which catches a smaller leak that would still empty the budget in five days.
- **`for`**: the long window already proves the burn has lasted, so the classic multi-window alerts use no `for` at all. Here a short `for: 2m` keeps a single evaluation from paging anyone, and the slow pair's `for: 15m` is a deliberate extra guard against a brief spike inside the 30-minute window. Both are choices, not requirements.
- Both page. A third, slower pair (1 times the budget over 3 days and 6 hours) usually opens a ticket instead; this lab leaves it out because a lab stack doesn't run for days.
- The SLI counts only `/checkout` on the shop, the request users care about. The home page never fails and would dilute the ratio.

## Step 3: Test the alerts with promtool

Alerts that fire only during real incidents are hard to trust. `promtool test rules` feeds made-up series into your rules and checks what fires.

Create `prometheus/tests/shop-slo-test.yml`:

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

- The first test sends 30 successful and 30 failed checkouts a minute. After 10 minutes the fast-burn alert must be firing with exactly these labels and annotations, and the slow-burn alert must not be firing yet (it is still in its 15-minute `for` period).
- The second test sends one failure in 200 checkouts, a healthy shop: after 30 minutes nothing may fire.

Check the rules and run both test files:

```bash
docker compose exec prometheus sh -c 'cd /etc/prometheus && promtool check rules rules/shop-slo.yml && promtool test rules tests/shop-slo-test.yml tests/shop-recording-test.yml'
```

You see `SUCCESS: 6 rules found` and `SUCCESS` for each test file. To see a test catch a mistake, change `(14.4 * 0.01)` to `(0.4 * 0.01)` in the fast-burn expression and run the tests again: the healthy test fails with `FAILED`, because an alert at 0.4% would page on normal traffic. Change it back and run them once more.

## Step 4: Load the rules and the healthier shop

Replace the whole of `compose.yaml` with this version. Both services get `ERROR_RATE: "0.002"`:

```yaml
services:
  prometheus:
    image: prom/prometheus:v3.17.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --web.enable-lifecycle
      - --web.enable-otlp-receiver
      - --enable-feature=exemplar-storage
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
  tempo:
    image: grafana/tempo:3.1.2
    command: ["-config.file=/etc/tempo.yaml"]
    volumes:
      - ./tempo/tempo.yaml:/etc/tempo.yaml:ro
    ports:
      - "3200:3200"
  loki:
    image: grafana/loki:3.7.11
    command: ["-config.file=/etc/loki/loki.yaml"]
    volumes:
      - ./loki/loki.yaml:/etc/loki/loki.yaml:ro
    ports:
      - "3100:3100"
  alloy:
    image: grafana/alloy:v1.23.0
    command:
      - run
      - --server.http.listen-addr=0.0.0.0:12345
      - --storage.path=/var/lib/alloy/data
      - /etc/alloy/config.alloy
    volumes:
      - ./alloy/config.alloy:/etc/alloy/config.alloy:ro
      - /var/run/docker.sock:/var/run/docker.sock:ro
    ports:
      - "12345:12345"
  mimir:
    image: grafana/mimir:3.2.7
    command: ["-config.file=/etc/mimir.yaml", "-target=all"]
    volumes:
      - ./mimir/mimir.yaml:/etc/mimir.yaml:ro
    ports:
      - "9009:9009"
  pyroscope:
    image: grafana/pyroscope:2.5.1
    ports:
      - "4040:4040"
  otel-collector:
    image: otel/opentelemetry-collector-contrib:0.167.0
    command: ["--config=/etc/otelcol-contrib/config.yaml"]
    volumes:
      - ./otel/collector.yaml:/etc/otelcol-contrib/config.yaml:ro
    ports:
      - "4317:4317"
      - "4318:4318"
  shop:
    build: ./app
    environment:
      ROLE: shop
      ERROR_RATE: "0.002"
      OTEL_SERVICE_NAME: shop
      OTEL_TRACES_EXPORTER: otlp
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
      OTEL_EXPORTER_OTLP_PROTOCOL: http/protobuf
      OTEL_METRICS_EXPORTER: otlp
      OTEL_METRIC_EXPORT_INTERVAL: "10000"
      OTEL_LOGS_EXPORTER: otlp
      OTEL_SEMCONV_STABILITY_OPT_IN: http
    ports:
      - "8080:8080"
  inventory:
    build: ./app
    environment:
      ROLE: inventory
      ERROR_RATE: "0.002"
      OTEL_SERVICE_NAME: inventory
      OTEL_TRACES_EXPORTER: otlp
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
      OTEL_EXPORTER_OTLP_PROTOCOL: http/protobuf
      OTEL_METRICS_EXPORTER: otlp
      OTEL_METRIC_EXPORT_INTERVAL: "10000"
      OTEL_LOGS_EXPORTER: otlp
      OTEL_SEMCONV_STABILITY_OPT_IN: http
  loadgen:
    image: curlimages/curl:8.17.0
    entrypoint: ["sh", "-c", "while true; do curl -s -o /dev/null http://shop:8080/checkout; curl -s -o /dev/null http://shop:8080/; sleep 0.5; done"]
```

Recreate the services and reload Prometheus:

```bash
docker compose up -d shop inventory
curl -s -X POST localhost:9090/-/reload
```

Open **Alerts** in Prometheus: `CheckoutErrorBudgetFastBurn` and `CheckoutErrorBudgetSlowBurn` are listed as inactive.

## Step 5: Add SLO panels to the dashboard

Replace the whole of `grafana/dashboards/shop-red.json` with this version, which adds a second row of three panels:

```json
{
  "uid": "shop-red",
  "title": "Shop RED",
  "tags": [
    "shop",
    "red"
  ],
  "timezone": "browser",
  "refresh": "10s",
  "time": {
    "from": "now-30m",
    "to": "now"
  },
  "schemaVersion": 41,
  "templating": {
    "list": [
      {
        "name": "service",
        "label": "Service",
        "type": "query",
        "datasource": {
          "type": "prometheus",
          "uid": "prometheus"
        },
        "query": {
          "query": "label_values(shop_requests_total, service)",
          "refId": "service"
        },
        "refresh": 2,
        "includeAll": true,
        "multi": true,
        "current": {
          "text": "All",
          "value": "$__all"
        }
      }
    ]
  },
  "panels": [
    {
      "id": 1,
      "type": "timeseries",
      "title": "Requests per second",
      "gridPos": {
        "x": 0,
        "y": 0,
        "w": 8,
        "h": 8
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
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
      "gridPos": {
        "x": 8,
        "y": 0,
        "w": 8,
        "h": 8
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit",
          "thresholds": {
            "mode": "absolute",
            "steps": [
              {
                "color": "green",
                "value": null
              },
              {
                "color": "red",
                "value": 0.1
              }
            ]
          },
          "custom": {
            "thresholdsStyle": {
              "mode": "line"
            }
          }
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
      "title": "Latency p95 (seconds)",
      "gridPos": {
        "x": 16,
        "y": 0,
        "w": 8,
        "h": 8
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "targets": [
        {
          "refId": "A",
          "expr": "histogram_quantile(0.95, sum by (service, le) (rate(shop_request_duration_seconds_bucket{service=~\"$service\"}[$__rate_interval])))",
          "legendFormat": "{{service}}"
        }
      ]
    },
    {
      "id": 4,
      "type": "stat",
      "title": "Checkout availability (1h)",
      "gridPos": {
        "x": 0,
        "y": 8,
        "w": 8,
        "h": 6
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit",
          "decimals": 2,
          "thresholds": {
            "mode": "absolute",
            "steps": [
              {
                "color": "red",
                "value": null
              },
              {
                "color": "green",
                "value": 0.99
              }
            ]
          }
        },
        "overrides": []
      },
      "options": {
        "colorMode": "background",
        "graphMode": "area",
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ]
        }
      },
      "targets": [
        {
          "refId": "A",
          "expr": "1 - slo:checkout_errors:ratio_rate1h",
          "legendFormat": "availability"
        }
      ]
    },
    {
      "id": 5,
      "type": "stat",
      "title": "Error budget left at the 6h burn rate",
      "gridPos": {
        "x": 8,
        "y": 8,
        "w": 8,
        "h": 6
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit",
          "decimals": 0,
          "min": -1,
          "max": 1,
          "thresholds": {
            "mode": "absolute",
            "steps": [
              {
                "color": "red",
                "value": null
              },
              {
                "color": "orange",
                "value": 0
              },
              {
                "color": "green",
                "value": 0.5
              }
            ]
          }
        },
        "overrides": []
      },
      "options": {
        "colorMode": "background",
        "graphMode": "none",
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ]
        }
      },
      "targets": [
        {
          "refId": "A",
          "expr": "1 - slo:checkout_errors:ratio_rate6h / 0.01",
          "legendFormat": "budget left"
        }
      ]
    },
    {
      "id": 6,
      "type": "timeseries",
      "title": "Burn rate (1 = spending the budget exactly over 30 days)",
      "gridPos": {
        "x": 16,
        "y": 8,
        "w": 8,
        "h": 6
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "fieldConfig": {
        "defaults": {
          "unit": "none",
          "thresholds": {
            "mode": "absolute",
            "steps": [
              {
                "color": "green",
                "value": null
              },
              {
                "color": "red",
                "value": 14.4
              }
            ]
          },
          "custom": {
            "thresholdsStyle": {
              "mode": "line"
            }
          }
        },
        "overrides": []
      },
      "targets": [
        {
          "refId": "A",
          "expr": "slo:checkout_errors:ratio_rate5m / 0.01",
          "legendFormat": "5m"
        },
        {
          "refId": "B",
          "expr": "slo:checkout_errors:ratio_rate1h / 0.01",
          "legendFormat": "1h"
        }
      ]
    }
  ]
}
```

- **Checkout availability (1h)**: `1 - slo:checkout_errors:ratio_rate1h`, green at 99% and above.
- **Error budget left at the 6h burn rate**: how much of the budget would remain if the last six hours were the whole month. A real setup computes this over the full 30 days; the lab stack hasn't been running that long.
- **Burn rate**: the 5-minute and 1-hour burn rates, with a red line at 14.4.

The dashboard provider reads the file within about 30 seconds. Open **Dashboards** > **Shop** > **Shop RED** and look at the new row.

## Step 6: Cause an outage and watch the alerts

1. In `compose.yaml`, change the shop's `ERROR_RATE` from `"0.002"` to `"1.0"`: every checkout now fails. Recreate it with `docker compose up -d shop` and note the time.
2. Follow the webhook receiver in a second terminal: `docker compose logs -f webhook`.
3. Watch the **Burn rate** panel and the **Alerts** page:
   - The 5-minute burn rate jumps above 14.4 within a minute or two. The 1-hour line climbs slowly, because one bad minute is a small part of an hour.
   - `ShopHighErrorRatio`, the simple alert from the alerting lab, fires first, after about three minutes.
   - After seven to nine minutes (sooner if Prometheus has run for less than an hour) the 1-hour ratio crosses 14.4% and `CheckoutErrorBudgetFastBurn` turns **Pending**; two minutes later it is **Firing** and the webhook prints it with `severity: page`.
   - `CheckoutErrorBudgetSlowBurn` turns **Pending** too, but needs 15 minutes of sustained burn to fire.
4. Fix the outage: set the shop's `ERROR_RATE` back to `"0.002"` and run `docker compose up -d shop`.
5. About five minutes later the fast-burn alert clears, even though the 1-hour ratio is still high. That is the short window at work: without it, the alert would keep paging for most of an hour after the fix.

The slow-burn alert may still fire some minutes after the fix, because its short window is 30 minutes long. Once the 30-minute ratio drops below 6% it clears.

Look at the **Error budget left** panel: it has dropped below zero, to around -150% or lower. Ten minutes of full outage in a 6-hour window is an error ratio of almost 3%, and at that rate the whole month's budget would already be gone. That is the conversation an SLO makes possible: not "were there errors?" but "how much of our reliability budget did this cost?"

## Check your work

- `promtool test rules` passes both test files.
- During the outage, `CheckoutErrorBudgetFastBurn` fired and reached the webhook receiver, and it cleared a few minutes after the fix.
- The Shop RED dashboard shows availability, budget left and burn rate panels.

## Clean up

Make sure both services have `ERROR_RATE: "0.002"` in `compose.yaml` and have been recreated. Keep the SLO rules for the next labs. When you stop for the day, run `docker compose down` and stop the Codespace.
