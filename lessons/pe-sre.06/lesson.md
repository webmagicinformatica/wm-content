# SLOs as code: OpenSLO, Sloth and Pyrra

You have written a burn-rate alert by hand: four windows, two severities, a dozen recording rules, and PromQL that only one person on the team really understands. Now the other thirty services want the same. Copying that YAML thirty times guarantees that some copies drift and some are wrong. **SLOs as code** means describing each SLO in a short, reviewed file and letting a tool generate the rules, alerts and dashboards.

## Why define SLOs as code

- **Reviewed changes.** An SLO change is a pull request with a diff, a reviewer and a history.
- **Consistency.** Every service gets the same alerting pattern and naming, so dashboards and runbooks work everywhere.
- **Less hand-written PromQL.** The tool generates multi-window recording rules and alerts correctly every time.
- **Self-service.** A golden path template can include an SLO file, so new services start with SLOs on day one.

## OpenSLO: a common format

**OpenSLO** is a vendor-neutral YAML specification for SLOs. It defines objects such as `SLO`, `SLI`, `AlertPolicy` and `DataSource`, so one definition could in principle be read by different tools. Support varies: several tools read part of the specification. Check what your chosen tool supports before relying on it.

## Sloth: a spec in, Prometheus rules out

**Sloth** is an open-source generator for Prometheus. You write a small spec per service:

```yaml
version: "prometheus/v1"
service: "checkout"
labels:
  owner: "payments-team"
slos:
  - name: "requests-availability"
    objective: 99.9
    description: "Checkout requests that don't fail with a server error."
    sli:
      events:
        error_query: sum(rate(http_requests_total{job="checkout",code=~"5.."}[{{.window}}]))
        total_query: sum(rate(http_requests_total{job="checkout"}[{{.window}}]))
    alerting:
      name: CheckoutHighErrorRate
      annotations:
        summary: "Checkout is burning its error budget too fast."
      page_alert:
        labels:
          severity: critical
      ticket_alert:
        labels:
          severity: warning
```

Sloth replaces `{{.window}}` with each window it needs and generates:

- **recording rules** for the error ratio over several windows (`slo:sli_error:ratio_rate5m`, `...rate1h`, `...rate6h` and more), plus the objective, the remaining budget and the burn rate;
- **multi-window, multi-burn-rate alerts**: a page alert and a ticket alert, told apart by a `sloth_severity` label.

You can run it as a **CLI** (`sloth generate -i spec.yaml -o rules.yaml`), in CI, or as a **Kubernetes controller** that reads a `PrometheusServiceLevel` custom resource and writes `PrometheusRule` objects for the Prometheus Operator. Sloth can also read a subset of OpenSLO.

## Pyrra: SLOs with a UI

**Pyrra** takes a `ServiceLevelObjective` resource on Kubernetes (or a file), generates recording rules and burn-rate alerts, and adds a **web UI** that lists every SLO with its current availability, remaining error budget and burn-rate graphs. That makes it easy for teams to see at a glance which services are in trouble.

## Other options

Grafana Cloud has a built-in SLO feature; observability vendors such as Datadog and dedicated SLO platforms such as Nobl9 do the same job with their own data. The clouds also offer SLO monitoring: Google Cloud Monitoring SLOs, Amazon CloudWatch Application Signals and Azure Monitor. The idea is the same everywhere: define the SLI and target once, get consistent budget tracking and alerts.

## The alert pattern you get

These are Sloth's defaults, based on the Google SRE workbook's pattern (the workbook's own table has the first three rows). For a 30-day window:

| Severity | Burn rate | Long window | Short window |
|---|---|---|---|
| Page | 14.4× | 1 hour | 5 minutes |
| Page | 6× | 6 hours | 30 minutes |
| Ticket | 3× | 1 day | 2 hours |
| Ticket | 1× | 3 days | 6 hours |

A burn rate of 14.4 means the budget would last about two days instead of thirty; sustained for one hour, it spends 2% of the month's budget. The short window makes the alert stop soon after the problem stops.

## Pitfalls

- **Low traffic.** With a few requests an hour, one failure can look like a huge burn rate. Add a minimum request count to the alert, or use synthetic probes to create steady traffic.
- **Wrong SLI.** A generator makes correct rules from the queries you give it. If the query counts health checks or misses timeouts, the SLO is still wrong.
- **Alerts nobody routes.** Generated alerts need Alertmanager routes, owners and runbook links.

## Try it

1. Write a Sloth spec for one service you know, with one availability SLO.
2. Run `sloth generate` with the Sloth container image and read the generated rules.
3. Find the page alert and the ticket alert and note their windows.

## Common mistakes

- Generating rules once by hand and never regenerating them after the spec changes.
- Copying the spec between services without changing the queries.
- Paging on the ticket-level alert.

## Key terms

- **SLOs as code**: SLO definitions kept in version control and turned into rules by a tool.
- **OpenSLO**: a vendor-neutral YAML specification for SLOs.
- **Sloth**: a generator of Prometheus SLO recording rules and burn-rate alerts.
- **Pyrra**: an SLO tool for Prometheus with a web UI for budgets and burn rates.
