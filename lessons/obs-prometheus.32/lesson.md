# Alerting rules: expr, for, keep_firing_for, labels and annotations

A web server stops answering. Prometheus notices at the next scrape, because `up` for that target drops to 0. But a graph nobody is watching helps no one. An **alerting rule** turns that condition into an alert that Prometheus evaluates on every rule evaluation and hands to Alertmanager, which decides who gets told.

## Where alerting rules live

Alerting rules live in rule files, in the same `groups` structure as recording rules. The rule files are listed under `rule_files` in `prometheus.yml`, and every group is evaluated at the `evaluation_interval` (default 1m) unless the group sets its own `interval`.

```yaml
groups:
  - name: node-alerts
    rules:
      - alert: InstanceDown
        expr: up == 0
        for: 5m
        labels:
          severity: page
        annotations:
          summary: "Instance {{ $labels.instance }} is down"
          description: "{{ $labels.instance }} of job {{ $labels.job }} has been down for more than 5 minutes."
```

The fields:

| Field | What it does |
|---|---|
| `alert` | The alert's name. It becomes the `alertname` label. |
| `expr` | A PromQL expression. Every series it returns is an active alert. |
| `for` | How long the expression must keep returning a series before the alert fires. |
| `keep_firing_for` | How long the alert keeps firing after the expression stops returning it. |
| `labels` | Extra labels added to the alert, such as `severity`. Used for routing. |
| `annotations` | Longer text for people: summary, description, runbook link. Not used for identity. |

Check a rule file before you load it with `promtool check rules alerts.yml`.

## Inactive, pending and firing

An alert instance is always in one of three states:

- **Inactive**: the expression returns nothing for it.
- **Pending**: the expression returns it, but the `for` duration has not passed yet.
- **Firing**: the expression has returned it at every evaluation for at least the `for` duration.

With `for: 5m`, a target that is down for two minutes and comes back never fires; it goes from pending back to inactive. A rule without `for` fires on the first evaluation where the expression returns something. This is how `for` stops flapping: short blips stay pending.

`keep_firing_for` works at the other end. Without it, a firing alert resolves at the first evaluation where the expression is empty. With `keep_firing_for: 10m`, it keeps firing for 10 minutes after the condition was last true. That helps with conditions that clear for a moment and come back, and with gaps in data, so people don't get a "resolved" message followed by a new page.

## One rule, many alerts

The expression is a normal PromQL query, so it can return many series. **Each series is one alert instance.** If `up == 0` returns three targets, you get three `InstanceDown` alerts, each with its own labels: the series labels (`job`, `instance`) plus the rule's `labels` plus `alertname`.

Design the expression's labels on purpose. Aggregating with `sum by (job)` gives one alert per job; leaving `instance` in gives one per instance.

## Templating annotations

Annotations and labels are templates, using Go templating:

- `{{ $labels.instance }}`: a label of this alert instance.
- `{{ $value }}`: the value of the expression for this instance.
- `{{ $externalLabels.cluster }}`: an external label from the global config.
- Functions such as `humanize` (large numbers with unit prefixes), `humanizePercentage` (a ratio as a percentage) and `humanizeDuration` (seconds as a readable duration): `{{ $value | humanizePercentage }}`.

Put `$value` in annotations, not in labels. Labels identify the alert, so a label that changes with every evaluation would create a new alert each time.

## What Prometheus does with alerts

- For every pending or firing alert, Prometheus writes a series `ALERTS{alertname="...", alertstate="pending"}` or `alertstate="firing"`, with value 1. You can query it, for example `ALERTS{alertstate="firing"}`.
- `ALERTS_FOR_STATE` stores when each alert became active, so that after a restart Prometheus can restore the `for` timer.
- Firing alerts are sent to the Alertmanagers in the `alerting` block, and sent again regularly while they keep firing. When an alert resolves, Prometheus sends it to Alertmanager as resolved.
- The **Alerts** page in the web UI lists every rule with its state; the **Rule health** page (**Status > Rule health**) shows the rule groups and their last evaluation.

## Worked examples

```yaml
groups:
  - name: examples
    rules:
      - alert: HighErrorRatio
        expr: |
          sum by (job) (rate(http_requests_total{code=~"5.."}[5m]))
            / sum by (job) (rate(http_requests_total[5m])) > 0.05
        for: 10m
        labels:
          severity: page
        annotations:
          summary: "{{ $labels.job }} is failing {{ $value | humanizePercentage }} of requests"
      - alert: DiskFullIn4Hours
        expr: predict_linear(node_filesystem_avail_bytes{fstype!="tmpfs"}[6h], 4 * 3600) < 0
        for: 30m
        labels:
          severity: page
      - alert: CertificateExpiresSoon
        expr: probe_ssl_earliest_cert_expiry - time() < 86400 * 14
        for: 1h
        labels:
          severity: ticket
        annotations:
          summary: "Certificate for {{ $labels.instance }} expires in {{ $value | humanizeDuration }}"
```

## Unit testing alerts with promtool

`promtool test rules` feeds made-up series into your rules and checks which alerts fire at a given time. A test file for `InstanceDown`:

```yaml
rule_files:
  - alerts.yml
evaluation_interval: 1m
tests:
  - interval: 1m
    input_series:
      - series: 'up{job="node", instance="host1:9100"}'
        values: '1 1 0 0 0 0 0 0 0'
    alert_rule_test:
      - eval_time: 8m
        alertname: InstanceDown
        exp_alerts:
          - exp_labels:
              severity: page
              job: node
              instance: host1:9100
            exp_annotations:
              summary: "Instance host1:9100 is down"
              description: "host1:9100 of job node has been down for more than 5 minutes."
```

The target is down from minute 2, so at minute 8 the 5-minute `for` has passed and the alert is firing. Run `promtool test rules alerts_test.yml`; it prints `SUCCESS` when the expected alerts match.

## Try it

1. Save the `InstanceDown` group above as `alerts.yml` and the test as `alerts_test.yml` in one folder.
2. Run `promtool check rules alerts.yml`, then `promtool test rules alerts_test.yml`.
3. Change `eval_time` to `4m` and run the test again: it fails, because the alert is only pending then.
4. Delete the two files when you are done.

## Exam tips

- Pending means the expression is true but `for` has not passed; firing means it has. No `for` means firing on the first evaluation.
- `keep_firing_for` delays resolution after the condition clears; `for` delays firing.
- Every series the expression returns is a separate alert instance.
- `$labels` and `$value` are available in annotation templates; the `ALERTS` series shows pending and firing alerts.

## Key terms

- **Alerting rule**: a PromQL condition that produces alerts.
- **Pending**: active, but waiting for the `for` duration.
- **Firing**: active for at least the `for` duration and sent to Alertmanager.
- **Annotation**: descriptive text on an alert, such as a summary.
- **ALERTS**: the series Prometheus writes for pending and firing alerts.
