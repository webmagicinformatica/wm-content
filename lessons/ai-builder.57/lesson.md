# Capstone 3: an AI app in production, with real numbers and lessons

A demo answers well on the day you show it. A product keeps answering well at 2 in the morning, when the provider is slow, a user pastes their phone number, and a prompt change went out without a test. This capstone takes your Copilot, or one of your capstone apps, to a production-ready state and proves it with numbers from your own runs.

## The brief

Run your app as a **container behind an API key**, locally with Docker Compose or in the cloud, with these switched on:

- **tracing** of every request (handler, retrieval, model calls, tools);
- **cost reporting** per request, per user and per day from the usage log;
- **per-user limits** with a friendly 429 message;
- a **feedback button** that stores thumbs up or down with the request id.

## The readiness review: six gaps

The gap between a demo and a product falls into six areas. Use them as a checklist, and put **evidence** beside every tick.

| Gap | The question | Evidence |
|---|---|---|
| **Reliability** | Does it survive slow and failing providers? | Timeouts, retries, fallback model, a fault-injection run |
| **Grounding** | Are answers based on your sources, with "I don't know"? | Citations, grounding check, eval results on no-answer questions |
| **Measurement** | Do you know if it works? | Golden set pass rate, judge calibration, results per version |
| **Actions** | Can it only do what it should? | Read and write split, approvals, limits in code, scenario tests |
| **Operations** | Can you run, watch and pay for it? | Traces, dashboards, cost report, limits, alerts, runbook |
| **Safety** | Is it hard to misuse and safe with data? | Injection test results, PII redaction in logs, retention, AI label |

## Numbers that matter

Drive the app with a small, repeatable load script and record:

- **p95 latency** and **time to first token** (TTFT) for streaming;
- **cost per request** and **per user** (with prices from the provider's current pricing page, or your illustrative table, labelled);
- **evaluation pass rate** on your golden set;
- **error rate** by type;
- **injection test results**: how many cases got through.

Small numbers from a Codespace are fine. What matters is that they are **real, measured the same way each time**, and dated.

## The runbook

A **runbook** is what someone on call follows at 2 in the morning. Keep one page per incident:

- **Provider is down or slow**: how to confirm (error rate, traces), switch to the fallback model or provider, tell users, and switch back.
- **Cost spike**: find the top users, features and prompts in the cost report, tighten limits, disable the expensive feature if needed.
- **Bad answers**: find examples through thumbs-down feedback and request ids, open their traces, roll back the last prompt or model change, add the cases to the golden set.

Each entry names the dashboards, commands and people involved.

## What usually breaks in the first week

- **Cold starts**: the first request after a quiet period is slow; keep an instance warm for user-facing endpoints or warn users.
- **Missing limits**: one script or one user runs up the bill.
- **Logs full of personal data**: raw prompts in logs and traces, with no masking or retention.
- **A prompt change without an eval**: a "small wording fix" drops the pass rate, and nobody notices until feedback turns negative.

## Keep the loop going

Production is where learning starts. Read traces and thumbs-down feedback every week, turn real failures into golden-set cases, re-run the evaluation and injection suites on every change, and repeat the readiness review after each significant release.

## Worked example: a readiness entry

```markdown
## Operations
- [x] Traces: every request in Jaeger with retrieve, rerank and model spans (screenshot)
- [x] Cost report: 0.0031 per request (illustrative prices), top user 18% of spend
- [x] Limits: 429 with a reset time after 20,000 tokens per user per day
- [ ] Alerts: cost per hour alert not yet set up (owner: Asha, due Friday)
```

An honest open item is better than a false tick.

## Try it

1. Copy the six-gap table into a `READINESS.md` file.
2. For each gap, write the one piece of evidence you already have, and the one you still need.
3. Write the first runbook entry: the provider is down.
4. Nothing to clean up yet.

## Common mistakes

- Ticks without evidence.
- Averages instead of p95, and no time to first token.
- A runbook written after the first incident instead of before.
- Treating the review as a one-off instead of a routine.

## Key terms

- **Readiness review**: a structured check that an app is ready for real users.
- **Runbook**: step-by-step instructions for handling a known incident.
- **p95 latency / TTFT**: the time 95% of requests beat, and the time until the first token streams back.
- **Fault injection**: deliberately causing failures to test how the app copes.
