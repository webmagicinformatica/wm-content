# Alerting policies people act on, and third-party notification channels

At 3 a.m. a phone buzzes: "CPU above 80 percent on instance 7." The engineer wakes up, checks, and finds that users are fine. After a few weeks of this, people stop reading alerts, and the one that matters gets missed. A good alert is rare, points at something users feel, and tells the responder what to do.

## The parts of an alert policy

An **alerting policy** in Cloud Monitoring (**Monitoring > Alerting > Create policy**) has four parts:

- **Condition**: what to watch and when it is bad, for example "5xx responses above 5 in 5 minutes".
- **Duration** (the **retest window** in the console): how long the condition must stay true before it fires, so a single spike doesn't page anyone.
- **Notification channels**: who hears about it and where.
- **Documentation**: Markdown sent with every notification: what this means, the first checks, and a link to the playbook. It can include variables such as `${resource.label.service_name}`.

You also give the policy a **severity** (Critical, Error or Warning), which appears in notifications and helps routing.

## Kinds of condition

| Condition | Fires when | Example |
|---|---|---|
| Metric threshold | a metric crosses a value for the duration | error count above 5 in 5 minutes |
| Metric absence | a metric stops arriving | a batch job stops reporting |
| Log-based (log match) | a matching log entry appears | an audit log shows a firewall rule deleted |
| SLO burn rate | the error budget is being spent too fast | 1-hour burn rate above 10 |
| PromQL | a PromQL expression returns results | a Prometheus-style rule you already have |

**SLO burn-rate alerts** are the best symptom alerts: they fire when users are hurt fast enough to threaten your objective. A common pattern pairs a fast-burn alert (short window, high rate, pages someone) with a slow-burn alert (long window, low rate, opens a ticket).

**Budget alerts** handle cost. You set them in **Billing > Budgets & alerts**, not in alert policies. A budget sends email at the thresholds you choose, can notify Cloud Monitoring channels, and can publish to **Pub/Sub** so code can react, for example by scaling down a test environment. A budget alert does not stop spending by itself.

## Notification channels

Set channels up once in **Monitoring > Alerting > Edit notification channels**:

- **Email**, **SMS** and the **Google Cloud mobile app** for people.
- **PagerDuty**: paste the integration key of a PagerDuty service; PagerDuty then handles on-call schedules and escalation.
- **Slack**: Cloud Monitoring has a Slack channel type that posts to a channel you authorise.
- **Webhooks**: Cloud Monitoring sends a JSON payload to an HTTPS URL. Tools without their own channel type, such as **Discord**, are reached this way, usually through a small relay (for example a Cloud Run service) that reformats the message for that tool.
- **Pub/Sub**: for automation, such as opening a ticket or running a fix.

Check the documentation for the current list of channel types. Keep the keys and URLs out of code: anyone who has them can post to your channel.

## Incidents, acknowledgement and snoozes

When a condition is met, Cloud Monitoring opens an **incident** and notifies the channels. The incident is **Open** until someone **acknowledges** it (so others know it is being handled) and then **Closed**, either automatically when the condition clears or by hand. Each incident shows the chart, the condition, the documentation and links to logs.

For planned work, create a **snooze** (**Monitoring > Alerting > Snooze**) for the affected policies over a time window. Notifications stop during the window and start again afterwards, without editing or disabling the policy.

## Reducing noise

- **Alert on symptoms**, not causes: user-facing errors, latency and SLO burn rate, not CPU or memory on one machine. Causes belong on dashboards.
- **Group related conditions**: one policy with several conditions, or a condition grouped by service, instead of one page per instance.
- **Use a sensible duration**, so short spikes don't page.
- **Link the playbook** in the documentation, so every alert says what to do.
- Review alerts regularly: delete the ones nobody acts on.

## Worked example: errors on a checkout service

```hcl
resource "google_monitoring_alert_policy" "checkout_errors" {
  display_name = "Checkout 5xx errors"
  combiner     = "OR"
  severity     = "ERROR"

  conditions {
    display_name = "5xx above 5 in 5 minutes"
    condition_threshold {
      filter          = "metric.type=\"logging.googleapis.com/user/checkout_errors\" AND resource.type=\"cloud_run_revision\""
      comparison      = "COMPARISON_GT"
      threshold_value = 5
      duration        = "0s"
      aggregations {
        alignment_period     = "300s"
        per_series_aligner   = "ALIGN_SUM"
        cross_series_reducer = "REDUCE_SUM"
      }
    }
  }

  notification_channels = [var.pagerduty_channel_id]

  documentation {
    content   = "Checkout is returning errors. Playbook: https://wiki.example.com/playbooks/checkout"
    mime_type = "text/markdown"
  }
}
```

The policy sums the `checkout_errors` log-based metric over 5-minute windows across all revisions, fires above 5, and pages PagerDuty with the playbook link. The responder sees the incident card with the chart, acknowledges it, follows the playbook and rolls back the bad revision.

## Try it

You need a project with any metric, such as a Cloud Run request count. This costs nothing.

1. Open **Monitoring > Alerting > Edit notification channels**, and under **Email** click **Add new**. Enter your address and the display name `me`.
2. Click **Create policy**, select a metric, set a threshold you can easily cross, and choose the `me` channel.
3. In **Documentation**, write two lines of playbook. Name the policy `try-alert` and create it.
4. Wait for the incident, open it under **Incidents** and click **Acknowledge incident**.
5. Clean up: delete `try-alert` and the `me` channel.

## Exam tips

- "Too many alerts" or "alert fatigue" points to alerting on **symptoms** and **SLO burn rate**, grouping, and a longer duration.
- On-call schedules and escalation belong in **PagerDuty**; Cloud Monitoring sends to it with the integration key.
- Planned maintenance means a **snooze**, not deleting or disabling the policy.
- Cost control is a **Cloud Billing budget** with Pub/Sub for automation; a budget alone doesn't cap spending.
- Put the playbook link in the policy's **documentation** so it arrives with the notification.

## Key terms

- **Alerting policy**: conditions, channels and documentation that decide when and how people are notified.
- **Retest window**: how long a condition must hold before the policy fires.
- **Burn rate**: how fast the error budget is being used compared with the rate that would just use it up.
- **Incident**: the record Cloud Monitoring opens when a policy fires.
- **Snooze**: a time window in which selected policies send no notifications.
