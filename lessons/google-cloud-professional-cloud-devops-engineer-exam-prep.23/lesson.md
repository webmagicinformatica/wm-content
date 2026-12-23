# SLIs, SLOs and SLAs: choosing what to measure

Your team runs an online shop. One morning the dashboards are green: CPU is low, memory is fine, every server is up. Yet the support inbox fills with messages from shoppers who could not pay. Nothing you measured was wrong. You were simply measuring the wrong things.

Site reliability engineering (SRE) fixes this by starting from the user. This page explains the three terms the whole practice rests on, the service level indicator (SLI), the service level objective (SLO) and the service level agreement (SLA), and how to choose each one well.

## SRE in one line

SRE treats **reliability as a feature you budget for**, not a goal of "never fail". You decide how reliable a service must be, measure it honestly, and spend any spare reliability on change. SRE also names **toil**: manual, repetitive work that grows with the service and could be automated.

## SLIs: a ratio of good events to valid events

An SLI is a number that tells you how well the service is doing *from the user's point of view*. The most useful form is a ratio:

```text
SLI = good events / valid events x 100%
```

- **Valid events** are the events you count at all. You usually leave out health checks, synthetic test traffic and requests that are not real user actions.
- **Good events** are the valid events that went well.

Common SLI types:

| SLI type | Good event | Fits |
|---|---|---|
| Availability | The request succeeded (for example, not an HTTP 5xx) | Request and response services |
| Latency | The request finished faster than a threshold, for example 500 ms | User-facing pages and APIs |
| Quality | The response was complete, not a degraded fallback | Services that degrade gracefully |
| Freshness | The data shown was updated recently enough | Pipelines, reports, search indexes |


## Where to measure

The same SLI gives different numbers depending on where you measure it.

- **At the load balancer**: sees every request that reaches you, including ones your service failed to answer. It is close to the user and cheap to collect.
- **In the service**: application logs and metrics give rich detail, but miss requests that never reached the code, for example when the service is down.
- **At the client**: browser or mobile instrumentation is closest to what users feel, but it also includes their own slow networks and is harder to collect.

A practical rule: measure as close to the user as you can while the signal stays reliable and cheap. For most web services, that means the load balancer or the service's request metrics.

You can also count events in two ways:

- **Request-based**: count good requests divided by all valid requests over the period.
- **Windows-based**: split time into short windows (for example one minute), mark each window good or bad (for example, good if 95% of its requests succeeded), then count good windows divided by all windows.

Request-based SLIs weight busy times more heavily. Windows-based SLIs treat every minute equally, so a bad quiet hour counts as much as a bad busy hour.

## SLOs: a target over a window

An SLO is a target for an SLI over a period of time, for example "99.9% of checkout requests succeed, measured over a rolling 28 days".

- A **rolling window** (often 28 or 30 days) always looks back the same distance from today. A 28-day window always contains four of each weekday, so weekly patterns do not distort it. It never resets, so a bad day stays visible for four weeks.
- A **calendar window** (for example a calendar month) resets at the start of each period. It matches business reports and contracts, but a failure on the last day of the month and one on the first day are treated very differently.

Set the SLO at the level where users stop being happy, not at 100%. No real system reaches 100%, and chasing it stops all change.

## SLAs: promises with consequences

An SLA is a contract with customers. If the service falls below the agreed level, there is a consequence, usually service credits or a refund. SLAs are written by the business and legal teams, often on a calendar month.

Always set the SLA **looser than the SLO**. The SLO is your internal early warning: when you miss it, you still have room to act before you break a promise that costs money.

## Worked example: a checkout journey

Shoppers go from the cart to payment to the confirmation page. The checkout service sits behind a load balancer and calls a payment provider.

| Item | Choice |
|---|---|
| Valid events | Checkout requests from real users, not health checks |
| Availability SLI | Requests that did not return a 5xx, divided by valid requests, measured at the load balancer |
| Latency SLI | Requests that completed in under 500 ms, divided by valid requests |
| SLO | 99.9% availability and 99% under 500 ms, over a rolling 28 days |
| SLA | 99.5% monthly availability, with service credits below it |

The SLO line (99.9%) sits above the SLA line (99.5%). If the SLI falls below 99.9%, the team acts long before customers are owed credits. The numbers are illustrative.

## Try it

1. Pick one service you know and write down its most important user journey in one sentence.
2. Write one availability SLI and one latency SLI for it as "good events / valid events". Say which events you leave out.
3. Decide where you would measure each one: load balancer, service or client, and why.
4. Choose an SLO and a window (rolling 28 days or calendar month) and write a looser SLA beside it.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- An SLI is a **ratio of good to valid events**. Options that measure CPU or memory are rarely good SLIs: they describe machines, not users.
- "Closest to the user, but practical" usually points to measuring at the **load balancer**.
- The **SLA is always looser** than the SLO. An answer that sets them equal, or the SLA tighter, is wrong.
- A target of **100%** is never the right SLO.
- Rolling windows suit engineering decisions; calendar windows suit contracts and reports.

## Key terms

- **SLI (service level indicator)**: a measured ratio of good events to valid events.
- **SLO (service level objective)**: a target for an SLI over a time window.
- **SLA (service level agreement)**: a contract with consequences if a level is missed.
- **Toil**: manual, repetitive, automatable work that grows with the service.
- **Rolling window**: a period that always looks back the same distance from now.
- **Windows-based SLI**: an SLI that counts good time windows instead of good requests.
