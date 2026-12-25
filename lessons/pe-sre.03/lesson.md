# Choosing SLIs from user journeys: availability, latency, quality and freshness

Your dashboard shows forty graphs: CPU, memory, queue depth, garbage collection, disk I/O. A customer emails to say checkout has been failing all morning, and none of the graphs looks wrong. The graphs measure the machines. A **service level indicator (SLI)** measures what the user experiences, and choosing good ones is the first step of any SLO.

## Start from what users do

Don't start from the metrics you happen to have. Start from **critical user journeys**: the few things users come to your service to do. For an online shop: browse products, search, add to basket, check out. For a CI system: start a pipeline, see results, download artifacts. For an internal API: answer requests from the teams that call it.

For each journey, ask: what does "working" mean to the person doing it? Usually the answer is "it succeeded" and "it was fast enough", sometimes "the data was fresh" or "the answer was correct".

## The SLI menu

Different kinds of systems need different SLIs:

| System type | Typical SLIs |
|---|---|
| Request-driven (APIs, websites) | Availability, latency, quality (full versus degraded answers) |
| Pipelines and batch jobs | Freshness, correctness, coverage (share of data processed) |
| Storage | Durability, throughput, latency |

**Freshness** asks how old the data is when someone reads it ("the report includes orders from the last 10 minutes"). **Quality** asks whether the answer was complete, or a degraded fallback.

## Write every SLI as a ratio

The most useful form for an SLI is:

```text
SLI = good events / valid events  (as a percentage)
```

For availability: requests that succeeded divided by all valid requests. For latency: requests faster than a threshold divided by all valid requests. A ratio always sits between 0% and 100%, so every SLI reads the same way, and SLO targets and error budgets become easy to compute.

**Valid** matters. Decide what to leave out:

- health checks and synthetic probes from your own monitoring;
- traffic from bots you block anyway;
- client errors caused by the user, such as `400 Bad Request` or `404 Not Found` for a mistyped URL.

Server errors (`5xx`) and timeouts count as bad. A `429 Too Many Requests` is a judgment call: if you reject a real user because you lack capacity, it's bad.

## Latency SLIs use thresholds, not averages

An average hides the users who suffer. If 95 requests take 100 ms and 5 take 4 seconds, the average looks acceptable, but one user in twenty is waiting four seconds. So write latency as a share of requests under a threshold:

```text
latency SLI = requests served in under 300 ms / valid requests
```

You can have two latency SLIs for one journey, for example "90% under 300 ms" for the typical experience and "99% under 1 second" for the long tail.

## Measure close to the user

Where you measure changes what you see:

- **Load balancer or gateway** metrics and logs are close to the user and see every request that reached you, including ones your application failed to answer.
- **Application metrics** are rich, but miss requests that never arrive, for example when every pod has crashed.
- **Synthetic probes** test a journey from outside on a schedule, which helps for low-traffic services.
- **Real-user monitoring** in the browser or app sees what users actually experience, including their network.

Many teams use load balancer or gateway metrics as the main SLI and synthetic probes as a backup.

## Keep it small

Choose two or three SLIs per critical journey: ones you would actually act on. Metrics about dependencies, CPU or queue depth still belong on dashboards for debugging, but not in your SLOs.

## A worked example

A checkout API:

- **Availability**: `POST /checkout` responses that are not 5xx, out of all checkout requests except health checks, measured at the load balancer.
- **Latency**: checkout requests answered in under 800 ms, out of the same valid requests.
- **Quality**: orders confirmed with full payment details rather than "we'll confirm by email" fallbacks.

## Try it

1. Pick a service you know and write down its two or three critical user journeys.
2. For one journey, write an availability SLI and a latency SLI as good events over valid events.
3. List what you will exclude as not valid, and where you will measure.

## Common mistakes

- Using CPU or memory as SLIs: users don't feel CPU.
- Using average latency instead of a threshold.
- Counting health checks, which make the service look healthier than it is.
- Measuring only inside the application, so a total outage shows no errors at all.

## Key terms

- **SLI**: service level indicator, a measure of the service as users experience it.
- **Critical user journey**: one of the few tasks users come to the service to do.
- **Valid events**: the events that count toward an SLI after exclusions.
- **Freshness**: how recent the data is when someone reads it.
