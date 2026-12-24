# Monitoring and logging on three clouds: Amazon CloudWatch, Azure Monitor and Google Cloud Observability

At nine in the morning, customers start reporting that a website is slow. Is it the servers, the database, the network, or the cloud provider itself? And did someone change a setting last night? Each cloud collects the signals that answer these questions, and a small set of well-chosen alerts tells you about problems before your customers do.

## Metrics, logs and traces

Three kinds of signal describe what a system is doing:

- **Metrics**: numbers over time, such as CPU use, requests per second or error rate. Good for charts and alerts.
- **Logs**: timestamped text records of events, such as "payment failed for order 1042". Good for finding out what happened.
- **Traces**: the path of one request through several services, with the time spent in each. Good for finding where a slow request spends its time.

Together they tell a story: metrics show that something is wrong, traces show where, and logs explain why.

Most **managed services** send metrics and logs automatically. For **virtual machines**, you install an **agent** to collect memory, disk and application logs, which the hypervisor can't see from outside.

## The services

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Platform | Amazon CloudWatch | Azure Monitor | Google Cloud Observability |
| Metrics and alarms | CloudWatch metrics and alarms | Azure Monitor metrics and alerts | Cloud Monitoring |
| Logs | CloudWatch Logs | Log Analytics workspaces | Cloud Logging |
| Traces and application monitoring | AWS X-Ray | Application Insights | Cloud Trace |
| Dashboards | CloudWatch dashboards | Azure dashboards and workbooks | Cloud Monitoring dashboards |

## Audit logs: who did what

Separate from application logs, every cloud records **audit logs** of actions taken through its API: who created, changed or deleted which resource, when and from where.

- **AWS CloudTrail**
- **Azure activity log**
- **Cloud Audit Logs** on Google Cloud

Audit logs answer "who changed the firewall rule last night?" They matter for security investigations and compliance, so keep them for as long as your rules require and restrict who can delete them.

## Provider health pages

Sometimes the problem is the provider. Each cloud publishes the status of its services, and a personalised view of events affecting your own resources:

- **AWS Health Dashboard**
- **Azure Service Health**
- **Google Cloud Service Health**, including **Personalized Service Health**

You can usually send these events to your alerting tools too. Checking early saves time: if the provider has an incident you know where the problem is, and if not, you keep looking in your own systems.

## Alerts that matter

Too many alerts and people stop reading them. Good alerts:

- fire on **symptoms users feel**: errors, slow responses, the site being unavailable;
- go to a **team channel** or on-call tool, not one person's inbox;
- say what is wrong and link to a dashboard or a runbook.

Alert on causes such as high CPU only when they reliably lead to user problems. Add a **budget alert**, because a runaway cost is also an incident.

## A starter set for a web app

| Signal | Why |
|---|---|
| Uptime check from outside | Tells you the site is reachable, as users see it |
| Error rate | Rising errors are often the first sign of trouble |
| Response time | Users feel slowness before outright failure |
| CPU and memory | Shows when servers are overloaded or undersized |
| Disk space | Full disks cause sudden failures |
| Log search for errors | Shows the details behind an error spike |

## A worked example

The slow website at nine in the morning:

1. The **uptime check** and **response time** alert fire and post in the team channel.
2. The dashboard shows response time rising while CPU is normal, but database connections are at their limit.
3. A **trace** shows most of each slow request waiting on one database query.
4. The **audit log** shows that a database setting was changed last night. It is changed back, and response times recover.
5. The **provider health page** showed no incident, so the team didn't waste time waiting for the provider.

## Try it

1. Open Amazon CloudWatch, Azure Monitor or Google Cloud Observability in a practice account.
2. Find a metric for any running resource, or for the account's API activity.
3. Open the audit log (CloudTrail event history, the Azure activity log or Cloud Audit Logs) and find your own recent sign-in or action.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Alerting on everything, so real alerts get ignored.
- Monitoring only CPU and not what users experience.
- Forgetting the agent on virtual machines, so memory and disk are invisible.
- Letting audit logs be deleted, or keeping them too briefly.

## Key terms

- **Metric**: a number measured over time.
- **Log**: a timestamped record of an event.
- **Trace**: the path and timing of one request through a system.
- **Agent**: software on a VM that collects extra metrics and logs.
- **Audit log**: a record of who did what through the cloud's API.
- **Alert**: a notification when a condition is met.
