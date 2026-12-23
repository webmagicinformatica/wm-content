# Tracing generative AI apps: OpenTelemetry, Application Insights, tokens and latency

A travel company's itinerary assistant feels slow on some days, and its monthly model bill has doubled. Is it the search step, the model, a tool that checks flight status, or simply longer prompts? Logs that only say "request took 6 seconds" can't answer that. A **trace** can: it shows every step of one request, how long each step took and how many tokens each model call used.

## How tracing works in Microsoft Foundry

- Foundry tracing uses **OpenTelemetry**, the open standard for traces, with the **generative AI semantic conventions**: agreed attribute names such as `gen_ai.request.model`, `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`. Because the names are standard, any OpenTelemetry-compatible tool can read them.
- Traces are stored in the **Application Insights** resource connected to your Foundry project. You connect it once on the project's **Tracing** page.
- A **trace** is one request. It is made of **spans**: one per model call, tool call, retrieval step or function you choose to trace, nested in a tree.

Prompt agents running in Foundry Agent Service are traced by the service. For your own code you add instrumentation.

## Instrument a Python app

```bash
pip install azure-monitor-opentelemetry azure-core-tracing-opentelemetry azure-ai-projects azure-identity openai
```

```python
import os
os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"  # set before instrument()

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.telemetry import AIProjectInstrumentor
from azure.monitor.opentelemetry import configure_azure_monitor

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
configure_azure_monitor(connection_string=project.telemetry.get_application_insights_connection_string())
AIProjectInstrumentor().instrument()

openai = project.get_openai_client()
response = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT"],
                                   input="Summarise the refund policy in one sentence.")
```

- `configure_azure_monitor` sends spans to Application Insights, using the connection string the project hands you.
- `AIProjectInstrumentor` creates spans for Responses API calls made through the project's OpenAI client.
- `azure-core-tracing-opentelemetry` adds spans for other Azure SDK calls, such as a search query.
- Apps built with **Microsoft Agent Framework** emit OpenTelemetry spans too; export them the same way (check the framework's documentation for how to switch them on).
- For your own steps, wrap code in a span (`tracer.start_as_current_span("plan-trip")`) or use the SDK's `trace_function` decorator.

Traces are batched, so they appear in the portal two to five minutes after the request.

## What a trace shows

| In the span | Example |
|---|---|
| Operation and model | `responses` call to a chat deployment |
| Duration | how long the step took |
| Tokens | `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` |
| Tool call | tool name, arguments and result |
| Content (optional) | the prompt and the answer text |

**Content recording** is **off by default**. Turn it on with `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true` while you develop. In production keep it off: traces would otherwise store whatever users type, including personal data. With it off you still get spans, durations and token counts.

## Token analytics

Token attributes on every model span let you answer cost questions:

- **input, cached and output tokens** per model deployment (cached input tokens appear only where your instrumentation records them; check the attributes on your own spans);
- per **agent**, from the agent name on the span;
- per **user** or customer tier, if you add your own attribute, such as a pseudonymous user id. Never put names or email addresses in attributes.

A sudden rise in input tokens usually means longer prompts: more retrieved chunks, a growing conversation history or a bigger tool result.

## Latency breakdowns

The trace waterfall shows where the time goes:

- **retrieval time**: the search span;
- **model time**: each model span;
- **tool time**: each tool span, such as an external API;
- **time to first token**: for streamed responses, how long until the first text reaches the user. Measure it in your app and add it to the span as an attribute.

## Safety signals

Guardrails leave evidence in traces. A request blocked by a guardrail shows up as a failed model call with a content-filter reason, and annotations about detected risks come back with responses. Counting these over time shows whether attacks or unsafe outputs are rising. Check the current documentation for the exact fields.

## Viewing traces

- **Foundry portal**: the project's **Tracing** page lists traces; open one to see the span tree, durations, tokens and, if recorded, content.
- **Application Insights**: use **Kusto** (KQL) queries in **Logs** for analytics across many traces, and Azure Monitor alerts on the results.

```kusto
dependencies
| where timestamp > ago(1d) and isnotempty(customDimensions["gen_ai.usage.input_tokens"])
| summarize input_tokens = sum(toint(customDimensions["gen_ai.usage.input_tokens"])),
            output_tokens = sum(toint(customDimensions["gen_ai.usage.output_tokens"])),
            p95_ms = percentile(duration, 95)
    by model = tostring(customDimensions["gen_ai.request.model"])
```

## A worked example

The travel assistant's slow trace (illustrative figures) showed a 6.1-second request: search 0.4 seconds, first model call 1.8 seconds, flight-status tool 3.2 seconds, final model call 0.7 seconds. The tool, not the model, was the problem. The cost rise came from a retrieval change that sent twelve chunks instead of four, tripling input tokens.

## Try it

1. Connect an Application Insights resource on your Foundry project's **Tracing** page.
2. Run the example with content recording on, then again with it off.
3. After a few minutes, open both traces and compare: same spans and tokens, no text in the second.
4. Run the Kusto query in Application Insights **Logs**.
5. Clean up: delete the Application Insights resource if you created it only for this.

## Exam tips

- "See each model and tool call, with durations and tokens" points to **tracing** with **OpenTelemetry** and **Application Insights**.
- `configure_azure_monitor` with the project's **connection string** exports traces from Python.
- "Prompts and answers must not be stored in telemetry" points to keeping **content recording off**.
- "Token use per model over a month" points to **Kusto queries** on the token attributes in Application Insights.

## Key terms

- **Trace**: the record of one request, made of spans.
- **Span**: one timed step, such as a model call or tool call.
- **Semantic conventions**: standard attribute names for generative AI telemetry.
- **Content recording**: capturing prompt and response text in spans.
- **Time to first token**: the delay before the first streamed token arrives.
