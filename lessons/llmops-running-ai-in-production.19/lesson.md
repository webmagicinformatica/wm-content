# The metrics that matter: latency, tokens, cost, errors and quality

Traces explain one request. Metrics tell you how all requests are doing right now and how that compares with last week. An LLM service needs the usual web metrics, plus a few that ordinary services don't have: tokens, cost, fallbacks and answer quality. A good dashboard for an LLM feature has four rows: latency, tokens and cost, errors, and quality.

## Latency

Average latency hides the users who suffer. Use percentiles: p50 (the typical request), p95 and p99 (the slow tail).

| Metric | What it measures | When it matters most |
|---|---|---|
| Time to first token (TTFT) | Wait before the first word appears | Streaming chat |
| End-to-end latency, p50/p95/p99 | Total time for the whole answer | Background tasks, APIs |
| Inter-token latency (time per output token) | How fast text streams after it starts | Long streamed answers |

Record latency as a **histogram** (counts of requests in time buckets), so you can compute any percentile later. Choose bucket boundaries around your targets: LLM requests take seconds, not milliseconds.

## Tokens and traffic

- Requests per second, by route and model.
- Input and output tokens per request, and in total, by model.
- Cached versus uncached input tokens, where your provider or server reports them.

The OpenTelemetry GenAI conventions define client metrics for this: `gen_ai.client.token.usage` (a histogram of tokens, split by token type: input or output) and `gen_ai.client.operation.duration` (the duration of each model call). Like the span attributes, they are still in Development status, so pin versions. If you use Prometheus directly, you can define equivalent metrics yourself.

```python
from prometheus_client import Counter, Histogram

LATENCY = Histogram("helpdesk_request_seconds", "End-to-end /ask latency",
                    ["model"], buckets=[0.5, 1, 2, 4, 8, 16, 32])
TOKENS = Counter("helpdesk_tokens_total", "Tokens by model and direction",
                 ["model", "direction"])

LATENCY.labels(model=m).observe(latency_s)
TOKENS.labels(model=m, direction="input").inc(input_tokens)
TOKENS.labels(model=m, direction="output").inc(output_tokens)
```

Two queries you will use every day:

```promql
histogram_quantile(0.95, sum by (le) (rate(helpdesk_request_seconds_bucket[5m])))
sum by (model) (rate(helpdesk_tokens_total[5m])) * 60
```

The first is p95 latency over the last five minutes; the second is tokens per minute by model.

## Cost

Cost is tokens multiplied by the price per token for each model, with input and output priced separately. Compute it as a metric, using a prices file you keep up to date from the provider's current pricing page, and break it down by **feature, team and customer**. Separate cached from uncached input, because cached input is often cheaper. Cost metrics turn "the bill went up" into "the summary feature for one tenant doubled its tokens on Tuesday".

## Errors

LLM services fail in more ways than a 500:

- provider errors and timeouts;
- rate limits (HTTP 429);
- fallbacks taken: the primary model failed and a fallback answered;
- invalid structured output: the JSON didn't match the schema;
- guardrail blocks on input or output.

Count each one separately. A rising fallback rate is often the first sign of trouble at the provider, long before errors reach users.

## Quality signals

- Online eval scores on a sample of responses.
- Explicit feedback: thumbs up or down.
- Refusal rate: how often the assistant says it can't help.
- Escalations to a human.

These change more slowly and noisily than latency, so look at trends over hours and days.

## Inference server metrics

When you host the model yourself, the inference server is part of your dashboard. vLLM and other servers expose Prometheus metrics such as running and waiting requests, KV cache usage and token throughput, and the GPU exporter adds GPU utilisation and memory. Waiting requests and KV cache usage show saturation earlier than CPU or even GPU utilisation.

## Label cardinality

Every distinct combination of label values is a separate time series. Label by **model, route, feature and status**: a handful of values each. Never label by user id, request id or prompt text: that creates millions of series and can bring down your metrics system. Per-user detail belongs in traces and logs, or in a cost report built from them.

## Worked example

The helpdesk dashboard shows p95 latency rising from 4 to 9 seconds at 10:00. Tokens per minute for `qwen2.5:1.5b` are flat, but input tokens per request doubled. Errors are flat, and fallbacks are zero. The quality row shows no change. The likely cause is longer prompts, perhaps a retrieval change adding more context. A trace from 10:05 confirms it: the `build_prompt` span shows twice as many retrieved chunks.

## Try it

1. List the four dashboard rows for a feature you run or know.
2. For each row, write the metric name, its labels and the query you'd use.
3. Check every label: could it have more than a few hundred values? If so, remove it.
4. Decide which metric would show a provider problem first.

## Common mistakes

- Only average latency, no percentiles.
- Total latency only, for a streaming chat where TTFT is what users feel.
- No cost metric until the invoice arrives.
- Counting fallbacks as successes and never seeing them.
- Labels with user ids or prompt text.

## Key terms

- **Percentile (p95)**: the value 95% of requests are faster than.
- **Histogram**: a metric that counts observations in buckets, so percentiles can be computed.
- **TTFT**: time to first token.
- **Label cardinality**: the number of distinct label values; high cardinality is expensive.
- **Fallback rate**: the share of requests answered by the fallback model.
