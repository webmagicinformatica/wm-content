import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.19"
TITLE = "The metrics that matter: latency, tokens, cost, errors and quality"
notes = r'''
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
'''
lines = [
 ("t1","title","Your helpdesk feels slower today. Is it the model, the prompts, or just more traffic? And is it costing more?"),
 ("t2","title","A trace explains one request. Metrics tell you how all of them are doing. An LLM dashboard needs four rows: latency, tokens and cost, errors, and quality."),
 ("l1","latency","Start with latency, and use percentiles, not averages. The p50 is the typical request. The p95 and p99 show the slow tail where users suffer."),
 ("l2","latency","For streaming chat, the most important number is time to first token, or TTFT. It's how long the user stares at an empty box."),
 ("l3","latency","Inter-token latency, the time per output token, says how fast text streams once it starts. For background tasks, end-to-end latency matters most."),
 ("l4","latency","Record latency as a histogram with buckets in seconds, not milliseconds, so you can compute any percentile later."),
 ("k1","tokens","Next, tokens. With the Prometheus client, you define a latency histogram labelled by model."),
 ("k1b","tokens","Choose the buckets around your targets. LLM requests take seconds, so buckets from half a second to half a minute fit the helpdesk."),
 ("k2","tokens","Then a counter of tokens, labelled by model and direction, input or output. After each model call, you add that request's token counts from the usage field of the response."),
 ("k3","tokens","One query gives p95 latency with histogram quantile. Another gives tokens per minute by model."),
 ("k4","tokens","The OpenTelemetry GenAI conventions define similar metrics: client token usage and client operation duration. They are still in Development, so pin versions."),
 ("c1","cost","Cost is tokens times the price for each model, with input and output priced separately. Keep prices in a file you update from the provider's pricing page."),
 ("c2","cost","Break cost down by feature, team and customer, and separate cached from uncached input. Then the bill went up becomes a specific feature and a specific day."),
 ("c3","cost","Cost is also a fast warning. A bug that doubles the prompt length shows up in the cost line within minutes, long before the monthly invoice."),
 ("e1","errors","Errors come in more shapes than a five hundred. Count provider errors, timeouts and rate limits, each as its own series, so you can tell a slow provider from a quota problem."),
 ("e2","errors","Count fallbacks too. A rising fallback rate is often the first sign of trouble at the provider, before users see errors."),
 ("e3","errors","Count invalid structured output and guardrail blocks. And for quality, track online eval scores, thumbs up or down, refusal rate and escalations to a human."),
 ("s1","server","If you host the model yourself, add the inference server. vLLM and other servers expose Prometheus metrics for running and waiting requests and KV cache usage."),
 ("s2","server","Add GPU utilisation and memory from the GPU exporter. Waiting requests and KV cache usage show saturation earlier than CPU does."),
 ("s3","server","When waiting requests keep rising, the server is full. That is the signal to add replicas or shed load, a topic we come back to with capacity planning."),
 ("x1","labels","One rule protects the whole dashboard. Every combination of label values is a separate time series."),
 ("x2","labels","Label by model, route, feature and status, a handful of values each. Never by user id or prompt text, which creates millions of series."),
 ("x3","labels","Per-user detail belongs in traces and logs, or a cost report built from them."),
 ("x4","labels","A cardinality explosion doesn't just cost money. It can slow down or crash the metrics system you need most during an incident."),
 ("q1","quiz","Quick question. p95 latency doubled at ten o'clock. Requests per minute and errors are flat, but input tokens per request doubled. Where do you look first?"),
 ("q2","quiz","At prompt assembly and retrieval. Longer prompts mean a slower prefill and a slower first token, so a retrieval or prompt change is the likely cause."),
 ("r1","recap","So, measure latency as percentiles, with time to first token for streaming."),
 ("r2","recap","Count tokens and cost by model, feature and customer, and count each kind of error, including fallbacks."),
 ("r3","recap","Add quality signals and server metrics, and keep labels low in cardinality."),
 ("o1","outro","Next, we'll look at online evaluation, user feedback and drift."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Four rows for an LLM dashboard"]},
 {"id":"latency","template":"bullets","title":"Latency",
  "items":["**Percentiles**: p50, p95, p99","**TTFT** for streaming chat","**Inter-token** latency","**Histograms** in seconds"],
  "cues":[("l1","percentiles"),("l2","first"),("l3","Inter-token"),("l4","histogram")]},
 {"id":"tokens","template":"code","title":"Latency and token metrics","language":"python",
  "code":"LATENCY = Histogram(\"helpdesk_request_seconds\", \"End-to-end /ask latency\",\n                    [\"model\"], buckets=[0.5, 1, 2, 4, 8, 16, 32])\n\nTOKENS = Counter(\"helpdesk_tokens_total\", \"Tokens by model and direction\",\n                 [\"model\", \"direction\"])\nTOKENS.labels(model=m, direction=\"input\").inc(input_tokens)\n\n# p95 latency over 5 minutes\n# histogram_quantile(0.95, sum by (le) (rate(helpdesk_request_seconds_bucket[5m])))\n\n# tokens per minute by model\n# sum by (model) (rate(helpdesk_tokens_total[5m])) * 60",
  "items":["**Prometheus** client library","GenAI metrics: **token usage**, **duration**"],
  "cues":[("k1","histogram"),("k2","counter"),("k3","quantile"),("k3","tokens")]},
 {"id":"cost","template":"bullets","title":"Cost",
  "items":["**Tokens x price**, input and output apart","By **feature**, team and customer","**Cached** vs uncached input"],
  "cues":[("c1","price"),("c2","feature"),("c2","cached")]},
 {"id":"errors","template":"bullets","title":"Errors and quality",
  "items":["**Provider errors**, timeouts, 429s","**Fallbacks** taken","**Invalid output** and guardrail blocks","**Quality**: eval scores, feedback, refusals"],
  "cues":[("e1","provider"),("e2","fallbacks"),("e3","invalid"),("e3","quality")]},
 {"id":"server","template":"bullets","title":"When you host the model",
  "items":["**vLLM** exposes Prometheus metrics","**Waiting requests**, **KV cache** usage","**GPU** utilisation and memory"],
  "cues":[("s1","vLLM"),("s1","waiting"),("s2","GPU")]},
 {"id":"labels","template":"compare","title":"Label cardinality",
  "items":["Good labels | Bad labels","model, route | user id","feature, status | request id","A few values each | Prompt text"],
  "cues":[("x2","model"),("x2","feature"),("x2","prompt")]},
 {"id":"quiz","template":"quiz","title":"p95 doubled; traffic and errors are flat; input tokens per request doubled. Look first at?",
  "items":["The GPU driver version","Prompt assembly and retrieval","The provider's status page","The metrics scrape interval"],"answer":"B",
  "cues":[("q2","prompt")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["Latency as **percentiles**, with **TTFT**","**Tokens**, **cost** and every error kind","**Quality**, server metrics, **low cardinality**"],
  "cues":[("r1","percentiles"),("r2","tokens"),("r3","quality")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: online evaluation, feedback and drift"]},
]
yt = {"summary":"An LLM dashboard needs more than request counts. This lesson covers latency percentiles and time to first token, token and cost metrics by model, feature and customer, the error types unique to LLM services such as fallbacks and invalid output, quality signals, inference server metrics, and why labels must stay low in cardinality.",
      "hashtags":["LLMOps","Prometheus"],
      "tags":["LLM metrics","time to first token","token usage metrics","LLM cost monitoring","Prometheus histogram","label cardinality","vLLM metrics","LLM observability","LLMOps"]}
build(KEY, notes, "Latency, tokens, cost, errors and quality on one dashboard", lines, scenes, yt, "llmops-llm-metrics")
