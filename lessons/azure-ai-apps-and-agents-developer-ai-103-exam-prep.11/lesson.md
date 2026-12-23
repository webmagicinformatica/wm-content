# Auditing AI systems: trace logs, provenance metadata and approval workflows

Three months after launch, a customer says the bike shop's support agent promised a free replacement frame and then booked a repair they never agreed to. The shop's manager asks simple questions. What exactly did the customer ask? What did the agent do, with which model and instructions? Which documents did it rely on? Did a person approve the booking? An auditable AI system can answer each of those from its records, without guessing.

## What an audit needs to answer

Keep this list in mind when you design logging:

- **Who** asked, and when?
- **What** did the system do: which model calls, retrievals and tool calls?
- **With which version** of the model, agent, instructions and guardrail?
- **On which evidence**: which sources were retrieved and cited?
- **Who signed off** on any risky action?

## Trace logging

**Tracing** records each step of a request as a **span** in one **trace**: the model call, each tool call, each retrieval, each agent step, with timings, token counts and attributes. Microsoft Foundry uses **OpenTelemetry**, an open standard for traces, with its generative AI conventions. Traces are sent to the **Application Insights** resource connected to your project.

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.telemetry import AIProjectInstrumentor
from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace

os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"  # opt in before instrument()
project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
configure_azure_monitor(connection_string=project.telemetry.get_application_insights_connection_string())
AIProjectInstrumentor().instrument()
client = project.get_openai_client()

tracer = trace.get_tracer("bike-support")
with tracer.start_as_current_span("support-answer") as span:
    span.set_attribute("app.agent_version", "7")
    span.set_attribute("app.guardrail", "support-default")
    response = client.responses.create(model=os.environ["MODEL_DEPLOYMENT"], input="When does my warranty end?")
    span.set_attribute("app.response_id", response.id)
```

**Retention** matters for audits. Application Insights keeps data in a Log Analytics workspace, and you set how long it is kept there. Set it to match your audit and legal needs, and export to long-term storage if you must keep records for longer.

## What to log, and what not to

Log what explains a decision:

- request and conversation **identifiers**, user or tenant identifiers (pseudonymous where possible);
- **versions**: model and model version, agent version, instructions version, guardrail name;
- **tool calls** with their arguments and results, and the agent's **decisions** (which tool, why it stopped);
- guardrail **annotations and blocks**.

Be careful with **message content**. Prompts and responses can contain personal data and secrets. Content recording in tracing can be turned on or off; for OpenAI instrumentation it is controlled by the `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` environment variable. If you record content, **redact** personal data first (for example with Azure Language PII detection) and never log keys or tokens.

## Provenance metadata

**Provenance** is the record of where an output came from. For each answer, keep:

- which **model and version**, **agent version** and **guardrail** produced it;
- which **sources** were retrieved and **cited**, with document IDs and versions.

For generated images, Azure OpenAI image models add **content credentials** based on the **C2PA** standard. These are signed metadata inside the file that say it was AI-generated and by which service, so anyone downstream can check its origin. For video and other media, check the current documentation for which models add them.

## Approval workflows

Some actions should never happen without a person's sign-off:

- **MCP tool approvals**: set `require_approval` on an MCP tool. The response then contains an `mcp_approval_request`; your app shows it to a reviewer and replies with an `mcp_approval_response` that approves or rejects it.
- **Microsoft Agent Framework**: mark a tool with `approval_mode="always_require"`, or add a human-in-the-loop request and response step to a workflow.
- **Azure Logic Apps**: an approval step, for example an email with approve and reject buttons, in a business process.

In every case, **record the approval**: who approved, what exactly, and when. Put the approval request ID and the reviewer in the trace.

## Control-plane changes

Audits also cover changes to the system itself. The **Azure activity log** records control-plane operations such as a new model deployment, a changed guardrail or a new role assignment, with who made them. Use **diagnostic settings** to send activity and resource logs to a Log Analytics workspace, where they can be kept and queried alongside your traces.

## A worked example

The disputed booking, from the shop's records:

1. **Trace**: the customer's prompt and conversation ID, agent `bike-support` version 7, guardrail `support-default`.
2. **Retrieval**: the warranty policy cited, document version from last spring.
3. **Approval**: the booking tool required approval; reviewer A. Rao approved it at 10:42, with the request ID.
4. **Tool call**: booking created with the approved arguments.
5. **Answer**: sent, with the cited source.

The records show the agent followed policy and a person approved the booking. The dispute is about the policy text, not the AI.

## Try it

1. Connect Application Insights to your project if it isn't connected yet. In Cloud Shell, run `source ~/ai103/bin/activate` and `pip install azure-monitor-opentelemetry`, then save the script above as `audit.py`.
2. Run it, wait a few minutes, then open **Tracing** in the Foundry portal and find the `app.agent_version` and `app.guardrail` attributes on your trace.
3. In the Azure portal, open the **Activity log** for `rg-ai103-labs` and find the operation that created a model deployment.
4. Nothing new was created, so there is nothing to clean up.

## Exam tips

- "Record every model call, tool call and agent step" points to **OpenTelemetry tracing** into **Application Insights**.
- "Prove an image was AI-generated" points to **content credentials (C2PA)**.
- "A person must approve before the agent calls a write tool" points to **MCP approvals** (`require_approval`) or an approval step in **Microsoft Agent Framework**.
- "Who created this deployment?" points to the **Azure activity log**.
- Redact personal data before storing prompts and responses.

## Key terms

- **Trace and span**: a trace is one request's record; spans are its steps.
- **OpenTelemetry**: an open standard for traces, metrics and logs.
- **Provenance**: the record of where an output came from.
- **Content credentials (C2PA)**: signed metadata that marks media as AI-generated.
- **Activity log**: Azure's record of control-plane operations.
