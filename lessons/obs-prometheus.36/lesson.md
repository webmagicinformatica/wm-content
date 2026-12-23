# Burn-rate alerts: alerting on SLOs

You have a 99.9% availability SLO and an alert that fires when the error ratio goes above 0.1%. On Monday it paged someone at 3 a.m. for a two-minute blip that barely touched the error budget. On Thursday a slow leak of errors ate a third of the month's budget and the alert never fired at all. Both problems have the same cause: the alert looks at the error ratio, not at how fast the error budget is being spent. Burn-rate alerts fix that.

## Burn rate

The **burn rate** is how fast you spend the error budget, relative to the SLO:

```text
burn rate = error ratio / (1 - SLO)
```

For a 99.9% SLO, the budget is 0.001 (0.1%) of requests.

- An error ratio of 0.1% is a burn rate of **1**: at that pace you spend **exactly** the whole budget by the end of the SLO window (for example 30 days).
- An error ratio of 1.44% is a burn rate of **14.4**: the 30-day budget would be gone in about two days.
- A burn rate below 1 means you will finish the window with budget left.

## Why a simple threshold is noisy or slow

An alert like "error ratio over 5 minutes > 0.1%" has two problems:

- **Noisy**: a short spike fires it, even when it spends a tiny part of the budget. People learn to ignore it.
- **Slow, if you lengthen it**: switch to a long window or add a long `for`, and it misses fast outages for too long, and keeps firing long after the problem is fixed, because the long window still contains the bad minutes.

You want alerts that fire quickly for a big burn, fire eventually for a slow one, and stop soon after the problem ends.

## Multi-window, multi-burn-rate alerts

The approach from the Google SRE workbook combines two ideas:

1. **Several burn rates**: a high burn rate measured over a short time is urgent, a low burn rate over a long time is not.
2. **Two windows per alert**: a **long window** measures whether enough budget has been spent to matter, and a **short window** (one twelfth of the long one) checks that it is still happening. The alert fires only when **both** are over the threshold, so it resets within minutes of a fix.

The workbook's recommended starting points for a 30-day SLO:

| Severity | Long window | Short window | Burn rate | Budget spent in the long window |
|---|---|---|---|---|
| Page | 1h | 5m | 14.4 | 2% |
| Page | 6h | 30m | 6 | 5% |
| Ticket | 3d | 6h | 1 | 10% |

You can check the last column: 14.4 × 1 hour ÷ 720 hours (30 days) = 2%; 6 × 6 ÷ 720 = 5%; 1 × 72 ÷ 720 = 10%.

## The expressions

First, record the error ratio at each window you need (5m, 30m, 1h, 6h and 3d), with recording rules like:

```yaml
- record: job:slo_errors_per_request:ratio_rate1h
  expr: |
    sum by (job) (rate(http_requests_total{code=~"5.."}[1h]))
    /
    sum by (job) (rate(http_requests_total[1h]))
```

Then the fast-burn page for a 99.9% SLO is:

```promql
job:slo_errors_per_request:ratio_rate1h > (14.4 * 0.001)
and
job:slo_errors_per_request:ratio_rate5m > (14.4 * 0.001)
```

`and` keeps a series from the left side only when a series with the same labels exists on the right, so both windows must be over 1.44%. As alerting rules:

```yaml
groups:
  - name: slo-burn-rate
    rules:
      - alert: ErrorBudgetBurnFast
        expr: |
          (
            job:slo_errors_per_request:ratio_rate1h > (14.4 * 0.001)
            and
            job:slo_errors_per_request:ratio_rate5m > (14.4 * 0.001)
          )
          or
          (
            job:slo_errors_per_request:ratio_rate6h > (6 * 0.001)
            and
            job:slo_errors_per_request:ratio_rate30m > (6 * 0.001)
          )
        labels:
          severity: page
        annotations:
          summary: "{{ $labels.job }} is burning its error budget fast"
          runbook_url: "https://runbooks.example.com/error-budget-burn"
          dashboard: "https://grafana.example.com/d/slo-overview"
      - alert: ErrorBudgetBurnSlow
        expr: |
          job:slo_errors_per_request:ratio_rate3d > (1 * 0.001)
          and
          job:slo_errors_per_request:ratio_rate6h > (1 * 0.001)
        labels:
          severity: ticket
        annotations:
          summary: "{{ $labels.job }} will use its whole error budget at this rate"
          runbook_url: "https://runbooks.example.com/error-budget-burn"
```

No long `for` is needed: the long window already proves the burn has lasted. Your Alertmanager routes send `severity="page"` to the on-call person and `severity="ticket"` to a queue.

## Pair each alert with a runbook and a dashboard

A page at night should come with the next step. Add a `runbook_url` annotation that explains what to check and how to stop the burn, and a link to the dashboard that shows the SLI, the burn rate and the remaining budget. The alert gets attention; the dashboard and runbook help the person diagnose.

## Worked example

A 99.9% SLO service starts returning 5% errors after a bad deploy.

- Burn rate = 0.05 / 0.001 = 50, far above 14.4.
- After about five minutes the 5m ratio is above 1.44%. The 1h ratio passes 1.44% once the bad minutes make up more than about 29% of the hour (1.44 ÷ 5), so roughly 17 to 18 minutes after the start: the page fires.
- The team rolls back. Within about five minutes the 5m ratio drops below the threshold and the alert resolves, even though the 1h ratio stays high for a while.

## Try it

1. On a test Prometheus server, write the 5m and 1h error ratio recording rules for one job.
2. Add the fast-burn alert above and check it with `promtool check rules`.
3. Send traffic with some server errors and watch the alert move from inactive to firing on the **Alerts** page.
4. Clean up: remove the test rules if you don't want to keep them.

## Exam tips

- Burn rate = error ratio ÷ error budget; a burn rate of 1 spends exactly the budget over the SLO window.
- Multi-window alerts need both the long and the short window over the threshold; the short window lets them reset quickly.
- Fast burn pages (14.4 over 1h and 5m, 6 over 6h and 30m); slow burn opens a ticket (1 over 3d and 6h).
- Alert on symptoms users feel, such as error budget burn, rather than on every cause.

## Key terms

- **Burn rate**: how fast the error budget is spent, relative to spending it exactly over the SLO window.
- **Long window**: the window that proves a meaningful share of budget was spent.
- **Short window**: the window that confirms the burn is still happening, so the alert resets soon after a fix.
- **Runbook**: written steps for responding to a specific alert.
