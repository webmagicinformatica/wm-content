# Timestamp metrics: time(), timestamp() and 'seconds since'

Your nightly backup job has run every night for a year. One morning someone asks, "When did the last backup actually succeed?" Nobody knows, because the job only logs failures, and last night it didn't run at all. A single metric would have answered the question: the time of the last success, stored as a number. This page shows how Prometheus handles metrics whose value is a point in time.

## Metrics whose value is a timestamp

Most metrics count or measure something. Some store a moment instead, as a **Unix timestamp**: the number of seconds since 1 January 1970, UTC. By convention their names end in `_timestamp_seconds` or `_time_seconds`.

| Metric | Where it comes from | Value |
|---|---|---|
| `process_start_time_seconds` | Client libraries' process metrics | When the process started |
| `node_boot_time_seconds` | Node exporter | When the machine booted |
| `backup_last_success_timestamp_seconds` | Your own batch job (example name) | When the job last succeeded |

The raw value, for example `1766400000` (about 1.7 billion), is hard to read. It becomes useful when you compare it with the current time.

## time(): the evaluation time

`time()` returns the time at which the expression is evaluated, as a Unix timestamp in seconds. It takes no argument. In a graph, each point uses its own evaluation time; in an alerting rule, it is the moment the rule runs. It is never the time of a scrape.

Subtract a timestamp metric from it and you get an **age** in seconds:

```promql
# Uptime of each process, in seconds
time() - process_start_time_seconds

# The same in hours
(time() - process_start_time_seconds) / 3600
```

The result keeps every label of the metric, such as `job` and `instance`, but drops the metric name, because it is now a different quantity.

## Alerting on a stale batch job

A batch job runs, finishes and exits, so Prometheus can't scrape it. The usual pattern is for the job to push the time of its last success, for example to a Pushgateway, at the end of each successful run. You then alert when that time is too old:

```yaml
- alert: BackupTooOld
  expr: time() - backup_last_success_timestamp_seconds > 3600
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "No successful backup for over an hour on {{ $labels.instance }}"
```

The comparison `> 3600` filters: only series older than one hour stay in the result, and each one becomes an alert. If the job fails, crashes or never starts, the timestamp stops moving and the age keeps growing, so all three problems fire the same alert.

## Why export a timestamp, not "seconds since"

You could export "seconds since last success" instead. The Prometheus instrumentation guidance says not to: export the timestamp at which something happened, and let PromQL work out the age.

- A "seconds since" value must be updated constantly by something. If that something stops, the value freezes at a small, healthy-looking number.
- A timestamp never needs updating. `time() - x` grows on its own at every evaluation, so the age stays correct even when the code that wrote it has stopped.

## timestamp(): when was this sample scraped?

`timestamp(v)` is different from `time()`. It returns, for each series in `v`, the timestamp of the sample itself, as Unix seconds. For a plain selector that is the time of the scrape that produced the sample.

```promql
# How many seconds ago was each target's last sample scraped?
time() - timestamp(up)
```

With a 15-second scrape interval, the values stay below about 15. A target with a much larger value has stopped being scraped recently.

## Date functions

PromQL can split a timestamp into calendar parts. All of them use **UTC**:

- `hour()`: 0 to 23
- `minute()`: 0 to 59
- `day_of_week()`: 0 to 6, where 0 is Sunday
- `days_in_month()`: 28 to 31
- `year()`

With no argument, each uses the evaluation time, the same as `vector(time())`. With an argument, they read each value as a timestamp: `year(process_start_time_seconds)` gives the year each process started. A common use is to limit an alert to working hours, such as `... and on() hour() >= 8 and on() hour() < 18`, remembering that the hours are UTC, so convert from your own time zone first.

## Try it

1. Open the Query page of any Prometheus server.
2. Run `process_start_time_seconds` and read the raw value.
3. Run `(time() - process_start_time_seconds) / 60` to see the uptime in minutes.
4. Run `time() - timestamp(up)` and compare the values with your scrape interval.
5. Run `hour()` and `day_of_week()` and check they match the current UTC time.
6. Nothing was created, so there is nothing to clean up.

## Exam tips

- `time()` is the evaluation time in Unix seconds; `time() - <timestamp metric>` gives an age.
- `time() - last_success_timestamp_seconds > 3600` is the standard stale batch job alert.
- `timestamp(v)` returns the sample's own timestamp, not the current time.
- Date functions such as `hour()` and `day_of_week()` work in UTC and default to the current evaluation time.
- Export the time something happened, not the time since it happened.

## Key terms

- **Unix timestamp**: seconds since 1 January 1970, UTC.
- **Evaluation time**: the moment a query or rule is calculated; what `time()` returns.
- **Age**: the current time minus a timestamp, in seconds.
- **Batch job**: a job that runs, finishes and exits, so it can't be scraped like a service.
