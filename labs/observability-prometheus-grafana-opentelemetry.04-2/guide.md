# Lab: Recording rules for the shop's RED metrics

**Goal**: turn the three queries from the PromQL drill (request rate, error ratio and p95 latency per service) into recording rules with good names, load them into Prometheus, and prove one of them with a `promtool` unit test.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 25 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running.

## Step 1: Write the recording rules

Make folders for rules and their tests:

```bash
mkdir -p prometheus/rules prometheus/tests
```

Create `prometheus/rules/shop-recording.yml`:

```yaml
groups:
  - name: shop-red
    interval: 15s
    rules:
      - record: service:shop_requests:rate5m
        expr: sum by (service) (rate(shop_requests_total[5m]))

      - record: service:shop_errors:ratio_rate5m
        expr: |
          sum by (service) (rate(shop_requests_total{code=~"5.."}[5m]))
          /
          sum by (service) (rate(shop_requests_total[5m]))

      - record: service:shop_latency_seconds:p95_5m
        expr: histogram_quantile(0.95, sum by (service, le) (rate(shop_request_duration_seconds_bucket[5m])))
```

- A rule file holds **groups**; the rules in a group are evaluated in order, every `interval` (here 15 seconds; without it the global `evaluation_interval` applies).
- Each name follows the convention `level:metric:operations`: the labels the result keeps (`service`), the metric it comes from, and what was done to it (`rate5m`, `ratio_rate5m`, `p95_5m`). Anyone reading `service:shop_errors:ratio_rate5m` knows what it holds without opening the file.
- `expr: |` starts a multi-line expression in YAML.

## Step 2: Load the rule files

Replace the whole of `prometheus/prometheus.yml` with this version, which adds `rule_files`:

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
```

`rules/*.yml` is relative to the folder of `prometheus.yml`, so it loads every `.yml` file in `prometheus/rules`.

Check both files, then reload:

```bash
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
docker compose exec prometheus promtool check rules /etc/prometheus/rules/shop-recording.yml
curl -X POST localhost:9090/-/reload
```

The first check reports `SUCCESS: 1 rule files found`, the second `SUCCESS: 3 rules found`.

## Step 3: Read the rules in Prometheus

1. Open Prometheus (port 9090) and select **Status > Rule health** (called **Rules** in some versions). The group `shop-red` lists three rules, each with the health **OK** and the time of its last evaluation.
2. In **Query**, run each recorded series:

```promql
service:shop_requests:rate5m
```

```promql
service:shop_errors:ratio_rate5m
```

```promql
service:shop_latency_seconds:p95_5m
```

Each returns one series per service, with only the `service` label: the `sum by` removed the others.

3. Compare one with the raw query. Run the long error-ratio expression from the PromQL drill and the recorded name side by side on the **Graph** tab: the lines match. The recorded version is a stored series, so a dashboard reading it does no heavy work at query time, and a long time range loads quickly.

Recorded series start when the rule starts: there is no history from before you loaded the rule.

## Step 4: Unit-test a rule with promtool

`promtool test rules` runs your rules against made-up input series and checks the result, without touching the running server.

Create `prometheus/tests/shop-recording-test.yml`:

```yaml
rule_files:
  - ../rules/shop-recording.yml

evaluation_interval: 1m

tests:
  - interval: 1m
    input_series:
      - series: 'shop_requests_total{service="shop", code="200"}'
        values: '0+45x10'
      - series: 'shop_requests_total{service="shop", code="500"}'
        values: '0+15x10'
    promql_expr_test:
      - expr: service:shop_requests:rate5m
        eval_time: 10m
        exp_samples:
          - labels: 'service:shop_requests:rate5m{service="shop"}'
            value: 1
      - expr: service:shop_errors:ratio_rate5m
        eval_time: 10m
        exp_samples:
          - labels: 'service:shop_errors:ratio_rate5m{service="shop"}'
            value: 0.25
```

- `input_series` describes counters with the expanding notation `start+increment x count`: `0+45x10` is 0, 45, 90 and so on, one sample per minute for 10 minutes. The shop serves 60 requests a minute, 15 of them errors.
- At 10 minutes, the request rate over 5 minutes is 60 per minute, which is **1** per second, and the error ratio is 15 out of 60, **0.25**.
- The numbers are chosen so the results are exact; a test comparing a value such as 0.1 can fail on the last decimal place of a floating-point division.

Run it inside the Prometheus container, from the tests folder:

```bash
docker compose exec -w /etc/prometheus/tests prometheus promtool test rules shop-recording-test.yml
```

It prints `SUCCESS`. Change `value: 0.25` to `0.3` and run it again to see how a failure looks: it shows the expected and the actual value. Change it back.

## Check your work

- **Status > Rule health** shows the three rules in `shop-red` with health **OK**.
- `service:shop_requests:rate5m`, `service:shop_errors:ratio_rate5m` and `service:shop_latency_seconds:p95_5m` return data for both services.
- `promtool test rules` prints `SUCCESS`.

## Clean up

Nothing to remove: the rules are used by later labs. Keep the `obs-lab` folder. When you stop for the day, run `docker compose down` and stop the Codespace.
