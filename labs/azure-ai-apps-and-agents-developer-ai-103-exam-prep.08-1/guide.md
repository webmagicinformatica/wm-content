# Lab: Trace your app to Application Insights and read token and latency breakdowns

**Goal:** add OpenTelemetry tracing to the RAG app from section 6, send the traces to Application Insights through your Foundry project, and read where the time and the tokens go. Then turn off content recording and see what a production trace keeps.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal and Azure Cloud Shell. About 30 minutes. Application Insights bills per GB of data ingested after a monthly free allowance; this lab sends a few kilobytes. Tokens cost a few cents.

**Before you start:** finish the RAG lab, so `rag.py`, the `bikes-kb` index and the `SEARCH_ENDPOINT` variable exist in your Cloud Shell home folder. Run `source ~/ai103/bin/activate && cd ~` and check `ls rag.py`. Check `echo $SEARCH_ENDPOINT` too: the RAG lab exported it only in that session, so if it prints nothing, run `export SEARCH_ENDPOINT="https://ai103-xx-search.search.windows.net"` again with your search service name (add the line to `~/ai103/bin/activate` if you want it to stay). To view traces you need read access to the Application Insights data: as the subscription Owner or Contributor you have it; otherwise ask for **Log Analytics Reader** on the Application Insights resource.

## 1. Connect Application Insights to the project

1. In the Foundry portal, open your project and go to **Observe** > **Tracing** (some versions name the page **Traces**, under **Observability**).
2. If no resource is connected, select **Connect** > **Create new**, put it in `rg-ai103-labs` with the name `ai103-xx-appinsights` (replace `xx` with your initials) and the same region as the project, and save.
3. Wait for the page to show the connected resource.

You don't need to copy the connection string: the SDK asks the project for it.

## 2. Install the tracing packages

```bash
pip install --quiet azure-monitor-opentelemetry azure-core-tracing-opentelemetry opentelemetry-sdk
pip install --quiet --upgrade azure-ai-projects
```

`azure-monitor-opentelemetry` exports spans to Application Insights. `azure-core-tracing-opentelemetry` makes Azure SDK calls, such as the search query, appear as spans too. The Foundry SDK's `AIProjectInstrumentor` instruments Responses API calls made through `get_openai_client()`.

## 3. Wrap rag.py with tracing

Tracing must be switched on before `rag.py` creates its clients, so a small wrapper does the set-up and then imports it. You don't change `rag.py`.

```bash
cat > traced_rag.py <<'PY'
import os, sys
os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"   # opt in to GenAI tracing (preview)

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.telemetry import AIProjectInstrumentor
from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
configure_azure_monitor(connection_string=project.telemetry.get_application_insights_connection_string())
AIProjectInstrumentor().instrument()

import rag   # creates its clients after instrumentation, so their calls are traced

tracer = trace.get_tracer("bike-rag")
for question in sys.argv[1:]:
    with tracer.start_as_current_span("rag-answer") as span:
        span.set_attribute("app.question_length", len(question))
        text, _ = rag.answer(question)
        print(question, "->", text, "\n")
PY
```

The `rag-answer` span is yours: it groups the embedding call, the search query and the model call of one question into a single trace.

## 4. Record three traces with content

Content recording puts prompts and answers into the trace. It's useful while developing and risky in production, because traces then hold whatever users type.

```bash
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true
python traced_rag.py "Can I return a helmet I bought three weeks ago?" \
  "How long is the warranty on a frame?" \
  "Do you sell gift cards?"
```

The answers print as before. Wait two to five minutes: traces are batched before they arrive.

## 5. Read the traces

Open **Observe** > **Tracing** in your project and refresh until three `rag-answer` traces appear. Open the first one and note, in a small table:

| Span | Duration | Input tokens | Output tokens |
|---|---|---|---|
| embeddings call | | | |
| search query (POST to the search service) | | | |
| responses call | | | |
| whole `rag-answer` | | | |

Expect the model call to take most of the time and the search query a small share. The token counts are on the model span's attributes (`gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`). Select the model span and find the prompt with the sources and the answer text: that's content recording.

If no traces appear after five minutes, check that the Tracing page shows a connected resource, that you can read it (step "Before you start"), and that `AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING` is set before `instrument()` runs, as in the script.

## 6. Turn content recording off

```bash
unset OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT
python traced_rag.py "Can I trade in my old bike?"
```

After a few minutes, open the new trace. Expect the same spans, durations and token counts, but no prompt or answer text. This is the setting to use in production; your own custom attributes (here only the question length) are still recorded, so keep personal data out of them.

## Check your work

You're done when the Tracing page shows four traces from `traced_rag.py`, you've noted the duration of each span and the token counts of the model call, and the last trace has no prompt or answer text.

## Clean up

Keep Application Insights: later labs can use it, and the final lab deletes the resource group. The data you sent is a few kilobytes, well inside the free allowance.
