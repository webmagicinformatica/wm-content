# Reliable and resilient: high availability, redundancy, backups and the four golden signals

A payment provider's only database server fails at noon on a busy Saturday. There is a backup, but nobody has ever
restored it, and it takes six hours to work out how. Every shop that uses the provider stops taking card payments.
Afterwards, the board asks two questions: how do we stop one failure from taking everything down, and how will we know
quickly when something is going wrong? The answers are resilient design and good measurement.

## Three operations terms

- **Operational excellence**: running systems well and improving them continuously, with automation, good processes and
  learning from incidents.
- **Reliability**: a system does its job correctly, when users expect it to.
- **High availability**: a system stays up and reachable even when parts of it fail.

## Designing resilient infrastructure

- **Redundancy**: no single point of failure. Run more than one copy of each important component, such as several
  servers behind a load balancer.
- **Replication**: keep copies of data in more than one place. Replicating across **zones** protects against the failure
  of one data centre; replicating across **regions** protects against a wider outage.
- **Scalable infrastructure**: capacity that grows with demand, such as autoscaling, so a busy day doesn't become an
  outage.
- **Backups and recovery**: regular backups, kept separately from the original, and **tested restores**. A backup you
  have never restored is a hope, not a plan.

## Planning recovery: RTO and RPO

| Term | Question | Example |
|---|---|---|
| **RTO** (recovery time objective) | How quickly must the service be back? | Within 15 minutes |
| **RPO** (recovery point objective) | How much data can we afford to lose? | No more than 1 minute of transactions |

Tighter targets need more redundancy and replication, and cost more. The business sets them according to what downtime
and data loss would cost.

## The four golden signals

Google's Site Reliability Engineering practice recommends watching four signals for any user-facing service:

- **Latency**: how long requests take. Watch slow successful requests and slow failures separately.
- **Traffic**: how much demand the system receives, such as requests per second.
- **Errors**: how many requests fail.
- **Saturation**: how full the system is, such as CPU, memory or connection limits. A system near saturation is about to
  slow down or fail.

Dashboards and alerts built on these four give an early, user-focused view of health.

## Processes matter too

Technology alone doesn't make a system reliable. Teams also need:

- **Runbooks**: written steps for handling known problems.
- **Incident response**: clear roles and communication when something breaks.
- **Blameless postmortems**: reviews after incidents that look for causes in systems and processes, not people to blame,
  so lessons are shared and fixed.

## A worked example

The payment provider redesigns its service. The application runs on several instances in two zones behind a load
balancer. The database replicates synchronously to a second zone and asynchronously to another region. It sets an RTO of
fifteen minutes and an RPO of one minute, and tests a restore every month. Dashboards show latency, traffic, errors and
saturation, with alerts on each. When a zone fails during a later test, traffic moves to the other zone automatically, and
the postmortem leads to a faster failover runbook.

## Try it

1. Pick an online service you rely on.
2. Write what would count as latency, traffic, errors and saturation for it.
3. Decide what RTO and RPO you would want for it, and why.

## Exam tips

- **High availability** comes from **redundancy** and **replication** across zones or regions.
- **RTO** is how fast you recover; **RPO** is how much data you can lose.
- The four golden signals are **latency, traffic, errors and saturation**.
- Backups count only if **restores are tested**.

## Key terms

- **Redundancy**: extra copies so there is no single point of failure.
- **Replication**: copying data to more than one location.
- **RTO / RPO**: recovery time objective / recovery point objective.
- **Saturation**: how close a system is to its capacity.
- **Blameless postmortem**: a review of an incident focused on causes, not blame.
