# Scraping in detail: jobs, instances, up and scrape metadata

A graph for one of your servers has gone flat. Has the application stopped working, or has Prometheus simply stopped hearing from it? The answer is already in Prometheus. Every scrape leaves a few extra series behind, and the most useful of them, `up`, tells you whether the last scrape worked.

## What happens in one scrape

For each target, at every `scrape_interval`, Prometheus sends an HTTP GET request to:

```text
<scheme>://<host:port><metrics_path>
```

With the defaults that is `http://host:port/metrics`, for example `http://api-1.example.com:8080/metrics`. Prometheus parses the response, gives every sample the time of the scrape, and attaches two **target labels**:

- `job`: the `job_name` of the scrape config;
- `instance`: the target's `host:port`, unless relabeling set something else.

Any other target labels, such as `env="prod"` from a static config, are added too. Prometheus spreads the scrapes of different targets across the interval, so a thousand targets are not all hit in the same second.

## The synthetic series

For every scrape, Prometheus also writes a few series of its own about the scrape itself. They carry the target's `job` and `instance` labels.

| Series | Meaning |
|---|---|
| `up` | 1 if the scrape succeeded, 0 if it failed |
| `scrape_duration_seconds` | how long the scrape took |
| `scrape_samples_scraped` | samples the target exposed |
| `scrape_samples_post_metric_relabeling` | samples left after metric relabeling |
| `scrape_series_added` | approximate number of new series in this scrape |

Setting `extra_scrape_metrics` adds `scrape_timeout_seconds`, `scrape_sample_limit` and `scrape_body_size_bytes`, which show how close a target is to its configured limits. Metric relabeling never touches these synthetic series, so you cannot drop `up` by accident.

## What up == 0 really means

`up` is 0 when the scrape failed: the connection was refused, the name did not resolve, the request timed out, the target answered with an error status, the response could not be parsed, or the target exceeded a configured limit such as `sample_limit`.

So `up == 0` means "Prometheus could not collect metrics from this target". It does not prove the application is broken for users, and `up == 1` does not prove it is healthy: the metrics endpoint can answer while the main feature fails. Treat `up` as a statement about collection and alert on user-facing symptoms as well.

Useful queries:

```promql
up == 0
avg by (job) (up)
scrape_duration_seconds > 5
```

The first lists failing targets. The second gives the share of healthy targets per job. The third finds slow scrapes.

## Timing: interval and timeout

`scrape_timeout` (default 10s) cannot be greater than `scrape_interval` (default 1m). A timeout close to the interval leaves no room for the next scrape, so slow targets show up as `up == 0` with a `scrape_duration_seconds` close to the timeout. Common intervals are 15 to 60 seconds. Keep one interval across most jobs: it makes rate windows and dashboards easier to reason about.

## When labels clash: honor_labels and honor_timestamps

Sometimes the scraped data already has a label that Prometheus wants to attach, such as `job` or `instance`.

- With `honor_labels: false` (the default), Prometheus keeps its own value and renames the target's label with an `exported_` prefix, for example `exported_job`.
- With `honor_labels: true`, the target's labels win. This suits federation and the Pushgateway, where the scraped data describes other jobs and instances.

`honor_timestamps` (default `true`) decides what happens when the target exposes its own timestamps. When true, Prometheus uses them; when false, it ignores them and uses the scrape time.

## Staleness

When a series that was present in the last scrape is missing from the next one, or a target fails or is removed, Prometheus writes a **staleness marker** for it. Queries stop returning the series straight away instead of repeating the old value. If no marker is written, for example for series that carry their own timestamps, the lookback delta (default 5 minutes) applies: an instant query returns nothing once the newest sample is older than that. So a vanished series disappears from query results after 5 minutes at most.

## Worked example

A target `api-1.example.com:8080` is scraped every 15 seconds with a 10-second timeout. Its application gets stuck under load. The next scrape waits 10 seconds and gives up:

- `up{job="api", instance="api-1.example.com:8080"}` becomes 0;
- `scrape_duration_seconds` for that target sits at about 10;
- the application's own series receive staleness markers, so dashboards show a gap instead of a flat line.

When the application recovers, `up` returns to 1 and new samples flow again.

## Try it

1. On any Prometheus server, run `up` on the Query page and read the `job` and `instance` labels of each series.
2. Run `scrape_duration_seconds` and `scrape_samples_scraped` and find the slowest and the largest target.
3. Run `scrape_samples_scraped - scrape_samples_post_metric_relabeling` to see how many samples relabeling drops per target.
4. Open a target's metrics page in your browser or with `curl` to see exactly what Prometheus receives.

## Exam tips

- `up`, `scrape_duration_seconds`, `scrape_samples_scraped`, `scrape_samples_post_metric_relabeling` and `scrape_series_added` are written for every target on every scrape.
- `up == 0` means the scrape failed, not necessarily that the application is down for users.
- With `honor_labels: false`, clashing scraped labels are renamed to `exported_<name>`; with `true`, the scraped labels are kept.
- `scrape_timeout` must not be greater than `scrape_interval`.
- Staleness markers make vanished series disappear at once; the 5-minute lookback is the upper limit.

## Key terms

- **Scrape**: one HTTP request from Prometheus to a target's metrics endpoint.
- **Instance**: a single scrapeable endpoint, usually `host:port`.
- **Synthetic series**: series Prometheus writes about each scrape, such as `up`.
- **Staleness marker**: a special sample that tells queries a series has ended.
- **Lookback delta**: how far back an instant query looks for a sample, 5 minutes by default.
