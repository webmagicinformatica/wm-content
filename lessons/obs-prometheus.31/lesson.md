# The Pushgateway: when to push and when not to

A nightly backup job starts at 02:00, runs for three minutes and exits. Prometheus scrapes every fifteen seconds, but by the next scrape the job is gone, together with everything it knew. How does Prometheus learn whether last night's backup worked? For this one case, Prometheus offers the Pushgateway.

## What the Pushgateway is

The **Pushgateway** is a small service, listening on port 9091, that acts as a **metrics cache**. A short-lived job pushes its metrics to it just before it exits. The Pushgateway keeps them, and Prometheus scrapes the Pushgateway like any other target.

```text
batch job --push--> Pushgateway <--scrape-- Prometheus
```

Prometheus itself stays pull-based. The Pushgateway is a bridge for jobs that do not live long enough to be scraped.

## Pushing metrics

Metrics are pushed over HTTP to a URL that names the **group**:

```text
/metrics/job/<job>/instance/<instance>
```

The `job` part is required; `instance` and other label pairs are optional and make the grouping key more specific.

- **PUT** replaces every metric in the group.
- **POST** replaces only the metrics with the same names you push.
- **DELETE** removes the group.

The simplest push uses `curl` (which sends a POST with `--data-binary`):

```bash
echo 'backup_last_success_timestamp_seconds 1767000000' \
  | curl --data-binary @- http://pushgateway.example.com:9091/metrics/job/nightly_backup
```

From Python, `prometheus_client` has `push_to_gateway` (PUT), `pushadd_to_gateway` (POST) and `delete_from_gateway`:

```python
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway

registry = CollectorRegistry()
last = Gauge("backup_last_success_timestamp_seconds", "Last successful backup.", registry=registry)
last.set_to_current_time()
push_to_gateway("pushgateway.example.com:9091", job="nightly_backup", registry=registry)
```

Use a separate registry so the job pushes only its own metrics, not the process metrics of the script. Push once, at the end of the run, and set the success timestamp only when the work really succeeded.

## Scraping it: honor_labels

When Prometheus scrapes a target it attaches `job` and `instance` labels for that target. For the Pushgateway, those would be the Pushgateway's own job and address, which would hide which batch job pushed each metric. By default Prometheus keeps both by renaming the pushed labels to `exported_job` and `exported_instance`.

Set `honor_labels: true` on the Pushgateway scrape job so the pushed labels win:

```yaml
scrape_configs:
  - job_name: pushgateway
    honor_labels: true
    static_configs:
      - targets: ["pushgateway.example.com:9091"]
```

Now the backup's series carry `job="nightly_backup"`, as if Prometheus had scraped the job itself.

## The pitfalls

The Prometheus documentation is clear that the Pushgateway is for a narrow case. Its main drawbacks:

- **A single point of failure.** Many jobs push through one Pushgateway. If it is down, or restarts without persistence, their metrics are gone.
- **No `up` per job.** Prometheus sees only the Pushgateway's `up`. A job that never ran, or crashed before pushing, looks the same as one that ran fine yesterday.
- **Metrics never expire.** The Pushgateway keeps the last pushed values until you delete them. A job that was retired months ago still shows its old numbers.
- **It does not turn Prometheus into a push system.** Pushing from long-running services through it loses health checks, adds a bottleneck and leaves stale series behind.

To see when each group last pushed, the Pushgateway adds a `push_time_seconds` metric per group.

## Good uses and the alternative

The documentation names one good use: capturing the outcome of a **service-level batch job**, a job that is not tied to one machine, such as a nightly backup of a database or a report that runs on any worker. Push:

- `..._last_success_timestamp_seconds`, set only when the job succeeds;
- `..._duration_seconds`;
- totals such as records processed.

Then alert on the age: `time() - backup_last_success_timestamp_seconds > 86400 * 1.5` catches a backup that has not succeeded for a day and a half, whether it failed or never started.

For a cron job that belongs to one host, such as a local log rotation, use the **node exporter's textfile collector** instead. The job writes a `.prom` file, and the metrics share the host's `up` and lifecycle.

## Try it

1. Run `docker run -d --name pg -p 9091:9091 prom/pushgateway:v1.11.5`.
2. Push a value: `echo 'demo_job_last_success_timestamp_seconds 1767000000' | curl --data-binary @- localhost:9091/metrics/job/demo`.
3. Run `curl -s localhost:9091/metrics | grep demo_job` and see your metric with `job="demo"`.
4. Delete it with `curl -X DELETE localhost:9091/metrics/job/demo`, then clean up with `docker rm -f pg`.

## Exam tips

- The Pushgateway is for short-lived, service-level batch jobs, not for general push.
- Set `honor_labels: true` so the pushed `job` and `instance` labels are kept.
- Pushed metrics stay until deleted; there is no per-job `up`.
- Host-level cron jobs are better served by the textfile collector.
- Push is the exception: Prometheus remains a pull-based system.

## Key terms

- **Pushgateway**: a metrics cache that batch jobs push to and Prometheus scrapes.
- **Grouping key**: the `job` and optional labels in the push URL that identify a group.
- **honor_labels**: a scrape setting that keeps the target's own `job` and `instance` labels.
- **Service-level batch job**: a batch job not tied to a particular machine.
