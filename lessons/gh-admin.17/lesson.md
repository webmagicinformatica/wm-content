# Audit log streaming and compliance reports

The security team asks for every GitHub owner change in the last two years, side by side with sign-ins from your identity provider. The audit log on GitHub keeps events for 180 days, and it lives apart from your other logs. Auditors then ask for GitHub's own SOC report. Both requests have a standard answer: stream the audit log into your own tools, and download GitHub's compliance reports from the enterprise. This page explains how.

## Why stream the audit log

**Audit log streaming** sends every audit event from your enterprise to a destination you own, close to real time. It is a feature of enterprise accounts on **GitHub Enterprise Cloud**, and recent releases of **GitHub Enterprise Server** offer it too. Reasons to use it:

- **Longer retention.** Keep events for as long as your policy or regulator requires, beyond what GitHub keeps.
- **Correlation.** Put GitHub events next to identity provider sign-ins, cloud logs and endpoint alerts in a **SIEM** (security information and event management tool), so one search covers everything.
- **Alerts.** Detection rules can fire when something risky happens, such as a new enterprise owner, a push protection bypass or a repository made public.
- **Evidence.** Auditors can be given read access to your log store instead of screenshots.

## Supported destinations

At the time of writing, GitHub can stream to:

| Destination | Kind |
|---|---|
| Splunk | SIEM |
| Datadog | Monitoring and SIEM |
| Microsoft Azure Event Hubs | Event streaming service, often feeding Microsoft Sentinel |
| Microsoft Azure Blob Storage | Object storage |
| Amazon S3 | Object storage |
| Google Cloud Storage | Object storage |

GitHub adds destinations over time, and some newer ones accept only specific event types, so check the current list. An enterprise can have two streams at a time, and paused streams count toward that limit.

## Setting up a stream

You need to be an enterprise owner. The outline of the steps:

1. In the destination, create what GitHub will write to: a bucket, a container, an event hub or an HTTP event collector, plus credentials that allow writing.
2. In the enterprise, open **Settings > Audit log**, then the **Log streaming** tab, and select **Configure stream**.
3. Choose the destination and enter its details, for example the bucket name and access keys, or an endpoint URL and token.
4. Select **Check endpoint**. GitHub sends a test event, so you know the credentials and network path work before saving.
5. Save. Events start to flow.

For cloud storage, prefer short-lived or tightly scoped credentials, such as OpenID Connect for Amazon S3 where offered, over long-lived keys.

### Pausing and health checks

- You can **pause** a stream, for example during maintenance of the receiving system. GitHub buffers events for seven days and sends them when you resume. Pause for longer and the stream resumes from one week before, so older events are lost.
- GitHub runs a **health check** on each stream every day. If the stream is misconfigured, enterprise owners receive an email, and the problem must be fixed within six days to avoid dropped events.
- Delivery is **at least once**, so your SIEM should tolerate the occasional duplicate event.

## What the stream contains

- **Audit events** from the enterprise and all its organizations.
- **Git events** (clone, fetch and push) are included in the stream. They add a lot of volume on busy repositories.
- **API request events** are optional. An enterprise owner turns them on in the audit log settings (**Enable API Request Events**). They show which tokens and apps call the API, but they increase volume, and only security-relevant endpoints are included.

Volume affects your SIEM bill, so decide which events you need and filter in the destination if necessary.

## Compliance reports

Auditors often ask how GitHub itself is controlled. Enterprise owners can download GitHub's compliance reports from the enterprise's **Compliance** tab, under **Resources**. They include, for example:

- SOC 1, Type 2 and SOC 2, Type 2 reports
- the ISO/IEC 27001 certificate
- Cloud Security Alliance documents (CSA STAR and the CAIQ self-assessment)
- the PCI DSS attestation of compliance

These describe **GitHub's own services**, not your configuration. Your configuration is evidenced by your audit log, policies and settings. Organization owners can find a similar **Compliance** page in organization settings; check the current documentation for which plans include it.

## Turning events into reports

Once events are in your SIEM, build a few standing views:

| View | Example actions to watch |
|---|---|
| Membership | Members and owners added or removed, enterprise owner changes |
| Policy changes | Enterprise and organization policy updates, ruleset changes |
| Security bypasses | Secret scanning push protection bypasses, alerts dismissed |
| Exposure | Repositories made public, deploy keys added |

Review them on a schedule and keep the exports as evidence.

## Worked example

A company runs Microsoft Sentinel and must keep GitHub events for two years.

1. The cloud team creates an Azure Event Hubs namespace and an event hub, with a policy that allows sending.
2. An enterprise owner configures a stream to Azure Event Hubs, enters the connection details and selects **Check endpoint**.
3. Sentinel reads the event hub and stores events under its two-year retention policy.
4. An analytics rule alerts when the action shows a new enterprise owner.
5. For the annual audit, the owner downloads GitHub's SOC 2 report from **Compliance** and exports a year of membership changes from Sentinel.

## Try it

You need a GitHub Enterprise Cloud enterprise, for example a trial. Without one, read the streaming documentation instead.

1. Open your enterprise's **Settings > Audit log** and find the **Log streaming** tab.
2. Open **Configure stream** and look at the destination list without saving anything.
3. Open the **Compliance** tab and list the reports offered.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- Streaming is the answer when a question needs retention beyond 180 days, correlation with other logs or real-time alerts.
- Streaming is an enterprise feature on GitHub Enterprise Cloud, also offered by recent GitHub Enterprise Server releases.
- Know the destinations: Splunk, Datadog, Azure Event Hubs, Azure Blob Storage, Amazon S3 and Google Cloud Storage.
- API request events are optional in the stream and add volume.
- SOC reports are downloaded from the enterprise's Compliance tab.

## Key terms

- **Audit log streaming**: continuously sending audit events to a destination you own.
- **SIEM**: a tool that collects, searches and correlates security events from many sources.
- **Health check**: GitHub's daily test that a stream still works.
- **API request events**: optional events recording calls to the REST API.
- **SOC report**: an independent auditor's report on a service provider's controls.
- **Compliance tab**: the enterprise page with GitHub's compliance reports.
