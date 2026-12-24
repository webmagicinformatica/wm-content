# Lab: Write SLOs and a resilience plan for a service

**Goal:** define how reliable a service should be, work out its error budget, separate an internal SLO from a customer SLA, and plan for failure.

**Where and cost:** a document or spreadsheet of your choice (Google Docs or Sheets work well), plus the Gemini app (gemini.google.com) with a personal Google account. Free. About 25 minutes.

**Before you start**

Pick the service you'll write about: the made-up **customer website** from your migration table, or the **Cloud Run service** from the compute lab. Create a document named `Reliability plan`.

## Write two SLIs

A **service level indicator (SLI)** measures one aspect of reliability, best written as "the share of ... that ...". Write two:

1. **Availability:** "The share of valid HTTP requests that return a successful response."
2. **Latency:** "The share of valid HTTP requests that complete in less than 300 milliseconds."

Adjust the threshold to suit your service.

## Set SLOs and work out error budgets

A **service level objective (SLO)** is the target for an SLI over a period. Set one for each, over **30 days**:

1. **Availability SLO:** 99.9% of requests succeed.
2. **Latency SLO:** 99% of requests complete in under 300 ms.

Now the **error budget**: the amount of failure the SLO allows.

- Time-based view of 99.9% over 30 days: 30 days × 24 hours × 60 minutes = 43,200 minutes. 0.1% of that is about **43 minutes** of unavailability.
- Request-based view: if the site serves 2,000,000 requests in 30 days, 0.1% is **2,000 failed requests**.

Ask the Gemini app to check your arithmetic: `Check my error budget: 99.9% availability over 30 days and over 2,000,000 requests.` Compare its answer with yours.

While budget remains, the team can release new features. When it runs out, the team focuses on reliability.

## Write an SLA

A **service level agreement (SLA)** is a promise to customers, usually with consequences such as service credits if it is missed. Write one, for example:

- "We guarantee 99.5% monthly availability. If we miss it, customers receive a service credit."

Then explain in one sentence why it is **looser than the SLO**: the internal SLO is stricter, so the team gets warned and fixes problems before the customer promise is at risk.

## Add a resilience plan

Write short answers to each:

1. **Zones or regions:** for example, run in several zones of one region; keep a standby option in a second region for a regional outage.
2. **What is replicated:** for example, the database has a standby in another zone, and static content is served through Cloud CDN.
3. **Backups:** how often (for example, daily, kept for 30 days) and where (a different region).
4. **RTO** (recovery time objective, how long you can be down): for example, 1 hour.
5. **RPO** (recovery point objective, how much data you can lose): for example, 15 minutes.
6. **Golden signal alert:** which of the four golden signals, **latency, traffic, errors and saturation**, would alert first in a traffic spike. Usually **saturation** (resources filling up) or **latency** rises first, before errors appear.

## Check your work

Your document has two SLIs, two SLOs with error budgets, an SLA with a reason, and a resilience plan with RTO, RPO and a golden-signal alert.

## Clean up

Nothing to delete. Keep the document: it is a good summary of reliability ideas for your final review.
