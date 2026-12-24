# The operational excellence pillar: readiness, incidents, automation and continuous improvement

A new service launches on time. Two weeks later it slows down every evening, the alert goes to a mailbox nobody reads, the fix is a manual change in the console that nobody records, and the same problem returns a month later. Nothing about the design was wrong; the way it is **run** was. The **operational excellence** pillar of the Google Cloud Well-Architected Framework is about running workloads well, from launch onward.

## The five principles

The pillar groups its guidance into five principles:

1. **Ensure operational readiness and performance using CloudOps**
2. **Manage incidents and problems**
3. **Manage and optimise cloud resources**
4. **Automate and manage change**
5. **Continuously improve and innovate**

They work together: incidents feed improvement, improvement changes automation, and automation makes the next launch more ready.

## 1. Operational readiness and performance

- Define **SLOs** (service level objectives) from what users experience, such as availability and latency, and measure them with SLIs.
- Write **runbooks** for known failures and routine tasks.
- Plan **capacity** and check **quotas** before launch and before peak events.
- Hold a **launch readiness review**: monitoring, alerting, runbooks, on-call, rollback plan and load test results are in place before go-live.

## 2. Incidents and problems

- **On-call** rotations with clear escalation paths.
- **Alerting** on symptoms users feel, tied to SLOs, sent to channels people watch; each alert links to a runbook.
- An **incident** process with roles, such as an incident commander and a communications lead.
- **Postmortems** after significant incidents: blameless, focused on causes and actions. **Problem management** removes the underlying cause so incidents don't repeat.

## 3. Manage and optimise resources

- **Right-size** machines from real utilisation.
- Use **autoscaling** so capacity follows demand.
- **Clean up** idle and unused resources: unattached disks, idle VMs, old snapshots, unused IP addresses.
- Label resources so you know who owns them and what they cost.

## 4. Automate and manage change

- **Infrastructure as code** (Terraform, Infrastructure Manager) so environments are reproducible and changes are reviewed.
- **CI/CD** pipelines (Cloud Build, Cloud Deploy) for every change, with automated tests.
- **Progressive rollouts**, such as canary releases, with automated rollback when SLOs degrade.
- No manual console changes in production: toil is a signal to automate.

## 5. Continuously improve and innovate

- Regular **operational reviews** of SLOs, incidents, toil and cost.
- **Feedback loops**: postmortem actions tracked to completion, runbooks updated, alerts tuned.
- Make time to adopt better managed services and tools as they appear.

## Observability and AI assistance

- **Cloud Monitoring**, **Cloud Logging** and **Cloud Trace** give the signals.
- **Gemini Cloud Assist** helps you investigate problems, understand logs and configuration, and design and optimise resources using natural language.
- **Active Assist** provides **recommenders** and insights, such as idle resources, VM right-sizing and excess IAM permissions, which you can review and apply.

## Turning the pillar into a design review checklist

| Principle | Ask |
|---|---|
| Readiness | Are SLOs, runbooks, capacity plans and a launch review defined? |
| Incidents | Who is on call, how are alerts routed, and when is a postmortem written? |
| Resources | Is autoscaling set? Who reviews recommendations and idle resources? |
| Change | Is everything in code and deployed by a pipeline with progressive rollout? |
| Improvement | When are operational reviews held, and who tracks actions? |

## Worked example

Return to the slow evening service. A review against the pillar finds: no latency SLO, an alert sent to an unwatched mailbox, manual console changes and no postmortem. The team adds a latency SLO with a burn-rate alert to the on-call rotation, writes a runbook, moves the configuration into Terraform with a Cloud Deploy canary, enables autoscaling, and holds a postmortem. Its action, a database index, is tracked to completion and the evening slowdown stops recurring.

## Try it

Active Assist recommendations are free to read.

1. In Cloud Shell, list idle VM recommendations for a zone:
   `gcloud recommender recommendations list --project=PROJECT_ID --location=us-central1-a --recommender=google.compute.instance.IdleResourceRecommender`
2. List right-sizing recommendations:
   `gcloud recommender recommendations list --project=PROJECT_ID --location=us-central1-a --recommender=google.compute.instance.MachineTypeRecommender`
3. An empty result just means there is nothing to recommend yet.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "The same incident keeps coming back" points to postmortems and problem management, not more alerts.
- "Manual changes cause outages" points to infrastructure as code, CI/CD and progressive rollouts.
- Alerts should be on user-facing symptoms tied to SLOs, with runbooks.
- Active Assist recommenders find idle and oversized resources.

## Key terms

- **CloudOps:** the practices and tools for running workloads on the cloud.
- **Runbook:** written steps for a known task or failure.
- **Postmortem:** a blameless review of an incident with tracked actions.
- **Toil:** manual, repetitive operational work that can be automated.
