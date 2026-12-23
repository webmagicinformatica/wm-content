# Alertmanager: routing tree, receivers and grouping

A network switch fails and forty servers behind it stop answering. Prometheus now has forty firing `InstanceDown` alerts. Nobody wants forty pages. They want one message that says "forty instances in one job are down", sent to the person on call, and a quieter ticket for the database team about their side of it. That is **Alertmanager**'s job.

## What Alertmanager does

Prometheus evaluates alerting rules and sends firing alerts to Alertmanager. Other clients can send alerts too, through Alertmanager's HTTP API. Alertmanager then:

- **Deduplicates**: the same alert arriving from two Prometheus servers (identical labels) becomes one.
- **Groups**: alerts with the same values for chosen labels go out together in one notification.
- **Routes**: labels decide which receiver gets each group.
- **Sends**: it delivers notifications to email, chat, paging systems or webhooks, and can tell them when alerts resolve.

It also handles silences and inhibition, which are about muting notifications.

## The configuration file

`alertmanager.yml` has these top-level blocks:

| Block | What it holds |
|---|---|
| `global` | Shared defaults, such as SMTP settings and `resolve_timeout` |
| `route` | The root of the routing tree |
| `receivers` | Named destinations and their notification settings |
| `inhibit_rules` | Rules that mute some alerts while others fire |
| `templates` | Files with custom notification templates |
| `time_intervals` | Named time windows used to mute or activate routes |

## The routing tree

Routing starts at the **root route**. The root has no matchers, so every alert enters there, and it must name a default `receiver`.

- Each route can have child `routes`. A child has `matchers` on labels, such as `severity="page"` or `team=~"db|storage"`. Regex matchers are fully anchored.
- An alert walks down the tree and stops at the **first** child that matches. It then continues into that child's own children in the same way.
- If no child matches, the alert stays with the parent route and goes to the parent's receiver.
- `continue: true` on a route (the default is `false`) means: after matching here, keep checking the next sibling routes too. Use it when one alert should reach two receivers.
- Settings such as `receiver`, `group_by` and the timers are inherited by child routes unless the child sets its own.

Write matchers in the list form, one per line, quoted as a whole when the value has special characters:

```yaml
matchers:
  - severity="page"
  - team=~"db|storage"
```

## Grouping and its timers

`group_by` lists the labels that define a group. With `group_by: ['alertname', 'job']`, all `InstanceDown` alerts of one job become one group and one notification. `group_by: ['...']` turns grouping off: every alert is its own group.

Three timers control when a group sends:

| Timer | Default | Meaning |
|---|---|---|
| `group_wait` | 30s | How long to wait after a new group's first alert, so others can join before the first notification |
| `group_interval` | 5m | How long to wait before notifying about new alerts added to a group that already sent |
| `repeat_interval` | 4h | How long to wait before sending the same notification again for alerts that are still firing |

A short `group_wait` notifies faster but in smaller pieces. A long `repeat_interval` reduces reminders for known problems.

## Receivers

A receiver is a name plus one or more integrations: `email_configs`, `slack_configs`, `pagerduty_configs`, `opsgenie_configs`, `webhook_configs`, and more (check the configuration docs for the full list). Each integration has a `send_resolved` setting that decides whether it also announces resolved alerts; the default differs between integrations (`true` for webhooks, `false` for email and Slack). A receiver with only a name sends nothing, which can be useful to discard alerts.

## Worked example

```yaml
route:
  receiver: team-default
  group_by: ['alertname', 'job']
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  routes:
    - matchers:
        - severity="page"
      receiver: oncall-pager
      continue: true
    - matchers:
        - team="database"
      receiver: database-tickets

receivers:
  - name: team-default
    webhook_configs:
      - url: https://alerts.example.com/team
  - name: oncall-pager
    webhook_configs:
      - url: https://pager.example.com/hook
  - name: database-tickets
    webhook_configs:
      - url: https://tickets.example.com/hook
```

Follow three alerts:

- `severity="page", team="database"`: matches the first child and goes to `oncall-pager`. Because of `continue: true`, it also matches the second child and goes to `database-tickets`.
- `severity="ticket", team="database"`: skips the first child and goes to `database-tickets`.
- `severity="ticket", team="web"`: matches no child, so it stays at the root and goes to `team-default`.

Webhooks are used here so the file is complete; in real use you would add your email, chat or paging integration with its credentials kept out of version control.

## Checking with amtool

`amtool` ships with Alertmanager:

```bash
amtool check-config alertmanager.yml
amtool config routes show --config.file=alertmanager.yml
amtool config routes test --config.file=alertmanager.yml severity=page team=database
```

`check-config` validates the file and lists what it found. `config routes show` prints the tree. `config routes test` prints the receivers that labels would reach; here it prints `oncall-pager,database-tickets`.

## Try it

1. Save the worked example as `alertmanager.yml`.
2. Run `amtool check-config alertmanager.yml` (or `docker run --rm -v "$PWD":/cfg --entrypoint amtool prom/alertmanager:v0.35.1 check-config /cfg/alertmanager.yml` if you only have Docker).
3. Test the three alerts above with `amtool config routes test` and compare the receivers with the list.
4. Remove `continue: true`, test again, and see the database team lose the page.
5. Delete the file when you are done.

## Exam tips

- Alertmanager deduplicates, groups, routes and notifies. Prometheus only evaluates rules and sends alerts.
- Know the timer defaults: `group_wait` 30s, `group_interval` 5m, `repeat_interval` 4h.
- An alert stops at the first matching child unless `continue: true`; with no match it uses the parent's receiver.
- `amtool check-config` validates the file; `amtool config routes test` shows where labels would be routed.

## Key terms

- **Routing tree**: the root route and its child routes, matched on alert labels.
- **Receiver**: a named destination with one or more integrations.
- **Group**: alerts with the same values for the `group_by` labels, sent together.
- **continue**: lets an alert keep matching sibling routes after the first match.
