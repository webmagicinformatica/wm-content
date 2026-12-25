# Observability for LLM apps: tracing, cost and latency dashboards

A user reports that the assistant "took forever and then said something odd" at about 3 o'clock. Without observability you have a log line saying `200 OK` and a guess. With it, you open that request's trace and see that retrieval returned the wrong page, the model took four seconds, and the answer used 2,000 tokens.

## Traces and spans

A **trace** is the story of one request. It is made of **spans**, each a timed step with a name, a start, a duration and attributes:

- the API handler (the parent span);
- retrieval: search, then rerank;
- each model call, with the model name and token counts;
- each tool call an agent makes, with its arguments and result size.

Shown as a waterfall, a trace answers "where did the time go?" at a glance. A request id that links the trace, the logs and the user's feedback makes it complete.

## OpenTelemetry and the GenAI conventions

**OpenTelemetry** (OTel) is the open standard for traces, metrics and logs. You add its SDK to your app, create spans, and export them to any compatible backend: Jaeger, Grafana Tempo, a cloud tracing service or an LLM observability tool.

OTel's **GenAI semantic conventions** give standard names for model-call attributes, for example:

| Attribute | Meaning |
|---|---|
| `gen_ai.operation.name` | `chat`, `embeddings` and so on |
| `gen_ai.request.model` | the model you asked for |
| `gen_ai.response.model` | the model that answered |
| `gen_ai.usage.input_tokens` | tokens in the prompt |
| `gen_ai.usage.output_tokens` | tokens generated |

These conventions are still marked **Development** status, so names can change. Keep your attribute names in one helper function so a rename is a one-line change.

## LLM observability tools

General tracing shows timings. **LLM observability tools** add views made for AI: the full prompt and output of each call, token cost per trace, sessions, evaluation scores and user feedback. Examples include Langfuse and Arize Phoenix (both open source), LangSmith, and the tracing built into cloud AI platforms. Many accept OpenTelemetry data, so instrumenting with OTel keeps your options open.

## Dashboards that matter

| Panel | Why |
|---|---|
| p50 and p95 latency, and time to first token | p95 is what your slowest users feel; time to first token is what streaming users feel |
| Tokens and cost per request, per user, per feature | finds the expensive feature or the one heavy user |
| Error rate by type | timeouts, 429 rate limits, 5xx, validation failures |
| Feedback score | thumbs up share over time, and after each prompt change |

**p50** is the median: half of requests are faster. **p95**: 95% are faster, so 1 in 20 is slower.

## Logging prompts safely

Logging prompts and answers is the fastest way to debug, but they hold personal data: names, phone numbers, order details. Treat them as sensitive:

- **mask** personal data before it is written;
- **sample**: keep full text for a fraction of requests, and metadata for all;
- **restrict access** and **set retention**, so logs expire after a fixed number of days.

## Alerts on symptoms

Alert on what users and budgets feel, not on every internal metric: **error rate** above a threshold, **p95 latency** above your target, and **cost per hour** above what you expect. Each alert should link to a dashboard and a runbook.

## Worked example

```python
from opentelemetry import trace

tracer = trace.get_tracer("copilot")

def chat_traced(messages, model):
    with tracer.start_as_current_span(f"chat {model}") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", model)
        result = chat(messages, model=model)
        span.set_attribute("gen_ai.usage.input_tokens", result.input_tokens)
        span.set_attribute("gen_ai.usage.output_tokens", result.output_tokens)
        return result
```

With a span around retrieval too, one question shows up as a waterfall: the request span, retrieve, rerank, and the model call with its token counts.

## Try it

1. Run Jaeger locally: `docker run -d --name jaeger -p 16686:16686 -p 4317:4317 -p 4318:4318 jaegertracing/jaeger:latest` (Jaeger version 2, which receives OpenTelemetry data on 4317 and 4318).
2. Install `opentelemetry-sdk` and `opentelemetry-exporter-otlp`, configure an OTLP exporter to `localhost:4317`, and wrap one model call as above.
3. Make a few calls, open `http://localhost:16686`, and find the slowest span.
4. Clean up: `docker rm -f jaeger`.

## Common mistakes

- Logs with no request id, so nothing can be joined up.
- Averages only: the mean hides the slow tail that p95 shows.
- Full prompts kept forever, with personal data and broad access.
- Alerts on dozens of internal metrics, so the important one gets ignored.

## Key terms

- **Trace / span**: one request, and one timed step inside it.
- **OpenTelemetry**: the open standard and SDKs for traces, metrics and logs.
- **p95 latency**: the time that 95% of requests beat.
- **Time to first token (TTFT)**: how long until the first word streams back.
