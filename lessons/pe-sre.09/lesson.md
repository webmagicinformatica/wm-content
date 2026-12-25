# Capacity planning and load testing

The marketing team has planned a big sale for next Friday, and they mention it to engineering on Wednesday. On Friday morning, traffic triples, latency climbs, the database runs out of connections, and checkout fails for an hour. The servers weren't broken. Nobody knew how much load the service could take, or that a spike was coming. **Capacity planning** is how you avoid that.

## Two kinds of growth

- **Organic growth**: more users over time, usually smooth and visible in your metrics. Forecast it from history, for example with a weekly growth trend.
- **Inorganic growth**: a launch, a sale, a marketing campaign, a big new customer, a news event. It is sudden, and your metrics can't predict it.

For inorganic growth, the most important tool is a conversation: ask product and marketing for launch dates and expected numbers early, and make "tell SRE" part of the launch checklist.

## Know each service's limit

Capacity planning needs one number per service: **how much load one instance can take before it breaks its SLO**. For a web service that is usually requests per second per instance at which latency, for example the 95th percentile (p95), crosses the SLO threshold or errors start.

Don't guess this number. Measure it with a **load test**.

## Load test types

| Type | What it does | What it finds |
|---|---|---|
| Smoke | A few users, briefly | The test and the service work at all |
| Average load | Expected normal traffic | Baseline latency and resource use |
| Stress | Beyond expected traffic, step by step | Where it breaks, and how |
| Spike | A sudden jump in traffic | Whether autoscaling and queues keep up |
| Soak | Normal load for hours | Memory leaks, slow resource exhaustion |

Common tools are **k6**, **Locust**, **Apache JMeter** and **Gatling**. A small k6 stress test looks like this:

```javascript
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  stages: [
    { duration: '2m', target: 50 },
    { duration: '2m', target: 100 },
    { duration: '2m', target: 200 },
  ],
  thresholds: { http_req_duration: ['p(95)<300'] },
};

export default function () {
  const res = http.get('https://staging.example.com/api/products');
  check(res, { 'status is 200': (r) => r.status === 200 });
}
```

The stages raise the number of virtual users step by step, and the threshold fails the run if p95 latency goes above 300 ms. Watch where latency bends upward: that is the limit.

## Make the test realistic

- Test a **production-like environment**: same instance sizes, same limits, realistic data volume.
- Use a **realistic traffic mix**: browsing, searching and checkout in real proportions, not one URL.
- Judge it by **SLIs** (latency thresholds, error ratio), not just "it stayed up".
- Never load test a third party's API, or production, without agreement.

## Headroom and redundancy

Never plan to run at 100% of the limit. Plan for **headroom**, for example running at 60 to 70% of the measured limit at peak, so that:

- a spike above forecast still fits;
- losing one zone or one instance still leaves enough capacity. Having one more instance than you need is called **N+1**; two more is **N+2**.

## Autoscaling helps, with limits

On Kubernetes:

- The **Horizontal Pod Autoscaler (HPA)** adds and removes pods based on CPU, memory or custom metrics such as requests per second.
- **KEDA** scales on events, such as queue length, and can scale to zero.
- **Cluster Autoscaler** or **Karpenter** adds nodes when pods can't be scheduled.

Scaling takes time: new nodes can take minutes, and new pods need to start and warm up. So keep a sensible **minimum** of replicas, scale before you need it for known events, and load test the scaling itself with a spike test.

## Capacity is more than CPU

Check the other limits too: cloud **quotas**, database **connection limits**, rate limits on dependencies, disk and network throughput, and licence limits. The sale in the opening story failed on database connections, not CPU.

## Try it

1. Pick a service and write down its expected peak traffic for the next quarter, including known launches.
2. Run a short stress test (in a test environment) and find the load at which p95 latency crosses your threshold.
3. Divide your expected peak by that per-instance limit, add headroom and one spare, and compare with what you run today.
4. Delete any test environment you created.

## Common mistakes

- Planning only for organic growth and being surprised by launches.
- Load testing one endpoint with no realistic mix or data.
- Running at 95% of capacity with no headroom for failure.
- Trusting autoscaling to react instantly to a sudden spike.

## Key terms

- **Capacity planning**: making sure enough resources exist for expected load, with headroom.
- **Load test**: generating traffic on purpose to measure how a service behaves.
- **Headroom**: spare capacity kept for spikes and failures.
- **N+1**: one more instance or zone than the load needs.
