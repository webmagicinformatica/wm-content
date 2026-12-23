# Tracing LLM calls: OpenTelemetry GenAI conventions and LLM observability tools

A user says the helpdesk took twelve seconds to answer and then made something up. Your request log shows one line: `POST /ask 200 12.1s`. It doesn't say whether retrieval found nothing, whether the prompt was huge, or whether the model was slow. A trace does. This page shows how to trace an LLM application so each request shows retrieval, the prompt, the model call, tokens and cost in one picture.

## One trace per user request

A **trace** is the journey of one request; a **span** is one step in it, with a start time, a duration, attributes and a parent. For an LLM feature, create one trace per user request and a span for each step that can be slow, fail or cost money:

| Span | What it tells you |
|---|---|
| `POST /ask` (root) | Total time the user waited |
| `retrieve` | How long search took, how many documents it found |
| `build_prompt` | The prompt version and how long the prompt is |
| `chat qwen2.5:1.5b` | Model, tokens in and out, time spent in the model |
| Tool calls | Which tool, its arguments, success or error |
| Guardrail checks | Whether input or output was blocked, and why |

In the helpdesk, the waterfall usually shows the `chat` span taking almost all the time. When it doesn't, the trace tells you where to look instead: an empty `retrieve` span explains a made-up answer better than any log line.

## The GenAI semantic conventions

OpenTelemetry's **semantic conventions** are agreed names for attributes, so every tool reads the same fields. The GenAI conventions name the attributes for model calls, for example:

| Attribute | Example value |
|---|---|
| `gen_ai.operation.name` | `chat` |
| `gen_ai.provider.name` | `ollama` |
| `gen_ai.request.model` | `qwen2.5:1.5b` |
| `gen_ai.response.model` | the model that actually answered |
| `gen_ai.usage.input_tokens` | `412` |
| `gen_ai.usage.output_tokens` | `96` |

The span name follows the pattern `{operation} {model}`, such as `chat qwen2.5:1.5b`. Add your own attributes, with your own prefix, for what the conventions don't cover, such as the prompt version.

```python
from opentelemetry import trace

tracer = trace.get_tracer("helpdesk")

with tracer.start_as_current_span(f"chat {model}") as span:
    span.set_attribute("gen_ai.operation.name", "chat")
    span.set_attribute("gen_ai.provider.name", "ollama")
    span.set_attribute("gen_ai.request.model", model)
    result = chat(messages, model=model)
    span.set_attribute("gen_ai.response.model", result["model"])
    span.set_attribute("gen_ai.usage.input_tokens", result["input_tokens"])
    span.set_attribute("gen_ai.usage.output_tokens", result["output_tokens"])
    span.set_attribute("helpdesk.prompt_version", prompt_version)
```

Recording both the request model and the response model matters: when a fallback or a provider alias answers, the two differ.

### Development status

As of late 2026 the GenAI conventions are still marked **Development**, not stable, and in 2026 they moved to their own repository, `open-telemetry/semantic-conventions-genai`. In practice:

- names can still change between releases; pin the versions of the instrumentation libraries you use;
- read the release notes before upgrading, and expect renames (for example, `gen_ai.provider.name` replaced an older attribute name);
- keep attribute names in one place in your code so a rename is a one-line change.

## Content capture is opt-in

Prompts and answers are the most useful thing to see in a trace and the most dangerous to store. They contain personal data, pasted secrets and confidential documents, and they are large. The conventions therefore keep message content **opt-in**: instrumentations record metadata by default and capture content only when you turn it on. Turn it on only where your data policy allows, for example in development, or for a sample with redaction. Logging content safely has its own topic later in this section.

## Auto-instrumentation

You don't have to write every span by hand. Instrumentation libraries add spans for common SDKs and frameworks:

- **OpenLLMetry** (Traceloop) and **OpenInference** (Arize) instrument many model SDKs, vector stores and agent frameworks;
- several model providers' SDKs and frameworks ship their own OpenTelemetry instrumentation.

Check which convention version a library follows; some still emit older or their own attribute names. Manual spans for your own steps (retrieval, prompt building, guardrails) are still needed.

## Where the traces go

Because the data is OpenTelemetry, you choose the backend:

- **General tracing backends**: Jaeger (used in the labs), Grafana Tempo, or your cloud's tracing service. Good for latency and errors alongside the rest of your services.
- **LLM-focused tools**: Langfuse (open source; ClickHouse announced its acquisition in January 2026, and it stays MIT-licensed and self-hostable), Arize Phoenix and LangSmith. They accept OpenTelemetry data and add prompt and response views, cost per trace, datasets and evals.

Many teams use both: the OpenTelemetry Collector sends the same traces to the general backend and to an LLM tool.

## Close the loop with evals

A trace is most valuable when it can become a test. Record the trace id with user feedback and online eval scores. When a user marks an answer as wrong, open its trace, see the question, the retrieved documents, the prompt version and the model, replay it, and add it to the eval set. LLM-focused tools make this a button; with Jaeger you do it by hand from the trace attributes.

## Try it

1. In the helpdesk, wrap `retrieve`, `build_prompt` and the model call in spans as in the example above.
2. Run Jaeger locally and send traces to it over OTLP.
3. Ask a question the help articles can't answer and find its trace.
4. Check the `retrieve` span: how many documents did it return? Compare the input token count with a normal question.
5. Stop the Jaeger container when you finish (`docker stop jaeger`).

## Common mistakes

- One span for the whole request, so you can't see where the time went.
- Recording only the request model, so fallbacks are invisible.
- Capturing full prompts and answers by default in production.
- Upgrading instrumentation without reading the release notes, then losing dashboards after a rename.
- Traces with no link to feedback or evals, so bad answers never become test cases.

## Key terms

- **Span**: one timed step of a request, with attributes and a parent.
- **Semantic conventions**: OpenTelemetry's agreed attribute names.
- **GenAI conventions**: the `gen_ai.*` names for model calls, still in Development status.
- **Content capture**: recording prompt and response text; opt-in.
- **Auto-instrumentation**: libraries that create spans for SDKs and frameworks for you.
