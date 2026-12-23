import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.18"
TITLE = "Tracing LLM calls: OpenTelemetry GenAI conventions and LLM observability tools"
notes = r'''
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
'''
lines = [
 ("t1","title","A user says the helpdesk took twelve seconds and then made something up. Your request log shows one line: status two hundred, twelve seconds. Nothing more."),
 ("t2","title","Was retrieval empty? Was the prompt huge? Was the model slow? A trace can answer all three, if you build it the right way."),
 ("w1","waterfall","Start with one trace per user request. The root span is the request itself, the total time the user waited."),
 ("w2","waterfall","Inside it, add a span for each step that can be slow, fail or cost money. First the retrieve span, which searches the help articles."),
 ("w3","waterfall","Then build prompt, which fills the template. Then the model call, named after the operation and the model, here chat qwen two point five.", {"cap":"Then build_prompt, which fills the template. Then the model call, named after the operation and the model, here chat qwen2.5.","say":"Then build prompt, which fills the template. Then the model call, named after the operation and the model, here chat kwen two point five."}),
 ("w4","waterfall","Add spans for tool calls and guardrail checks too. In the waterfall, the model span usually takes most of the time, and an empty retrieve span often explains a made-up answer."),
 ("a1","attrs","Now the attributes. OpenTelemetry has semantic conventions, agreed names for attributes, so every tool reads the same fields. For model calls, these are the GenAI conventions."),
 ("a2","attrs","The operation name says what kind of call it was, such as chat. The provider name says who served it, here Ollama. Together they let any tool group calls by kind and by provider."),
 ("a3","attrs","Record the request model and the response model. They differ when a fallback or an alias answers, and that is exactly what you need to see."),
 ("a4","attrs","Then the input and output token counts, which drive cost and latency. Add your own attribute for the prompt version, with your own prefix."),
 ("c1","caution","There is a catch. As of late twenty twenty-six, the GenAI conventions are still marked Development, not stable. In twenty twenty-six they also moved to their own repository.", {"cap":"There is a catch. As of late 2026, the GenAI conventions are still marked Development, not stable. In 2026 they also moved to their own repository."}),
 ("c2","caution","So names can change. Pin the versions of your instrumentation libraries, read release notes before upgrading, and keep attribute names in one place in your code."),
 ("c3","caution","The second rule is about content. Prompts and answers hold personal data and pasted secrets, so the conventions keep content capture opt-in. Turn it on only where your policy allows."),
 ("i1","auto","You don't have to write every span by hand. Libraries such as OpenLLMetry and OpenInference add spans for common model SDKs, vector stores and agent frameworks."),
 ("i2","auto","Several providers' SDKs ship their own instrumentation too. Check which version of the conventions each library follows, because some still use older names."),
 ("i3","auto","Your own steps, such as retrieval, prompt building and guardrails, still need manual spans. Auto-instrumentation sees the model call, not the business logic around it."),
 ("b1","backends","Because the data is OpenTelemetry, you choose where it goes. A general backend such as Jaeger or Grafana Tempo shows latency and errors next to your other services."),
 ("b2","backends","LLM-focused tools such as Langfuse, Arize Phoenix and LangSmith add prompt views, cost per trace, datasets and evals. Langfuse is now owned by ClickHouse and is still MIT licensed.", {"say":"L L M focused tools such as Langfuse, Arize Phoenix and LangSmith add prompt views, cost per trace, datasets and evals. Langfuse is now owned by click house and is still M I T licensed."}),
 ("b3","backends","Many teams send the same traces to both, through the OpenTelemetry Collector."),
 ("l1","loop","The last step makes traces pay off. Store the trace id with user feedback and online eval scores."),
 ("l1b","loop","With the trace id in hand, a complaint stops being a story and becomes data you can inspect."),
 ("l2","loop","When a user marks an answer as wrong, open its trace, see the question, the documents, the prompt version and the model, replay it, and add it to your eval set."),
 ("q1","quiz","Quick question. Your dashboard shows that the fallback model answered some requests, but the traces all look the same. Which attribute is probably missing?"),
 ("q2","quiz","The response model. The request model shows what you asked for; only the response model shows which model actually answered."),
 ("r1","recap","So, build one trace per request, with spans for retrieval, prompt building, model calls, tools and guardrails."),
 ("r2","recap","Use the GenAI attribute names, but pin versions, because the conventions are still in Development."),
 ("r3","recap","Keep content capture opt-in, and link traces to feedback and evals so bad answers become test cases."),
 ("o1","outro","Next, we'll look at the metrics that matter: latency, tokens, cost, errors and quality."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["One request, every step, in one picture"]},
 {"id":"waterfall","template":"diagram","title":"One trace per request",
  "items":["POST /ask -> retrieve","POST /ask -> build_prompt","POST /ask -> chat qwen2.5:1.5b: slowest span","POST /ask -> guardrail check"],
  "cues":[("w2","retrieve"),("w3","prompt"),("w3","model"),("w4","guardrail")]},
 {"id":"attrs","template":"code","title":"GenAI attributes on the model span","language":"python",
  "code":"with tracer.start_as_current_span(f\"chat {model}\") as span:\n    span.set_attribute(\"gen_ai.operation.name\", \"chat\")\n    span.set_attribute(\"gen_ai.provider.name\", \"ollama\")\n\n    span.set_attribute(\"gen_ai.request.model\", model)\n    result = chat(messages, model=model)\n    span.set_attribute(\"gen_ai.response.model\", result[\"model\"])\n\n    span.set_attribute(\"gen_ai.usage.input_tokens\", result[\"input_tokens\"])\n    span.set_attribute(\"gen_ai.usage.output_tokens\", result[\"output_tokens\"])\n    span.set_attribute(\"helpdesk.prompt_version\", prompt_version)",
  "items":["**Response model** shows fallbacks","Own attributes use **your prefix**"],
  "cues":[("a2","operation"),("a3","request"),("a4","token")]},
 {"id":"caution","template":"bullets","title":"Two rules for GenAI tracing",
  "items":["Conventions still in **Development**","**Pin** library versions, expect renames","Content capture is **opt-in**"],
  "cues":[("c1","Development"),("c2","Pin"),("c3","opt-in")]},
 {"id":"auto","template":"bullets","title":"Auto-instrumentation",
  "items":["**OpenLLMetry** and **OpenInference**","Providers' **SDK** instrumentations","**Manual spans** for your own steps"],
  "cues":[("i1","OpenLLMetry"),("i2","providers"),("i3","manual")]},
 {"id":"backends","template":"compare","title":"Where traces go",
  "items":["OpenTelemetry backends | LLM-focused tools","Jaeger, Grafana Tempo, cloud | Langfuse, Phoenix, LangSmith","Latency and errors | Prompts, cost, datasets, evals","Next to other services | Built for LLM debugging"],
  "cues":[("b1","Jaeger"),("b2","prompt"),("b3","both")]},
 {"id":"loop","template":"diagram","title":"From bad answer to test case",
  "items":["User feedback -> Trace: trace id","Trace -> Replay -> Eval set"],
  "cues":[("l1","feedback"),("l2","replay")]},
 {"id":"quiz","template":"quiz","title":"Fallbacks happened, but every trace looks the same. Which attribute is missing?",
  "items":["gen_ai.operation.name","gen_ai.response.model","gen_ai.usage.input_tokens","gen_ai.provider.name"],"answer":"B",
  "cues":[("q2","response")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["One **trace** per request, a **span** per step","**GenAI** names, pinned versions","Content **opt-in**; traces feed **evals**"],
  "cues":[("r1","trace"),("r2","GenAI"),("r3","opt-in")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: the metrics that matter"]},
]
yt = {"summary":"A single log line can't tell you why an LLM request was slow or wrong; a trace can. This lesson shows how to give each request spans for retrieval, prompt building, model calls, tools and guardrails, which OpenTelemetry GenAI attributes to record, why the conventions are still in Development status and content capture is opt-in, and where to send the traces.",
      "hashtags":["LLMOps","OpenTelemetry"],
      "tags":["OpenTelemetry GenAI semantic conventions","LLM tracing","gen_ai attributes","Jaeger traces","Langfuse","OpenLLMetry","LLM observability","distributed tracing","LLMOps"]}
build(KEY, notes, "Spans, GenAI attributes and where the traces go", lines, scenes, yt, "llmops-llm-tracing")
