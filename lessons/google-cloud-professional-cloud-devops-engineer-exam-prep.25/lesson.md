# Managing the service lifecycle and feedback loops

A new service goes live on a Friday. Nobody wrote a runbook, the alerts point at an engineer who has left, and the old service it replaced is still running, still billing and still holding customer data. Each of these problems belongs to a different stage of the service's life. Site reliability engineering (SRE) treats that whole life as something to manage, from the first plan to the last deleted bucket.

## The lifecycle stages

| Stage | What happens | The main question |
|---|---|---|
| **Plan** | Design, dependencies, SLOs drafted, capacity estimated | What must this service do, and how reliably? |
| **Launch** | Production readiness review, gradual rollout | Is it safe to put users on it? |
| **Operate** | On-call, alerts, incidents, error budgets | Is it meeting its SLOs today? |
| **Maintain** | Patching, upgrades, dependency updates, cost tuning | Is it staying healthy as things around it change? |
| **Retire** | Traffic drained, dependencies removed, data handled | Can it be switched off without harm? |

The arrow does not end at retirement. What you learn while operating a service flows back into planning the next change: that is the **feedback loop**.

## Launch: the production readiness review

A **production readiness review (PRR)** is a check, before launch, that a service can be run safely in production. Many teams use a launch checklist. A useful one covers:

- **SLOs**: availability and latency SLOs agreed, with an error budget policy.
- **Monitoring and alerts**: dashboards for the SLIs, burn-rate alerts that reach a real on-call rotation.
- **Runbooks**: short instructions for the alerts that can fire, linked from the alert itself.
- **Capacity**: a load test at expected peak plus headroom, and quotas checked.
- **Rollout and rollback**: a gradual rollout (for example a canary) and a tested way back.
- **Dependencies**: what it calls, what happens when each one fails, and who owns each one.
- **Security and data**: least-privilege service accounts, secrets in Secret Manager, backups that have been restored at least once.

A PRR is not a gate to slow teams down. It finds the gaps while they are still cheap to fix.

## Operate and maintain

Operating means meeting the SLOs day to day: responding to alerts, running incidents and spending the error budget wisely. Maintaining means keeping the service healthy as its world changes: base images and dependencies updated, runtimes and GKE versions upgraded, and cost reviewed. Both stages produce the data that feeds the loop.

## Retiring a service safely

Retirement is a project, not a delete command.

1. **Announce** the deprecation and a date to the service's users, and offer the replacement.
2. **Drain traffic**: move callers to the replacement, then watch request metrics until they reach zero. Keep the service running a little longer to catch late callers.
3. **Remove dependencies**: DNS records, load balancer routes, IAM bindings, service accounts, firewall rules, scheduled jobs, alerts and dashboards, and entries in other services' configuration.
4. **Handle data**: keep what your retention rules require (for example by exporting to Cloud Storage with a retention policy), and delete the rest. Write down what you kept and why.
5. **Delete resources** and check billing for anything still charging.

## Feedback loops

A feedback loop turns what happened into what you do next. Common sources:

- **Postmortems**: each action item becomes a backlog ticket with an owner and a priority.
- **DORA metrics**: the DevOps Research and Assessment (DORA) software delivery metrics measure **deployment frequency**, **change lead time**, **change failure rate** and **failed deployment recovery time** (time to restore service). DORA's research has added further measures over time, such as rework rate, so check the current DORA guidance.
- **SLO reviews**: a regular look at whether each SLO is met, too loose or too strict, and whether the error budget policy was followed.
- **User feedback**: support tickets and user research reveal problems no metric shows.

The loop only works if these sources change the backlog. A postmortem whose actions never get done teaches nothing.

## Toil budgets and automation

**Toil** is manual, repetitive work that grows with the service and has no lasting value: restarting a stuck job by hand, rotating a certificate by hand, copying release notes. Google's SRE practice caps toil at a share of each engineer's time (half is the commonly quoted ceiling) so that the rest goes to engineering.

To choose what to automate first, rank toil by **frequency multiplied by time**, and by **risk**: a rare task that causes outages when done wrong can matter more than a frequent harmless one.

## Worked example

A team runs a booking API. Their monthly review shows:

- Change failure rate has risen: three of the last ten releases needed a rollback.
- Two postmortems both name "no integration test for the payment provider".
- On-call spends hours each week restarting a stuck report job.

They add an integration test stage to the pipeline (postmortem action), make the report job retry and alert on failure (toil removed), and tighten their canary step. The next month, the change failure rate drops. The loop has done its job.

## Try it

1. Pick a service you know and place it on the lifecycle: plan, launch, operate, maintain or retire.
2. Write a five-line launch checklist for it: SLOs, alerts, runbook, capacity, rollback.
3. Estimate its four DORA metrics roughly from memory or from your pipeline history.
4. List three toil tasks and rank them by frequency times time.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- A question about "before launch" usually points to a **production readiness review**: SLOs, alerts, runbooks, capacity and rollback.
- Retiring a service starts with **draining traffic and checking dependencies**, not with deleting resources.
- **Postmortem action items** must reach the backlog with owners; that is the feedback loop.
- Know the DORA metrics: deployment frequency, change lead time, change failure rate and recovery time.
- When engineers spend most of their time on repetitive manual work, the answer is to **measure and automate toil**.

## Key terms

- **Production readiness review (PRR)**: a pre-launch check that a service can be run safely.
- **Runbook (playbook)**: step-by-step instructions for handling a specific alert or task.
- **DORA metrics**: software delivery measures of speed and stability.
- **Feedback loop**: a process that turns operational data into planned changes.
- **Toil**: manual, repetitive, automatable work with no lasting value.
