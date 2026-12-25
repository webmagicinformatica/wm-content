# Capstone: a reliability and platform review, and what to learn next

You've learned the parts: SLOs, alerts, incident response, postmortems, golden paths, Backstage, guardrails and metrics. The capstone puts them together in one practical habit: a **reliability and platform review** of a service. Think of it as a regular health check: a few measurements, an honest conversation and a short list of changes for the next quarter.

## What the review covers

| Area | Questions to ask |
|---|---|
| SLOs and error budget | Are there SLOs users would recognise? Is there an agreed error budget policy, and was it followed? |
| Alerting and runbooks | Do burn-rate alerts page on real user impact? Does every page link to a runbook that works? |
| On-call health | How many pages per shift? How many at night? Is load shared fairly? |
| Incidents | What happened in the last quarter? Are postmortem action items done? Any repeats? |
| Capacity and resilience | When was the last load test? Has a chaos experiment or game day tested the key failure modes? |
| Toil | Which manual tasks take the most time? Is toil under half of the team's time? |
| Golden path adoption | Does the service use the paved road? If not, why not? |
| Guardrails | Do policies run in audit or enforce mode? Are exceptions tracked? |
| Delivery | DORA metrics: deployment frequency, lead time, change fail rate, recovery time, rework rate |
| Developer experience and cost | What does the team say slows them down? What does the service cost, and who owns it? |

## A conversation, not an audit

A review is done **with** the owning team, not **to** them. Start with two questions:

1. What do **users** experience? (Look at the SLOs and recent incidents.)
2. What **slows the team down**? (Ask, then check the data.)

The numbers start the conversation; they don't replace it. A team with a low deployment frequency may have a good reason. A team with no SLO may simply not have had time.

## Turn findings into a short plan

A review that produces thirty actions produces none. Pick **three**:

- **one reliability improvement** (for example, add a latency SLO and a burn-rate alert);
- **one toil removal** (for example, automate certificate renewal);
- **one platform improvement** (for example, move the service onto the golden path, or fix the gap that kept it off).

Each needs an owner and a date, and goes into the normal backlog. Review again next quarter.

## The capstone lab

In the capstone lab you review your own `platform-lab` service end to end: run `scripts/review.sh` to collect the facts (SLO status, alerts, policies, Argo CD sync state and DORA metrics from the sample delivery data), fill in `REVIEW.md`, and write your three actions. Then reset the lab.

## Where to go next

- **Deeper observability**: Prometheus, Grafana and OpenTelemetry for metrics, logs and traces.
- **GitOps**: Argo CD in depth, including progressive delivery.
- **Kubernetes certifications**: KCNA, CKA, CKAD and CKS.
- **Backstage**: the Certified Backstage Associate (CBA) from the Linux Foundation.
- **Cloud DevOps certifications** on the cloud you use.

## Keep practising

- Write SLOs for something you run, even a side project.
- Volunteer for postmortem reviews and on-call shadowing.
- Talk to developers about what slows them down, and fix one thing.
- Contribute to open-source platform tools: documentation and bug reports count.

## Try it

1. Pick a service you know and answer the ten review questions in the table.
2. Write the three actions: one reliability, one toil, one platform.
3. Put a date in your calendar to review it again in three months.

## Common mistakes

- Running the review as an audit, so the team becomes defensive.
- Leaving with a long list and no owners.
- Looking only at numbers, without asking the team.
- Never reviewing again, so nothing changes.

## Key terms

- **Reliability and platform review**: a regular check of a service's reliability practice and its use of the platform.
- **Error budget policy**: the agreed response when a service runs out of budget.
- **Golden path adoption**: the share of services using the supported paved road.
