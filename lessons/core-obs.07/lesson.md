# Push vs pull: how metrics reach the monitoring system

One of your servers crashed at 03:00 and nobody noticed until the morning. It had been sending its metrics to a central collector, and when it died it simply went quiet. Silence looked the same as "nothing to report". How metrics travel from a target to the monitoring system decides whether a dead target is obvious or invisible.

## Two ways to collect metrics

**Pull**: the monitoring server keeps a list of targets and, on a schedule, fetches each target's metrics over HTTP. This is called **scraping**. Prometheus works this way: every target exposes a page, usually `/metrics`, and the server reads it every scrape interval.

**Push**: each target sends its metrics to a collector whenever it likes. Examples are StatsD (applications send small UDP messages to a StatsD daemon), Graphite (its plaintext protocol accepts pushed values) and the OpenTelemetry SDKs, which commonly push data over OTLP to a Collector or a backend.

## Why pull works well

| Benefit | What it means in practice |
|---|---|
| The server knows when a target is down | If a scrape fails, Prometheus records `up` = 0 for that target, and you can alert on it |
| You can check a target by hand | Open its `/metrics` page in a browser or with `curl` and see exactly what the server sees |
| Targets need no knowledge of the server | Nothing to configure in the application about where to send data |
| High availability is easy | Run a second, identical server that scrapes the same targets |
| The server controls the load | It decides how often to scrape, so a noisy target cannot flood it |

The first benefit is the big one. With pull, a dead target turns into an explicit failure (`up == 0`). With push, a dead target just stops sending, and you need extra logic to tell silence from health.

## When push is the right choice

Pull has limits, and push fits these cases better:

- **Short-lived jobs.** A cron job that runs for five seconds may finish between two scrapes and never be seen.
- **Targets the server cannot reach.** Devices behind NAT or a firewall can make outbound connections but cannot accept inbound scrapes.
- **Event-driven data.** Some data arrives as events rather than as a state you can sample.

## Push paths in the Prometheus world

Prometheus is pull-based, but it has documented exceptions:

- **The Pushgateway**, for **service-level batch jobs**: the job pushes its results to the Pushgateway before it exits, and Prometheus scrapes the Pushgateway like any other target. Pushed metrics stay there until you delete them, and the `up` metric now describes the Pushgateway, not the job. It is not meant for turning long-running services into push.
- **Remote write**: Prometheus can send its samples to another system, and it can also accept remote-write data from other senders when started with `--web.enable-remote-write-receiver`.
- **The OTLP receiver**: Prometheus 3 can accept OpenTelemetry metrics pushed over OTLP when started with `--web.enable-otlp-receiver`.

## Worked example

A nightly backup job runs for a few seconds. It cannot be scraped, so it pushes one value to a Pushgateway when it succeeds:

```bash
echo "backup_last_success_timestamp_seconds $(date +%s)" \
  | curl --data-binary @- \
    http://pushgateway.example.com:9091/metrics/job/nightly_backup
```

The URL path `/metrics/job/nightly_backup` sets the `job` label of the pushed group. Prometheus scrapes the Pushgateway, and an alert fires when the last success is older than 25 hours (90,000 seconds):

```text
time() - backup_last_success_timestamp_seconds > 90000
```

Notice what the job pushes: the time of its last *success*. If the job stops running, that value gets older and the alert fires, so silence is still detected.

## A quick way to decide

- "A target died and nobody noticed" points to **pull**, where `up` becomes 0.
- "A five-second cron job" or "a device behind NAT" points to a **push** path, such as the Pushgateway.

## Try it

1. List five things you monitor or want to monitor.
2. Mark each one as long-running (a service or a server) or short-lived (a job).
3. Mark whether the monitoring server can reach it over the network.
4. Choose pull or push for each, and write one sentence on how you would notice if it died.

## Exam tips

- Prometheus pulls (scrapes) metrics over HTTP; a failed scrape sets `up` to 0 for that target.
- The Pushgateway is for service-level batch jobs. Prometheus still scrapes it, and pushed metrics persist until deleted.
- Push suits short-lived jobs, targets behind NAT or firewalls, and event-driven data.
- Remote write and the OTLP receiver are ways to send data into Prometheus; they do not change how it scrapes.

## Key terms

- **Pull / scrape**: the server fetches metrics from each target on a schedule.
- **Push**: the target sends metrics to a collector.
- **`up`**: a metric Prometheus records for every scrape: 1 if it succeeded, 0 if it failed.
- **Pushgateway**: a Prometheus component that holds pushed metrics from batch jobs for scraping.
- **Remote write**: sending samples from one system to another over the network.
- **OTLP**: the OpenTelemetry protocol for sending telemetry.
