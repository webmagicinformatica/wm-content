# Recording rules: precompute queries and name them well

Your team dashboard has twelve panels, and each one sums request rates across hundreds of series over the last seven days. Every time someone opens it, Prometheus repeats the same heavy work, and the page takes a long time to load. A **recording rule** does that work once, at a regular interval, and stores the answer as a new time series. The dashboard then reads a few precomputed series instead.

## What a recording rule is

A recording rule is a PromQL expression that Prometheus evaluates on a schedule. The result is saved as a new series under a name you choose. You query it like any scraped metric, and it has its own history from the moment the rule started.

Rules live in **rule files**, YAML files that the Prometheus configuration lists under `rule_files`:

```yaml
# prometheus.yml (excerpt)
rule_files:
  - "/etc/prometheus/rules/*.yml"
```

## The rule file format

```yaml
groups:
  - name: http_requests
    interval: 1m
    rules:
      - record: job:http_requests:rate5m
        expr: sum by (job) (rate(http_requests_total[5m]))
      - record: job_path:http_requests:rate5m
        expr: sum by (job, path) (rate(http_requests_total[5m]))
        labels:
          team: web
```

- `groups`: the list of rule groups in the file.
- `name`: the group's name, unique within the file.
- `interval`: how often the group is evaluated. Leave it out to use the global `evaluation_interval`, which defaults to 1 minute.
- `rules`: the list of rules. A recording rule has `record` (the new series name, a valid metric name), `expr` (the PromQL expression) and optional `labels` to add or overwrite on the result.

Groups also accept a few optional keys, such as `labels` for the whole group and `limit` to cap how many series a rule may produce. Check the recording rules documentation for the full list.

## How rules are evaluated

- **Within a group, rules run in order**, one after the other, at the group's interval, all with the same evaluation time. So a later rule can use the series an earlier rule in the same group records.
- **Groups are independent**: each group runs on its own schedule, alongside the others. Put rules that depend on each other in the same group.
- If one evaluation takes longer than the interval, the next one is skipped, which leaves a gap in the recorded series. The counter `rule_group_iterations_missed_total` counts these, so you can alert on slow rule groups.

## Naming: level:metric:operations

The Prometheus documentation recommends names of the form `level:metric:operations`:

| Part | Meaning | In `job:http_requests:rate5m` |
|---|---|---|
| level | The labels the result keeps (its aggregation level) | `job` |
| metric | The original metric name, with `_total` removed when you apply `rate()` | `http_requests` |
| operations | What was applied, newest first | `rate5m` |

So `instance_path:requests:rate5m` keeps `instance` and `path`, and `path:requests:rate5m` keeps only `path`. A reader can tell what the series holds without opening the rule file. The colons are reserved for this purpose: don't use them in the names of metrics your code exposes.

## Rules for good recording rules

- **Keep the labels you need, aggregate away the rest.** Use `sum by (...)` or `sum without (...)` so the recorded series is small.
- **Rate first, then aggregate**, as in any query: `sum(rate(x[5m]))`, never `rate(sum(x))`.
- **Never take a rate of a rate.** A recorded rate is already per second. Aggregate it further with `sum`, not `rate`.
- **For ratios, aggregate the top and bottom separately, then divide.** Don't average ratios or averages.

## Where recording rules help

- **Faster dashboards**: panels read a few precomputed series.
- **SLO calculations**: error ratios over long windows are recorded once and reused by alerts and dashboards.
- **Federation**: a global Prometheus can pull only the aggregated series, such as everything matching `{__name__=~"job:.*"}`, from each local server.
- **Alerting rules**: alerts can use recorded series, so the alert expression stays short.

## Check and test before you reload

```bash
promtool check rules /etc/prometheus/rules/recording.yml
```

It prints `SUCCESS: 2 rules found` for the file above, or the line with the error. A reload only applies new rules when every rule file is valid.

You can also unit test rules with `promtool test rules` and a test file that feeds in made-up series:

```yaml
# recording_test.yml
rule_files:
  - recording.yml

evaluation_interval: 1m

tests:
  - interval: 1m
    input_series:
      - series: 'http_requests_total{job="api", instance="a", path="/"}'
        values: '0+60x10'
    promql_expr_test:
      - expr: job:http_requests:rate5m
        eval_time: 10m
        exp_samples:
          - labels: 'job:http_requests:rate5m{job="api"}'
            value: 1
```

The counter grows by 60 each minute, so the recorded rate is 1 per second. `promtool test rules recording_test.yml` prints `SUCCESS`.

After a reload, the rules page of the Prometheus web UI (in Prometheus 3: **Status > Rule health**, at `/rules`) lists every group and rule with its health, its last evaluation, how long it took, and any error.

## Try it

1. Save the rule file above as `rules/recording.yml` in a folder your Prometheus reads, and add it under `rule_files`.
2. Run `promtool check rules` on it.
3. Reload Prometheus and open **Status > Rule health**.
4. Query `job:http_requests:rate5m`. If you have no `http_requests_total` metric, change `expr` to use `prometheus_http_requests_total` and the record name to `job:prometheus_http_requests:rate5m`.
5. Clean up: remove the file, or keep it if you want the recorded series.

## Exam tips

- `level:metric:operations`: level is the labels kept, metric drops `_total` after `rate()`, operations is newest first.
- Rules in a group run in order with the same evaluation time; groups are evaluated independently.
- A recording rule needs `record` and `expr`; `labels` is optional.
- `promtool check rules` validates syntax; `promtool test rules` runs unit tests. In the Prometheus 3 UI, rules are under Status > Rule health.
- Record rates, then aggregate them; never take a rate of a recorded rate.

## Key terms

- **Recording rule**: a PromQL expression evaluated on a schedule and stored as a new series.
- **Rule group**: a named set of rules that runs in order at one interval.
- **Evaluation interval**: how often a group runs; `evaluation_interval` defaults to 1 minute.
- **promtool**: the Prometheus command-line tool that checks and tests configuration and rules.
