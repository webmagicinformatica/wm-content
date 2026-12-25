# Debugging with observability: from an alert to the root cause

It is 03:10 and your phone shows "CheckoutAvailabilityBudgetBurn: fast burn". You have dashboards, traces, logs and profiles, which is exactly the problem: where do you start? Jumping straight into logs and searching for "error" feels productive, but it often leads nowhere. A repeatable order works better. Think of a doctor: the symptom first, then tests that narrow it down, then the scan that shows the cause.

## 1. Start from the alert

Read what the alert already tells you:

- **How bad and how fast**: a burn-rate alert on an SLO says how quickly the error budget is being spent. A fast burn means users are hurting now; a slow burn can wait for working hours.
- **What it covers**: the service and SLI in the alert's labels.
- **Where to look**: the dashboard and runbook links in the alert's annotations. Open them first instead of searching.

## 2. Narrow it down with metrics

Metrics are cheap to query and cover every request, so use them to find **where** the problem is:

- Look at **RED** metrics (rate, errors, duration) for the service, then split them by dimension: route, version, instance, region, downstream dependency.
- Ask "is it everywhere or in one place?" One route, one version or one pod points to very different causes.
- Compare with **deploy markers** (annotations on the dashboard showing releases) and with the same time **yesterday**. A change that lines up with a deploy is the first suspect.

```promql
sum by (route) (rate(http_requests_total{service="checkout",code=~"5.."}[5m]))
  / sum by (route) (rate(http_requests_total{service="checkout"}[5m]))
```

## 3. Pick an example request

Metrics tell you where; a trace shows **how one request went wrong**:

- Click an **exemplar** dot on the latency or error panel, or
- run a **TraceQL** query for the failing route, such as `{ resource.service.name = "checkout" && span.http.route = "/checkout/pay" && status = error }`.

Read the waterfall from the top. Find the **first** span where time balloons or the error starts. Errors propagate upward, so the deepest failing span is usually closest to the cause.

## 4. Explain it with logs and profiles

- **Logs**: from the failing span, open **Related logs**. The log lines for that request usually contain the actual error message, such as a timeout, a refused connection or a validation error.
- **Profiles**: if the slow span shows only time inside the service, with no downstream calls, open a CPU profile for the same minutes. A wide function in the flame graph explains CPU-bound slowness.

## 5. Confirm, fix and watch

- State a **hypothesis** ("the new version's connection pool is too small") and check it against data before acting: does the error appear only on the new version? Does pool usage hit its limit?
- Apply the safest fix first, often a **rollback** or a configuration change, then the real fix later.
- **Watch the SLI recover** on the dashboard, and confirm the burn-rate alert resolves.

## 6. Afterwards

Ask what slowed you down:

- Was any telemetry missing, such as a span around a key step, a label on a metric, or an id in the logs?
- Should there be a new alert, or a dashboard panel that would have shown the cause sooner?
- Is the runbook link still correct?

Blameless write-ups, timelines and follow-up tracking belong to your incident practice; observability supplies the evidence.

## Worked example: the 03:10 page

| Time | Step | What you saw |
|---|---|---|
| 03:10 | Alert | Fast burn on checkout availability; the annotation links to the checkout dashboard |
| 03:12 | Metrics | The error ratio by route shows only `/checkout/pay` failing; by version, only `1.8.0`, deployed at 02:55 |
| 03:15 | Trace | An exemplar opens a trace: the `charge card` span to the payment service fails after a five-second timeout |
| 03:17 | Logs | Logs for that span: "payment client: connection pool exhausted (max 5)" |
| 03:20 | Fix | Roll back to `1.7.3` |
| 03:30 | Confirm | The error ratio drops to normal and the burn-rate alert resolves |

Afterwards, the team adds a pool-usage metric with an alert, and a panel for errors by version.

## Try it

1. Pick one alert you own and open its annotations: does it link to a dashboard and a runbook?
2. On that dashboard, check whether you can split errors by route and by version in one click.
3. Find one exemplar or trace for a failing request and practise the jump to its logs.
4. Write the six steps on a card for your next on-call shift.

Nothing to clean up: these steps only read.

## Common mistakes

- Starting with a free-text log search instead of the alert and metrics.
- Fixing the first plausible cause without checking it against data.
- Blaming the top span that shows the error, instead of following it down to the first span where the error starts.
- Closing the incident without asking what telemetry was missing.

## Key terms

- **Burn rate**: how fast an SLO's error budget is being spent.
- **Deploy marker**: a dashboard annotation that shows when a release happened.
- **Exemplar**: a trace id attached to a metric sample.
- **Hypothesis**: a testable guess about the cause.
- **Rollback**: returning to the previous known-good version.
