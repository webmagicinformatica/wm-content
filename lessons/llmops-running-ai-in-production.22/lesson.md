# SLOs for LLM services: latency, availability and quality

An ordinary web service can say "99.9% of requests succeed in under 300 ms" and be done. An LLM feature can return HTTP 200 in under a second with an answer that is wrong, empty or not valid JSON. It can also take eight seconds to stream a perfectly good answer that users are happy with. SLOs for LLM services have to describe what users actually experience: how long they wait, whether they get a usable answer, and whether the answer is any good.

As a reminder: an **SLI** (service level indicator) is a ratio of good events to valid events; an **SLO** is a target for that ratio over a window; the **error budget** is what's left: 100% minus the target.

## Three SLIs for an LLM feature

| SLI | Good event | Typical window |
|---|---|---|
| Latency | First token (or full answer) within a threshold | 28 or 30 days, alert on shorter windows |
| Availability (usable answers) | A usable answer: not an error, timeout or invalid output | 28 or 30 days |
| Quality | A sampled answer passes the online evals | Longer windows, because samples are small |

## Latency: match the experience

- **Streaming chat**: users watch the screen, so measure **time to first token**. "95% of chat requests get a first token within 2 seconds."
- **Background tasks** (summaries, classification, batch enrichment): nobody watches tokens appear, so measure **end-to-end latency** against what the calling system needs.

Pick thresholds from what users need for that feature. A 2-second first token may be fine for a helpdesk and far too slow for code autocomplete.

## Availability: what counts as usable

Count a request as good only if the user got something they could use. Bad events include:

- errors and timeouts;
- rate-limited requests that were not retried successfully;
- invalid structured output that couldn't be repaired;
- empty answers.

Decide explicitly whether a **fallback answer** counts as good. If the fallback model is evaluated and good enough for that route, counting it as good is reasonable; if it is a polite "please try later", it is not. Whatever you decide, keep a separate fallback-rate metric so you can see how often you rely on it.

## Quality: online evals as an SLI

A quality SLI is the share of sampled responses that pass your online evals, for example a judge score above a threshold. It is slower and noisier than latency: with a 5% sample, you may score only a few hundred answers a day. Use longer windows, report it per topic, and treat a drop as a reason to investigate rather than an instant page.

## Setting targets

- **Start from measured baselines.** Use your benchmarks and a few weeks of production data, not wishes.
- **Ask what users need.** A target that users don't notice is too strict; one they complain about is too loose.
- **Mind your dependencies.** Your availability can't be better than your provider's unless you have fallbacks. Read the provider's status history before promising anything.
- **Leave room.** Internal SLOs should be stricter than any SLA you sign with customers.

## Worked example

The helpdesk team writes `docs/slo.md`:

```yaml
slos:
  - name: first-token-latency
    sli: share of chat requests with a first token within 2 s
    target: 95%
    window: 28d
  - name: usable-answers
    sli: share of requests returning a usable answer (fallbacks count)
    target: 99.5%
    window: 28d
  - name: answer-quality
    sli: share of sampled answers passing the online judge
    target: 90%
    window: 28d
```

With 100,000 requests in 28 days, the usable-answer SLO allows 500 bad requests. These targets are illustrative; yours come from your own measurements.

## Error budgets drive decisions

The error budget makes reliability a shared decision rather than an argument:

- **Budget left**: ship prompt and model changes at the normal pace.
- **Budget burning fast**: slow down, look at what changed, and fix.
- **Budget spent**: freeze prompt and model changes (except fixes) until reliability recovers.

Each budget tells you something different. A burning latency budget points at capacity or prompt length. A burning quality budget after a prompt release points at the prompt.

## Try it

1. For a feature you know, decide whether time to first token or end-to-end latency matches the user's experience.
2. Write the definition of a "usable answer" for it, including your decision on fallbacks.
3. Look up your current p95 and success rate and propose targets slightly better than today's.
4. Calculate the error budget in requests for a month of your traffic.

## Common mistakes

- Counting every HTTP 200 as success, including invalid or empty answers.
- End-to-end latency SLOs for streaming chat.
- Targets better than the provider can deliver, with no fallback.
- A quality SLI on a tiny sample with a one-hour window.
- Never deciding what happens when the budget is spent.

## Key terms

- **SLI**: the measured ratio of good events to valid events.
- **SLO**: the target for an SLI over a window.
- **Usable answer**: a response that is not an error, timeout, empty or invalid output.
- **Error budget**: the share of bad events the SLO allows.
- **Quality SLI**: the share of sampled answers that pass online evals.
