# SLOs in Cloud Monitoring: services, Cloud Run, Cloud Service Mesh and burn-rate alerts

You have agreed an availability target for a web service: 99.9% of requests succeed over 28 days. Now you need two things the target alone cannot give you: a live number that shows how close you are, and an alert that wakes someone only when the target is really at risk. Cloud Monitoring does both with services, service level objectives (SLOs) and burn-rate alerts.

## Services: what an SLO is attached to

In Cloud Monitoring, every SLO belongs to a **service**. You manage them on the **SLOs** page of Monitoring in the Google Cloud console.

- **Detected service candidates**: Cloud Monitoring identifies possible services for you, such as Cloud Run services, Google Kubernetes Engine (GKE) workloads and services in Cloud Service Mesh. It doesn't turn them all into services: you click **Define service** and pick the candidates you want. For these it already knows the request metrics, so it can suggest availability and latency indicators. The list of candidate types changes over time, so check the current documentation.
- **Custom services**: for anything else (a group of VMs, a service on another cloud, a batch pipeline) you create a custom service and choose the metrics yourself.

## Request-based and windows-based SLOs

When you create an SLO you pick a service level indicator (SLI) and how it is counted.

- **Request-based**: good requests divided by all valid requests over the compliance period. For availability, a good request is one that did not fail with a server error. For latency, it is one faster than a threshold you set, for example 300 ms.
- **Windows-based**: time is cut into windows (for example one minute). Each window is good or bad depending on a condition, such as "at least 95% of requests succeeded" or "the 95th percentile latency stayed under 300 ms". The SLI is good windows divided by all windows.

Request-based SLOs follow your traffic: a failure at peak counts more. Windows-based SLOs treat every minute equally, which suits services with uneven traffic, or targets that are about time ("down for no more than N minutes").

You also choose the **compliance period**: a rolling window (a number of days looking back from now) or a calendar period (such as a month), and the **goal** (for example 99.9%).

## What the console shows

Open an SLO and you see:

- **Current status**: the SLI value over the compliance period against the goal.
- **Error budget remaining**: the share of the allowed failure that is still unspent. It can go below zero when the SLO is missed.
- **Charts**: the SLI over time, compliance, and the error budget burning down.
- **Alerts**: the alert policies attached to this SLO.

## Burn rate: how fast the budget is going

Alerting on every error is noisy: a 99.9% SLO *expects* some failures. What matters is whether the error budget will run out before the period ends. That is the **burn rate**:

```text
burn rate = observed error rate / error rate the SLO allows
```

- A burn rate of **1** spends exactly the whole budget by the end of the compliance period.
- A burn rate of **10** spends it ten times faster. On a 30-day SLO, the whole budget would be gone in about 3 days.

Example: a 99.9% SLO allows 0.1% errors. If 1% of requests are failing right now, the burn rate is 10.

A burn-rate alert has two settings: a **lookback duration** (the window over which the burn rate is measured) and a **threshold**.

| Alert | Lookback | Threshold | Catches | Response |
|---|---|---|---|---|
| Fast burn | Short, for example 1 hour | High, for example 10 | A bad release or an outage | Page someone now |
| Slow burn | Long, for example 24 hours | Low, for example 2 | A small leak that adds up | A ticket for working hours |

The values are illustrative: tune them to your SLO and team. Using both gives you fast response to big problems and no pages for small, short blips.

In an alert policy, the condition uses the `select_slo_burn_rate` selector with the SLO's full name and the lookback:

```text
select_slo_burn_rate("projects/PROJECT_ID/services/SERVICE_ID/serviceLevelObjectives/SLO_ID", "60m")
```

In the console you can start from the SLO itself with **Create SLO alert**, which fills this in for you.

## Worked example: SLOs as code

Clicking an SLO together is fine for learning, but SLOs should live in Git beside the service, reviewed like any change. Terraform has resources for custom services, SLOs and alert policies. This example defines an availability SLO for a Cloud Run service named `web`:

```hcl
locals {
  all_requests    = "metric.type=\"run.googleapis.com/request_count\" AND resource.type=\"cloud_run_revision\" AND resource.label.service_name=\"web\""
  failed_requests = "${local.all_requests} AND metric.label.response_code_class=\"5xx\""
}

resource "google_monitoring_custom_service" "web" {
  service_id   = "web"
  display_name = "web"
}

resource "google_monitoring_slo" "availability" {
  service             = google_monitoring_custom_service.web.service_id
  slo_id              = "availability"
  display_name        = "99.9% of requests succeed"
  goal                = 0.999
  rolling_period_days = 28

  request_based_sli {
    good_total_ratio {
      total_service_filter = local.all_requests
      bad_service_filter   = local.failed_requests
    }
  }
}

resource "google_monitoring_alert_policy" "fast_burn" {
  display_name = "web: fast error budget burn"
  combiner     = "OR"
  conditions {
    display_name = "Burn rate above 10 over 1 hour"
    condition_threshold {
      filter          = "select_slo_burn_rate(\"${google_monitoring_slo.availability.name}\", \"60m\")"
      comparison      = "COMPARISON_GT"
      threshold_value = 10
      duration        = "0s"
    }
  }
}
```

The SLI counts failed requests (server errors) against all requests, so the ratio is good to valid. Add `notification_channels` to the alert policy to send it to your on-call channel. You can create the same objects with the Cloud Monitoring API (the `services` and `serviceLevelObjectives` resources); check the current API reference for the request format.

## Try it

1. Deploy any small Cloud Run service you already have, or use an existing one, and send it some requests.
2. In the console, open **Monitoring > SLOs**, click **Define service**, and pick your Cloud Run service from the **Service Candidates** tab.
3. Create an SLO: **Availability**, **Request-based**, rolling **7 days**, goal **99%**.
4. On the new SLO, choose **Create SLO alert**: lookback **60 minutes**, burn rate threshold **10**. Add a notification channel or leave it empty.
5. Clean up: delete the alert policy, the SLO and the service you defined in Monitoring (and the test Cloud Run service if you created one). SLOs and alert policies cost nothing to keep, but a tidy project is easier to read.

## Exam tips

- Alert on **burn rate**, not on single errors or on "SLO missed", which is too late.
- **Fast burn** = short lookback, high threshold, page. **Slow burn** = long lookback, low threshold, ticket.
- Cloud Run, GKE and Cloud Service Mesh services are **detected as candidates** you pick; anything else needs a **custom service**.
- **Windows-based** SLOs count good minutes; **request-based** SLOs count good requests.
- Keep SLOs and their alerts **as code** (Terraform or the API) so they are reviewed and repeatable.

## Key terms

- **Service (Cloud Monitoring)**: the object an SLO is attached to; picked from detected candidates or custom.
- **Compliance period**: the rolling or calendar window an SLO is measured over.
- **Error budget remaining**: the share of allowed failure still unspent.
- **Burn rate**: how fast the error budget is being spent, compared with an even pace.
- **Lookback duration**: the window over which a burn-rate alert measures the burn rate.
