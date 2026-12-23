# Alertmanager: inhibition, silences, mute timings and high availability

A whole data centre loses power. Within a minute, one alert says the data centre is down, and two hundred more say each instance in it is down. The instance alerts are true, but they add nothing: the on-call engineer needs the one alert that explains the rest. On Saturday night, a planned database upgrade will trigger more alerts that nobody needs to hear about. Alertmanager has a tool for each of these situations.

## Inhibition: one alert mutes others

An **inhibition rule** says: while a *source* alert is firing, mute the notifications for *target* alerts that share certain label values.

```yaml
inhibit_rules:
  - source_matchers:
      - alertname="DatacenterDown"
    target_matchers:
      - alertname="InstanceDown"
    equal: ['datacenter']
```

- `source_matchers`: which alerts can do the muting.
- `target_matchers`: which alerts can be muted.
- `equal`: labels that must have the same value on both. Here, `DatacenterDown` for `datacenter="mumbai"` mutes only the `InstanceDown` alerts of Mumbai, not those of other data centres.

A common pattern uses severity: while a `critical` alert fires, mute the `warning` alerts for the same `alertname` and `instance`. Without `equal`, a single source alert anywhere would mute every target alert, so always think about which labels tie the two together.

Inhibition is automatic and lasts exactly as long as the source alert fires.

## Silences: a manual, time-limited mute

A **silence** is a mute you create on purpose, for a fixed time. It has:

- **Matchers**, such as `alertname="InstanceDown"` and `instance="db1:9100"`.
- A **start** and an **end** (or a duration).
- A **creator** and a **comment** that explain who silenced what and why.

Create one in the Alertmanager web UI with **New Silence**, or from the command line:

```bash
amtool silence add alertname="InstanceDown" instance="db1:9100" \
  --duration=2h --author="asha" --comment="Planned upgrade of db1" \
  --alertmanager.url=http://localhost:9093
amtool silence query --alertmanager.url=http://localhost:9093
amtool silence expire <silence-id> --alertmanager.url=http://localhost:9093
```

`silence add` prints the new silence's ID. When the work finishes early, **expire** the silence instead of waiting, so real problems are not hidden. In the UI, the **Silences** page lists active silences with an **Expire** button.

## Time intervals: planned, repeating windows

Some quiet times repeat: tickets should only notify during office hours, and a weekly maintenance window should never page. Define named windows under `time_intervals`, then refer to them on routes:

```yaml
time_intervals:
  - name: office-hours
    time_intervals:
      - weekdays: ['monday:friday']
        times:
          - start_time: '09:00'
            end_time: '18:00'
        location: 'Asia/Kolkata'
  - name: sunday-maintenance
    time_intervals:
      - weekdays: ['sunday']
        times:
          - start_time: '02:00'
            end_time: '04:00'

route:
  receiver: default
  routes:
    - matchers:
        - severity="ticket"
      receiver: tickets
      active_time_intervals: ['office-hours']
    - matchers:
        - severity="page"
      receiver: pager
      mute_time_intervals: ['sunday-maintenance']

receivers:
  - name: default
  - name: tickets
  - name: pager
```

- `mute_time_intervals` on a route: no notifications from that route during those windows.
- `active_time_intervals` on a route: notifications only during those windows.
- An interval can use `times`, `weekdays`, `days_of_month`, `months`, `years` and a `location` (a time zone; without it, times are in UTC). A time range includes its start and excludes its end.
- The root route cannot have either setting, and child routes don't inherit them.

Older configurations put the windows in a top-level `mute_time_intervals` block; that form is deprecated in favour of `time_intervals`.

## What muting does not do

Silences, inhibition and time intervals all stop **notifications**. They do not stop the alert:

- Prometheus still evaluates the rule, and the alert still shows as firing on the Prometheus **Alerts** page and in the `ALERTS` series.
- Alertmanager still holds the alert. Its UI marks it as silenced or inhibited instead of active.

So a silence is not a fix. If the condition is wrong, change the rule.

## High availability

A single Alertmanager is a single point of failure for every page. For high availability:

- Run two or three Alertmanagers as a **cluster**. They talk to each other with a **gossip** protocol (the `--cluster.*` flags, such as `--cluster.peer` to name the other members) and share silences and a log of which notifications were already sent.
- Configure every Prometheus server to send alerts to **all** of the Alertmanagers, listed in its `alerting` block.
- **Never** put a load balancer between Prometheus and the Alertmanagers. Each Alertmanager must see every alert, and the cluster makes sure only one notification goes out.

```yaml
alerting:
  alertmanagers:
    - static_configs:
        - targets: ['alertmanager-1:9093', 'alertmanager-2:9093']
```

For Prometheus itself, high availability means two identical servers; Alertmanager deduplicates their identical alerts.

## The watchdog alert

How do you know the alerting pipeline works at all? Add an alert that **always fires**:

```yaml
- alert: Watchdog
  expr: vector(1)
  labels:
    severity: none
  annotations:
    summary: "Always firing: proves the alerting pipeline works"
```

Route it to an external "dead man's switch" service that expects a notification at regular intervals and raises an alarm when they stop. If Prometheus, Alertmanager or the network breaks, the silence of the watchdog is your alert.

## Try it

1. Save the time intervals example as `alertmanager.yml`.
2. Check it: `docker run --rm -v "$PWD":/cfg --entrypoint amtool prom/alertmanager:v0.35.1 check-config /cfg/alertmanager.yml`.
3. Change `end_time` to `25:00` and check again to see the validation error.
4. Delete the file when you are done.

## Exam tips

- Inhibition is automatic and driven by another firing alert; a silence is manual and time-limited.
- `equal` limits an inhibition to alerts that share those label values.
- Muting stops notifications only; the alert still fires in Prometheus.
- For HA, send from every Prometheus to every Alertmanager, never through a load balancer; the cluster gossips silences and notification state.

## Key terms

- **Inhibition**: muting target alerts while a matching source alert fires.
- **Silence**: a manual mute with matchers, a time range, a creator and a comment.
- **Time interval**: a named, repeating time window used to mute or activate a route.
- **Gossip**: how Alertmanager cluster members share state.
- **Watchdog**: an alert that always fires to prove the pipeline works.
