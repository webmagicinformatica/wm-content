# Grafana Alerting: alert rules, contact points and notification policies

Your checkout service starts failing at two in the morning. The dashboard shows it clearly, but nobody is looking at the dashboard. An alert is what turns a line on a graph into a message to the right person. Grafana has its own alerting system, and this page shows its parts, how one alert travels through them, and when to use it instead of Prometheus with Alertmanager.

## The parts

Grafana Alerting is built on the same ideas as Prometheus Alertmanager:

| Part | What it does |
|---|---|
| **Alert rule** | Runs a query on a schedule and decides whether a condition is met |
| **Contact point** | Where a notification goes: email, Slack, a webhook, PagerDuty and many more |
| **Notification policy** | A routing tree that matches alert labels and picks the contact point, with grouping and timing |
| **Silence** | Stops notifications for matching alerts for a period, for example during maintenance |
| **Mute timing** | A recurring time window when a policy sends nothing, such as weekends for a non-urgent team |

A useful picture: the alert rule is the smoke detector, and the notification policy is the building's call list that decides who gets the phone call.

## Anatomy of a Grafana-managed rule

A **Grafana-managed rule** is stored and evaluated by Grafana itself. It has:

1. **A query** against a data source, for example the error ratio from Prometheus.
2. **Expressions** that turn the query result into a yes or no:
   - **Reduce** turns a series into one number (last, mean, max);
   - **Math** combines values, such as `$A / $B`;
   - **Threshold** compares a value with a limit and is usually the alert condition.
3. **An evaluation group** with an **interval**: how often the rules in that group run, for example every minute.
4. **A pending period**: how long the condition must stay true before the rule fires. A short spike does not page anyone.
5. **No data and error handling**: what state to use when the query returns nothing or fails. Choose deliberately; for a service that should always report, "no data" is itself a problem.

## States: Normal, Pending, Alerting

When the condition becomes true, the rule moves from **Normal** to **Pending**. If it stays true for the whole pending period, it moves to **Alerting** (the rule list shows it as **Firing**) and a notification is sent. When the condition clears, it returns to **Normal** and, if configured, a resolved message is sent.

## Labels, annotations and templates

- **Labels** identify the alert and drive routing, for example `severity="page"` and `team="payments"`.
- **Annotations** carry text for people: a **summary**, a **description** and a **runbook URL**. They can use templates, such as `{{ $labels.instance }}` for a label value or `{{ $values.B }}` for an expression result.
- Link the rule to its dashboard and panel, so the notification opens the graph that explains it.

## Notification policies

Policies form a tree. Every alert starts at the **default policy** and moves down to the first child policy whose **matchers** fit its labels. Each policy sets:

- the **contact point**;
- **group by**: which labels gather alerts into one message (for example `alertname` and `service`);
- **timing**: how long to wait before the first message, between updates and before repeating.

Silences and mute timings then decide whether the message goes out at all.

## Data source-managed rules

Grafana can also show rules that a data source evaluates itself, such as Prometheus recording and alerting rules or Loki rules. Where the backend offers a ruler API, such as Loki or Grafana Mimir, you can also edit those rules from Grafana. Rules for a plain Prometheus server live in its rule files, so Grafana shows them read-only.

## Which to choose

- **Prometheus rules and Alertmanager** when rules belong with the metrics, are reviewed in Git, and must keep working even when Grafana is down.
- **Grafana-managed rules** when one rule mixes data sources (metrics and logs), or teams prefer to manage alerts in the UI.
- Whichever you choose, **avoid two systems paging for the same thing**. Duplicate pages teach people to ignore alerts.

## Alerting as code

Rules, contact points, policies and mute timings can be provisioned from files in Grafana's `provisioning/alerting/` folder. In the UI, the **Export** action on a rule or policy gives you the provisioning file to save. The Terraform provider for Grafana manages the same resources.

## Worked example: an error-ratio alert to a webhook

1. Query A: `sum(rate(http_requests_total{service="checkout",code=~"5.."}[5m])) / sum(rate(http_requests_total{service="checkout"}[5m]))`.
2. Expression B: **Reduce** A with **Last**. Expression C: **Threshold**, B is above 0.05. C is the condition.
3. Folder `Checkout`, evaluation group `checkout-errors` every 1m, pending period 5m.
4. Labels `severity=page`, `team=payments`; summary `Checkout error ratio is {{ $values.B }}`; a runbook URL.
5. Contact point `payments-webhook` (type Webhook, URL `https://example.com/alerts`).
6. A child policy matching `team=payments` sends to `payments-webhook`, grouped by `alertname`.

When errors stay above 5% for five minutes, the rule goes Normal, Pending, Alerting, and one grouped message reaches the webhook.

## Try it

1. Run `docker run -d --name grafana-test -p 3000:3000 grafana/grafana:13.4.1` and sign in.
2. Under **Alerting**, create a contact point of type **Webhook** pointing at `https://example.com/alerts`, and use **Test** to see the payload format.
3. Create a notification policy that matches `team=demo`, and open the export view to see the YAML.
4. Clean up: `docker rm -f grafana-test`.

## Common mistakes

- A pending period of zero, which pages on every short spike.
- Treating "no data" as Normal for a service that should always report.
- Routing everything through the default policy, so every team gets every alert.
- Running the same alert in Grafana and in Prometheus, so on-call gets paged twice.

## Key terms

- **Alert rule**: a scheduled query plus a condition.
- **Pending period**: how long the condition must hold before the rule fires.
- **Contact point**: a destination for notifications.
- **Notification policy**: a node in the routing tree that matches labels and picks a contact point.
- **Mute timing**: a recurring window with no notifications.
