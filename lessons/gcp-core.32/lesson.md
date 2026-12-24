# Cloud Monitoring: dashboards, uptime checks and alerting policies

Your online shop went down at 3 a.m. You found out at 9, from an angry customer email. The problem took five minutes to fix; the six hours before anyone noticed were the real damage. Monitoring exists to shrink that gap. Dashboards are the car's dials, and alerts are the warning light that makes you pull over.

## Google Cloud Observability

**Google Cloud Observability** (formerly the operations suite, and before that Stackdriver) is a family of services:

| Service | What it does |
|---|---|
| **Cloud Monitoring** | Metrics, dashboards, uptime checks and alerts |
| **Cloud Logging** | Collects, stores and searches logs |
| **Cloud Trace** | Follows a request across services to show where time is spent |
| **Cloud Profiler** | Shows which functions in your code use CPU and memory |
| **Error Reporting** | Groups application errors and crashes |

This page focuses on Cloud Monitoring.

## Where metrics come from

- **Google Cloud services** send metrics automatically: CPU of a VM, request count of a Cloud Run service, rows read in Cloud SQL. There is nothing to install.
- **In-guest metrics** from inside a VM, such as memory use and disk space, need the **Ops Agent** installed on the VM.
- **Custom metrics** are ones your application writes, such as orders per minute.
- **Log-based metrics** count log entries that match a filter, such as errors containing "payment failed".
- **Managed Service for Prometheus** collects Prometheus metrics, for example from GKE, and lets you query them with **PromQL**.

A **metrics scope** decides which projects' metrics one project can see. A central monitoring project can add several projects to its scope and show them all on one dashboard.

## Dashboards

- **Predefined dashboards** appear automatically for products you use, such as Compute Engine or Cloud SQL.
- **Custom dashboards** combine the charts your team cares about.
- **Metrics Explorer** builds an ad-hoc chart for any metric, which you can then save to a dashboard.

## Uptime checks

An **uptime check** sends a request to your endpoint from several locations around the world at a regular interval. It can check **HTTP**, **HTTPS** or **TCP**, and can also check that the response contains expected text. Because it tests from outside, it sees what your users see. An uptime check on its own only records results; to be told when it fails, create an alerting policy for it (the console offers this when you create the check).

## Alerting policies

An **alerting policy** has:

- A **condition**: what to watch. Common types are a **metric threshold** (CPU above 80%), **metric absence** (no data arriving), a **log match** (a log entry appears), and a **PromQL** query.
- A **duration**: how long the condition must hold before it fires, so short spikes don't wake anyone.
- **Notification channels**: email, SMS, Slack, PagerDuty, webhooks, Pub/Sub and the Google Cloud mobile app.
- **Documentation**: notes for the responder, such as a link to a runbook and the first steps to take.

When a condition is met, Monitoring opens an **incident** and notifies the channels. The incident stays open until the condition clears, and shows what happened and when.

## The commands

```bash
gcloud monitoring uptime create shop-home \
    --resource-type=uptime-url \
    --resource-labels=host=example.com,project_id=my-project \
    --protocol=https --path=/ --period=1

gcloud monitoring policies create --policy-from-file=policy.json
gcloud beta monitoring channels list
```

A policy file describes the condition, duration and documentation in JSON:

```json
{
  "displayName": "High CPU on web VMs",
  "combiner": "OR",
  "conditions": [{
    "displayName": "CPU above 80% for 5 minutes",
    "conditionThreshold": {
      "filter": "resource.type = \"gce_instance\" AND metric.type = \"compute.googleapis.com/instance/cpu/utilization\"",
      "comparison": "COMPARISON_GT",
      "thresholdValue": 0.8,
      "duration": "300s",
      "aggregations": [{"alignmentPeriod": "60s", "perSeriesAligner": "ALIGN_MEAN"}]
    }
  }],
  "documentation": {"content": "Check recent deploys, then scale the instance group.", "mimeType": "text/markdown"}
}
```

Most teams create policies in the console first, then keep them as files or Terraform so they can be reviewed and reused.

## Worked example

The shop adds an HTTPS uptime check on `example.com` that runs every minute from several regions. An alerting policy fires if the check fails from more than one location for a few minutes, and notifies the on-call engineer through the mobile app and the team's Slack channel. Its documentation links to the runbook. A second policy watches CPU on the web VMs, as in the file above. A custom dashboard shows uptime, request latency and CPU together.

## Try it

1. Open **Monitoring > Uptime checks > Create uptime check**. Choose HTTPS, enter a host you control or `example.com`, and save. Let the console create the matching alert, with your email as a notification channel.
2. Open **Monitoring > Metrics Explorer** and chart `VM Instance > CPU utilization` (or any metric your project has).
3. Open **Monitoring > Dashboards** and look at a predefined dashboard.
4. Clean up: delete the alerting policy, the uptime check and the email channel.

## Exam tips

- Memory and disk metrics from inside a VM need the Ops Agent.
- One view across many projects: add them to a metrics scope.
- To know when a public endpoint is unreachable from outside: an uptime check with an alerting policy.
- Avoid alert noise with a duration on the condition, and help responders with documentation.

## Key terms

- **Metric**: a measurement over time.
- **Metrics scope**: the projects whose metrics a project can view.
- **Uptime check**: an external probe of an endpoint.
- **Alerting policy**: conditions, duration, channels and documentation.
- **Incident**: an open alert, from firing until it clears.
- **Notification channel**: where alerts are sent.
