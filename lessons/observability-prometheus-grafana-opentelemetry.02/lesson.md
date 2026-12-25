# Capstone: observe a two-service app end to end

Imagine a team hands you two services, shop and inventory, and says: "These go to production next month. Make sure we'll know when they break, and why." That is the capstone. You take the shop app from nothing to fully observed, the way you would for a real team, and then you prove it works by breaking something on purpose. A pilot's pre-flight checklist is a good model: every item is simple, and missing one is what causes trouble.

## The brief

- Two services: **shop** (serves `/` and `/checkout`) and **inventory** (answers `/reserve`), with a load generator.
- Everything runs from **one `compose.yaml`** in your `obs-lab` folder.
- A new teammate must be able to clone the repository, run one command and see the same dashboards and alerts.

## The checklist

### Instrumentation

- [ ] Both services use **OpenTelemetry**, with the resource attribute `service.name`, plus `deployment.environment.name` added by the Collector.
- [ ] Requests produce **traces** that cross from shop to inventory as one trace.
- [ ] **Metrics** cover rate, errors and duration for each route.
- [ ] **Logs** are structured records that carry `trace_id` and `span_id`.

### Pipelines and storage

- [ ] One **OpenTelemetry Collector** with **one pipeline per signal**: traces to Tempo, metrics to Prometheus, logs to Loki.
- [ ] The Collector's processors start with `memory_limiter`, and exporters batch in their sending queue.
- [ ] **Prometheus**, **Grafana Loki** and **Grafana Tempo** run from pinned images.

### Grafana, provisioned from files

- [ ] Data sources for Prometheus, Loki and Tempo come from files in `grafana/provisioning/`, with fixed `uid` values.
- [ ] The data sources are **linked**: exemplars open traces, traces open their logs, log lines link back to traces.
- [ ] Dashboards come from files too: a **RED overview per service**, an **SLO panel** showing the SLI and remaining error budget, and panels that link to traces and logs.

Provisioning from files means the whole setup is reviewed, versioned and identical every time it starts.

### Alerts

- [ ] **Burn-rate alerts** on the checkout availability SLO, a fast one and a slow one, both paging.
- [ ] A **target-down alert** for each scraped service.
- [ ] Alerts route to **one place** (one Alertmanager or Grafana Alerting, not both), so nobody is paged twice.
- [ ] Each alert has a **summary**, a **description** and a **runbook link** in its annotations.

### Documentation

- [ ] A **short runbook** for the burn-rate alert: what it means, the first three things to check, and how to roll back.
- [ ] A **README** that says how to start the stack, where each UI is, and how to break it on purpose.

## How to check yourself

The test of observability is not "do the dashboards load" but "how fast can I find a real fault?"

1. Start the stack and confirm every item on the checklist.
2. Ask someone else, or your future self, to break something without telling you: stop inventory, or raise its `SLOW_RATE` or `ERROR_RATE`.
3. Start a timer. Follow the alert to the dashboard, to an exemplar or trace, to the logs.
4. Stop the timer when you can name the cause. Write down what slowed you down and fix that gap, then repeat the test with a different fault and see whether your time improves.

## Worked example: the finished architecture

```text
loadgen -> shop -> inventory
             |         |
             +--OTLP---+--> OpenTelemetry Collector
                              | traces  -> Tempo
                              | metrics -> Prometheus -> Alertmanager -> webhook
                              | logs    -> Loki
Grafana (provisioned) reads Prometheus, Loki and Tempo, with links between them
```

You stop inventory. Within a few minutes the target-down alert fires, the fast burn-rate alert follows, the RED panel shows checkout errors, an exemplar opens a trace whose call to inventory fails with a connection error, and the logs for that span confirm inventory is unreachable. Time to cause: a few minutes, all from links.

## Try it

1. Copy the checklist above into your `obs-lab` README.
2. Tick the items your stack already meets, and list the rest as work to do.
3. When everything is ticked, run the break-and-find test and record your time.
4. Clean up: run `docker compose down -v` when you finish, and stop your Codespace.

## Common mistakes

- Building dashboards and alerts by clicking, so they vanish when the containers are recreated.
- Leaving trace ids out of the logs, so Grafana has nothing to link from a trace to its log lines.
- Alerting from both Grafana and Alertmanager on the same condition.
- Alerts with no runbook link, so on-call starts from zero.
- Testing only that data arrives, never that a real fault can be found.
- Forgetting the README, so nobody else can run it.

## Key terms

- **Capstone**: a final project that combines everything learned.
- **Provisioning**: loading configuration from files at start-up.
- **Burn-rate alert**: an alert on how fast an SLO's error budget is spent.
- **Runbook**: short instructions for responding to one alert.
- **Break-and-find test**: planting a fault and timing how long it takes to find.
