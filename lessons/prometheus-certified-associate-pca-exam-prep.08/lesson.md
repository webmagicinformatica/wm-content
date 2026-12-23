# Common PCA traps and how to avoid them

Most wrong answers on a multiple-choice exam are not random. They are built from the mistakes people really make: a sum before a rate, a missing label, a timer from the wrong component. If you know the traps, the wrong options start to look wrong straight away. Here are the ones that appear most often in Prometheus questions, each as a wrong form and the right one.

## Counters and rates

| Trap | Wrong | Right |
|---|---|---|
| Sum before rate | `rate(sum(http_requests_total)[5m:])` | `sum(rate(http_requests_total[5m]))` |
| Rate on a gauge | `rate(node_memory_MemAvailable_bytes[5m])` | `deriv(node_memory_MemAvailable_bytes[5m])` or `delta(...)` |
| irate in an alert | `irate(http_errors_total[5m]) > 10` | `rate(http_errors_total[5m]) > 10` |
| Raw counter on a graph | `http_requests_total` | `rate(http_requests_total[5m])` |

Why they matter:

- Summing first adds counters from several instances. When one instance restarts, its counter drops to zero, and the sum drops too; `rate()` can no longer see a clean reset, so the result is wrong.
- `rate()` assumes the value only goes up. A falling gauge looks like a counter reset and gives nonsense.
- `irate()` uses only the last two samples, so one spike can fire or clear an alert. Alerts need the smoother `rate()`.

## Histograms and quantiles

| Trap | Wrong | Right |
|---|---|---|
| Missing `le` | `histogram_quantile(0.95, sum by (job) (rate(x_bucket[5m])))` | `histogram_quantile(0.95, sum by (job, le) (rate(x_bucket[5m])))` |
| Averaging quantiles | `avg(x{quantile="0.99"})` across instances | A histogram, summed across instances, then `histogram_quantile` |

Summary quantiles are calculated inside each client, so an average of several p99 values is not the p99 of the whole fleet. When you need to aggregate across instances, choose a histogram. Choose a summary only when you need an accurate quantile from a single instance and never aggregate it.

## Alert timing and muting

Three settings in two different components are often swapped:

| Setting | Where | What it does |
|---|---|---|
| `for` | Prometheus alerting rule | How long the expression must stay true before the alert fires (pending until then) |
| `group_wait` | Alertmanager route | How long a new group waits before its first notification (default 30s) |
| `repeat_interval` | Alertmanager route | How long before an unchanged notification is sent again (default 4h) |

"The alert should only fire after ten minutes of errors" is a `for` question. "We get the same page every four hours" is a `repeat_interval` question.

Muting is the other pair:

- A **silence** is created by a person, in the UI or with `amtool`, for a fixed time.
- An **inhibition** is a rule in `alertmanager.yml`: while a source alert fires, matching target alerts are muted.

Both stop notifications only. The alert still exists and still shows in Prometheus.

## Labels and names

| Trap | Wrong | Right |
|---|---|---|
| High-cardinality label | `http_requests_total{user_id="83127"}` | `http_requests_total{route="/orders/:id"}` |
| Label value in the name | `http_requests_get_total` | `http_requests_total{method="GET"}` |
| Non-base unit | `request_latency_ms` | `request_duration_seconds` |
| Percent instead of ratio | `disk_used_percent` (0 to 100) | `disk_used_ratio` (0 to 1) |

Every distinct label value creates a series, and every series costs memory, so unbounded values such as user ids belong in logs or traces.

## The Pushgateway and push

The Pushgateway is for **service-level batch jobs** that finish before they can be scraped. It is not a way to turn Prometheus into a push system:

- Pushed metrics stay until deleted, so a dead job still looks alive.
- There is no `up` per pushing job.
- It is a single point of failure.

For host-level cron jobs, the node exporter's textfile collector is often better.

## Missing data, staleness and lookback

- An alert on `up{job="api"} == 0` never fires when the series is gone entirely. Add `absent(up{job="api"})`.
- **Staleness**: when a series disappears from a scrape, or its target goes away, Prometheus writes a staleness marker, and instant queries stop returning the series straight away.
- **Lookback**: when there is no marker, an instant query uses the latest sample up to 5 minutes old (the lookback delta).

## A worked example

A question asks: "An alert on CPU busy percent flaps every few minutes. What is the most likely cause?" Options include a short `group_wait`, `irate()` in the expression, a missing `for`, and a high `repeat_interval`. Two traps are present. `irate()` reacts to single spikes, and without `for` the alert fires on the first true evaluation. `group_wait` and `repeat_interval` change notifications, not whether the alert fires, so they can be eliminated first.

## Try it

1. In your lab, graph `sum(rate(process_cpu_seconds_total{job="node"}[5m]))`, the node exporter's own CPU counter, which starts again from zero when the process restarts. Restart the exporter with `docker compose restart node-exporter` and check that the graph shows no false drop or spike: `rate()` handles the counter reset.
2. Run `up{job="nope"} == 0` and `absent(up{job="nope"})` and compare the results.

## Exam tips

- Rate first, then aggregate; `rate()` and `increase()` only for counters.
- Keep `le` in `histogram_quantile` aggregations; never average summary quantiles.
- `for` is in Prometheus; `group_wait`, `group_interval` and `repeat_interval` are in Alertmanager.
- A silence is manual and timed; an inhibition is a rule triggered by another alert.
- Use `absent()` for series that may be missing.

## Key terms

- **Staleness marker**: a special sample that tells queries a series has ended.
- **Cardinality**: the number of unique series a metric creates.
- **Flapping**: an alert that fires and resolves again and again.
