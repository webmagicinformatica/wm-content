# Alerting without noise: symptoms, thresholds and on-call

It is three in the morning and your phone buzzes. CPU on one database replica is at 92%. You get up, open a laptop and find that users are fine: the replica is busy with a nightly backup, and the site is fast. Twenty minutes later the pager buzzes again for the same thing. After a few weeks of this, people start to ignore the pager, and one night they ignore the alert that mattered.

Good alerting is less about clever rules and more about deciding what deserves to wake a person.

## Page on symptoms, not on every cause

A **symptom** is something users feel: errors, slow responses, a service that does not answer. A **cause** is something that might lead to a symptom: high CPU, a long queue, one failed replica.

- Symptoms are few and stable. Whatever breaks inside, users see the same handful of problems.
- Causes are many, and they change with every redesign. Alerting on each one means a long list of rules, and many of them fire when users are not affected at all.
- A symptom alert also catches causes you never thought of.

Keep cause metrics on dashboards. They help you find *why* once a symptom alert has told you *that* something is wrong. A few causes do deserve an alert because they predict a symptom with little time left, such as a disk that will be full within hours. Treat those as the exception.

## The page test: urgent, actionable, needs a human

Before an alert is allowed to page someone, it should pass three questions:

1. **Urgent**: will users or the business be hurt if nobody acts in the next minutes or hours?
2. **Actionable**: is there something the on-call person can do right now?
3. **Needs a human**: or could automation handle it, such as restarting a process or adding capacity?

If any answer is no, it is not a page. Send it somewhere quieter:

| Destination | Use it for | Example |
|---|---|---|
| Page | Urgent, user-facing, needs a person now | Checkout error ratio far above normal |
| Ticket | Needs action within days | A certificate expires in 14 days |
| Dashboard | Context for an investigation | CPU, memory and queue length per instance |

## Thresholds and durations

An alert has two dials: the **threshold** (how bad) and the **duration** (for how long).

- A threshold that is too tight fires on normal noise. Base it on what users notice, for example "more than 5% of requests fail", not on a round number that looks tidy.
- A duration stops **flapping**: an alert that fires and resolves again and again as a value bounces around the threshold. Requiring the condition to hold for a few minutes ignores short spikes.
- A duration that is too long means users suffer before anyone knows. For a full outage, a few minutes is common. For a slow trend, longer windows are fine.

There is no universal number. Start with a sensible guess, watch how often the alert fires and whether each firing was real, then adjust.

## Alert fatigue

**Alert fatigue** happens when people receive so many alerts, most of them not useful, that they stop reacting. It is dangerous because the important alert looks just like all the others. Fewer, better alerts are safer than many weak ones:

- Remove or demote any alert that was ignored the last few times it fired.
- Group related alerts, so one incident sends one message instead of fifty.
- Review the pages after each on-call shift: was every page real, urgent and actionable?

## Runbooks and summaries

Every alert should tell the person what is wrong and what to do next:

- A short **summary** in plain words: which service, which symptom, how bad.
- A **description** with the current value and the affected instance or region.
- A **runbook** link: a page with the first checks, the likely causes, the dashboards to open and who to call.

In the middle of the night, a clear summary and a runbook save more time than any query.

## Alert on the error budget

If a service has a **service level objective** (SLO), such as 99.9% of requests succeeding over 30 days, the failures it allows are its **error budget**. A **burn-rate** alert fires when the budget is being spent much faster than normal. It is a symptom alert by design: it ignores small blips that cost almost no budget, and it pages quickly when a real outage is eating the budget.

## Worked example

A team starts with these pages: CPU above 80%, memory above 90%, any pod restart, disk above 70%, and more than one HTTP 5xx error per second. Applying the page test:

- CPU, memory and pod restarts move to dashboards. Users were fine on most nights these fired.
- Disk usage becomes a ticket. Only a forecast that the disk will be full within 4 hours stays a page.
- The 5xx alert becomes an error **ratio** (failed requests divided by all requests) above 5% for 5 minutes, with a summary and a runbook link.

In Prometheus, that symptom alert could look like this:

```yaml
- alert: CheckoutHighErrorRatio
  expr: |
    sum(rate(http_requests_total{job="checkout", code=~"5.."}[5m]))
      / sum(rate(http_requests_total{job="checkout"}[5m])) > 0.05
  for: 5m
  labels:
    severity: page
  annotations:
    summary: "Checkout is failing more than 5% of requests"
    runbook_url: "https://runbooks.example.com/checkout-errors"
```

The ratio does not grow just because traffic grows, so the same threshold works at night and at peak time.

## Try it

1. List the alerts that paged you, or your team, in the last month.
2. For each one, answer the three page-test questions.
3. Mark each alert as page, ticket or dashboard.
4. For every page that stays, check that it has a clear summary and a runbook link.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Between a cause alert (CPU, memory) and a symptom alert (error ratio, latency, availability), the symptom alert is the better page.
- A good page is urgent, actionable and needs a human. Anything else is a ticket or a dashboard.
- A pending duration, the `for` clause in a Prometheus alerting rule, is the usual fix for flapping alerts.
- Alerting on SLO burn rate is the recommended way to page on symptoms.

## Key terms

- **Symptom**: a problem users feel, such as errors or slow responses.
- **Cause**: a condition that might lead to a symptom, such as high CPU.
- **Flapping**: an alert that fires and resolves again and again.
- **Alert fatigue**: ignoring alerts because there are too many unhelpful ones.
- **Runbook**: a page of first steps for handling one alert.
- **Burn rate**: how fast the error budget is being spent.
