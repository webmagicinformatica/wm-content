# Disaster recovery basics: RTO, RPO, backups and multi-region designs

At two in the morning, a script meant for a test database runs against the live one and deletes every order from the past week. How quickly can you be back in business, and how many orders are gone for good? Disaster recovery is about answering those two questions before anything goes wrong.

## What counts as a disaster

In the cloud, a disaster is anything that stops your service or destroys data, not only fires and floods:

- a zone or a whole region has an outage;
- a bad deployment breaks the application;
- someone deletes data by mistake;
- ransomware encrypts your files;
- a configuration mistake cuts off access.

Several of these, such as deletion and ransomware, are not solved by running in more places, because the damage is copied everywhere. That is why backups matter so much.

## RTO and RPO

Two numbers describe what the business needs:

- **RTO (recovery time objective)**: how long you can be down. An RTO of four hours means service must be back within four hours of the failure.
- **RPO (recovery point objective)**: how much data, measured in time, you can afford to lose. An RPO of fifteen minutes means you need a copy no older than fifteen minutes.

Picture a timeline with the failure in the middle. RPO looks backwards to the last good copy; RTO looks forwards to the moment you are running again.

A simple way to remember them: RPO is how many pages of your diary you can lose; RTO is how long you can go without a diary.

The business, not the technical team alone, should set these numbers, because shorter targets cost more.

## Backups are the base

Every recovery plan starts with backups. Good backups are:

- **Automatic**: scheduled, not left to memory.
- **Tested**: you restore from them regularly. A backup you have never restored is a hope, not a plan.
- **Kept somewhere else**: in another zone, region or account, so one failure cannot destroy both the data and its copy.
- **Protected from deletion**: immutable or locked backups cannot be changed or deleted for a set period, even by an administrator, which helps against ransomware and mistakes.

## The four classic strategies

From cheapest and slowest to most expensive and fastest:

| Strategy | What runs in the recovery location | Typical recovery | Relative cost |
|---|---|---|---|
| Backup and restore | Only backups | Hours or longer | Lowest |
| Pilot light | Core pieces, such as a database copy, kept up to date; the rest is built on demand | Tens of minutes to hours | Low |
| Warm standby | A smaller full copy of the system, always running, scaled up when needed | Minutes | Higher |
| Active-active (multi-site) | Full systems in two or more places, all serving traffic | Close to zero | Highest |

The recovery times in the table are only a rough guide. Your real numbers depend on your data size, automation and testing.

## Multi-zone versus multi-region

- **Multi-zone**: running across availability zones in one region protects against the failure of a data centre. It is relatively cheap and often a setting on managed services.
- **Multi-region**: a copy in a second region protects against a whole region failing. It costs more, because you pay for resources and data transfer in two places, and it is more complex to run.

Most workloads should be multi-zone. Multi-region is for systems whose RTO and RPO justify the extra cost.

## Provider services

Each provider has backup and recovery services. The ideas are the same everywhere:

- **AWS**: AWS Backup for central backup policies, AWS Elastic Disaster Recovery for replicating servers to a recovery region.
- **Microsoft Azure**: Azure Backup, and Azure Site Recovery for replicating virtual machines.
- **Google Cloud**: Backup and DR Service.

## A worked example

An online shop decides it can be down for at most two hours (RTO) and can lose at most five minutes of orders (RPO).

- Nightly backups alone would fail the RPO: up to a day of orders could be lost.
- So the database replicates continuously to a second region, with point-in-time backups protected by a lock. That meets the five-minute RPO.
- The web servers are rebuilt from images in the second region when needed: a pilot light design that can meet a two-hour RTO if it is automated and practised.
- Every quarter, the team runs a recovery drill and measures the real RTO and RPO.

## Try it

1. Pick an application you know, such as a school website or a small shop.
2. Write down its RTO and RPO in plain words: how long can it be down, and how much data can it lose?
3. Choose one of the four strategies that fits those numbers, and say why.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Never testing a restore.
- Keeping backups in the same account and region as the data they protect.
- Thinking replication is a backup. A deletion is replicated too.
- Choosing active-active for a system that could accept an hour of downtime.
- Setting RTO and RPO without asking the business what it can accept.

## Key terms

- **RTO**: recovery time objective, the longest acceptable downtime.
- **RPO**: recovery point objective, the most data loss acceptable, measured in time.
- **Immutable backup**: a backup that cannot be changed or deleted for a set period.
- **Pilot light**: a recovery design that keeps only core pieces running in the recovery location.
- **Warm standby**: a smaller, always-running copy of the system that can scale up.
- **Active-active**: full systems in several locations, all serving traffic.
