# Troubleshooting and root cause analysis: a method, the tools and blameless postmortems

It is 2 a.m. and the checkout service is returning errors to one customer in five. Three engineers join the call. One restarts pods, one scrolls through logs, one blames the database. An hour later the errors stop and nobody is sure why. Next month it happens again. Troubleshooting without a method is guesswork. A repeatable method, the right signals and a blameless review afterwards turn an outage into a lasting fix.

## A method

1. **Define the impact.** Who is affected, since when, and how badly? Check it against your SLOs: is the error budget burning?
2. **Gather signals.** Metrics, logs, traces, errors and recent changes, for the affected service and its dependencies.
3. **Form hypotheses.** List possible causes that fit all the signals, not only the first one you noticed.
4. **Test** each hypothesis with the cheapest check first: a query, a comparison between healthy and unhealthy instances, a rollback in one region.
5. **Fix**, or mitigate first. Restoring service (rolling back, shifting traffic, adding capacity) comes before finding the deep cause.
6. **Verify** that the user-facing signal has recovered, not only that a server looks healthy.

## The tools

| Tool | What it tells you |
|---|---|
| **Cloud Monitoring** dashboards and alerts | What changed in latency, errors, traffic and saturation, and when |
| **Logs Explorer** and Log Analytics | Detailed events; filter by service, severity, time and request |
| **Error Reporting** | Application errors grouped by cause, with first-seen time and counts |
| **Cloud Trace** | Where time goes in one request across services |
| **Cloud Profiler** | Which functions use CPU or memory in production, continuously |
| **Gemini Cloud Assist** investigations | An AI-assisted analysis of logs, metrics and recent changes that suggests likely causes for you to check |

Treat AI suggestions as hypotheses to test, not as answers.

## Recent changes first

Most incidents follow a change. Look early at:

- **Admin Activity audit logs**: who changed what configuration, and when.
- **Deployment history**: Cloud Deploy releases, Cloud Run revisions, GKE rollouts.
- Feature flags, configuration files and dependency updates.

If the incident started minutes after a change, rolling it back is often the fastest mitigation.

## Asking why, more than once

The **five whys** technique asks "why" repeatedly until you reach causes you can fix in the system. Real incidents usually have several **contributing factors**: a bad configuration, a missing test, a missing alert, an unclear runbook. "Engineer X made a mistake" is never a root cause. Ask instead why the system let the mistake reach production.

## Blameless postmortems

A **postmortem** is a written review of an incident. **Blameless** means it focuses on systems and processes, not on people, so engineers share what really happened. A good postmortem has:

- a **summary** and the **impact** (users, duration, SLO budget used);
- a **timeline** from first signal to full recovery;
- the **root cause** and contributing factors;
- what went well and what went badly;
- **action items**, each with an **owner** and a due date.

## Turning findings into fixes

- **Alerts** on symptoms users feel, such as SLO burn rate, routed to people who will act.
- **Runbooks** for the steps that worked.
- **Automation** for steps that were manual and slow, such as a rollback.
- **Design changes**: a policy check, more capacity headroom, a canary stage.

Track the action items like any other work, and review them until they are closed.

## Worked example: misconfiguration and inconsistent monitoring

A health records software company (as in the EHR Healthcare case study) has outages caused by misconfigured systems, spikes it cannot absorb and inconsistent monitoring; its alerts arrive by email and are often ignored. In one incident:

1. Impact: API error rates rise for one region's customers.
2. Signals: Monitoring shows errors from 09:12; Error Reporting shows a new database connection error; Trace shows calls timing out.
3. Recent changes: the audit log shows a configuration change at 09:10 that lowered the connection limit.

```bash
gcloud logging read 'logName:"cloudaudit.googleapis.com%2Factivity" AND timestamp>="2026-12-01T09:00:00Z"' \
  --limit=20 --format='table(timestamp, protoPayload.methodName, protoPayload.authenticationInfo.principalEmail)'
```

4. Fix: roll back the configuration; errors stop.
5. Postmortem action items: configuration through reviewed infrastructure as code with a policy check (owner: platform team); SLO burn-rate alerts to the on-call engineer instead of email (owner: SRE lead); one standard monitoring dashboard for every service (owner: observability team).

## Try it

1. In a test project, open **Logging > Logs Explorer** and run the query above with a recent timestamp. Find your own recent changes.
2. Open **Error Reporting** and **Trace** to see what they show for any service you run. An empty project shows nothing yet, which is fine.
3. Write a one-page postmortem for a small problem you remember, using the headings above.
4. Nothing to clean up: you only read logs and wrote notes.

## Exam tips

- Mitigate first (roll back, shift traffic), then find the root cause.
- "Find which code path is slow in production" points to Cloud Profiler; "which service in the chain is slow" points to Cloud Trace.
- "Alerts are ignored" points to symptom-based alerts on SLOs routed to on-call, not more email.
- Postmortems are blameless and end with owned, tracked action items.

## Key terms

- **Root cause:** the underlying condition that, if fixed, stops the problem recurring.
- **Contributing factor:** a condition that made the incident possible or worse.
- **Mitigation:** an action that restores service before the root cause is fixed.
- **Blameless postmortem:** an incident review focused on systems, not individuals.
