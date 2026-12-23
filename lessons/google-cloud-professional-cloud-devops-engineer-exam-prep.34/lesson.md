# Telemetry from services and agents: GKE, Cloud Run, Agent Platform, ADK and Antigravity

A support agent answers customers using a model and two tools: one looks up orders, one issues refunds. One morning, answers take twenty seconds and the monthly model bill has doubled. Is the model slow, is a tool failing, or is the agent looping? Without telemetry from each step, you can only guess. The same is true for the containers and serverless services underneath it.

## GKE: what you get and what you turn on

Google Kubernetes Engine (GKE) sends telemetry to Cloud Logging and Cloud Monitoring by default:

- **System logs and metrics**: from Kubernetes components and nodes, such as node CPU and memory, pod restarts and container usage.
- **Workload logs**: everything your containers write to standard output and standard error.

You can add more with the cluster's logging and monitoring settings:

- **Control-plane logs and metrics**: from the API server, scheduler and controller manager. They help when deployments hang or pods won't schedule.
- **Managed Service for Prometheus**: for metrics your applications expose.

```bash
gcloud container clusters update my-cluster --location=us-central1 \
  --logging=SYSTEM,WORKLOAD,API_SERVER \
  --monitoring=SYSTEM,API_SERVER,SCHEDULER,CONTROLLER_MANAGER
```

Extra logs and metrics add volume and cost, so turn on what you will use.

## Cloud Run: built in, plus structured logs

Cloud Run gives you, without any setup:

- **Request logs**: one entry per request, with method, URL, status, latency and the revision.
- **Container logs**: what your code writes to standard output and standard error.
- **Metrics**: request count by response code, request latencies, instance count, CPU and memory use, and billable instance time.

To make your own logs useful, write them as **structured logs**: one JSON object per line. Cloud Logging reads `severity` and `message`, keeps the other fields in `jsonPayload`, and links the entry to a trace when you include the `logging.googleapis.com/trace` field.

```python
import json
import os

from flask import request

PROJECT = os.environ.get("PROJECT_ID", "my-project")


def log(message, **fields):
    trace_id = request.headers.get("X-Cloud-Trace-Context", "").split("/")[0]
    entry = {"severity": "INFO", "message": message, **fields}
    if trace_id:
        entry["logging.googleapis.com/trace"] = f"projects/{PROJECT}/traces/{trace_id}"
    print(json.dumps(entry), flush=True)
```

Every log line written during a request now opens next to its trace in Cloud Trace and Logs Explorer.

## AI agents on Agent Platform and ADK

An agent request is not one call. It is a chain: the model plans, calls a tool, reads the result, calls the model again, perhaps calls another tool, then answers. You need to see each step.

- **Agent Development Kit (ADK)** has OpenTelemetry tracing built in. Each request becomes a trace, with spans for the agent run, each **model call** and each **tool call**.
- Agents deployed on **Gemini Enterprise Agent Platform** can send those traces to **Cloud Trace** and logs to **Cloud Logging** when you enable tracing. Check the current documentation for the setting and what the platform records for you.
- **Token counts**: each model response reports input and output tokens. Record them as span attributes (OpenTelemetry's generative AI conventions use names such as `gen_ai.usage.input_tokens`) and in a structured log line, then build a distribution log-based metric to chart tokens per request.

Agent products and their telemetry options change quickly, so treat the specifics as a starting point and check the current documentation.

## Antigravity and agent activity

**Antigravity** is Google's agent-first development environment, where agents plan, edit code, run commands and use a browser. It keeps a record of what its agents did, such as plans, task lists and the results of their actions, so a developer can review and approve the work. For a team, that record answers "what did the agent change, and why?" Check the current documentation for which activity can be exported to your own logging and how.

When agents act on your cloud, **Cloud Audit Logs** still record every API call under the identity they used. Give each agent its own service account so its actions are easy to find.

## What to watch for agents

| Signal | Why it matters |
|---|---|
| **Tool error rate** | a failing tool makes the agent retry or answer badly |
| **Tokens per request** | drives cost; a jump often means a loop or a bloated prompt |
| **Latency per step** | shows whether the model or a tool is slow |
| **Steps per request** | a rising count suggests the agent is looping |
| **Cost** | tokens times price, plus the platform and tools |

Alert on the symptoms (end-to-end latency, error rate) and use the per-step data to find the cause.

## Worked example: the slow support agent

You open one slow request in Cloud Trace. The trace has a model call span of under two seconds, a successful `lookup_order` tool span, then a second model call, and a `refund` tool span that takes fifteen seconds before timing out. The structured log line for the request shows its token count, which is three times the usual, because the agent retried the refund twice with the whole conversation. Fix the refund tool's timeout, and both latency and tokens return to normal. A chart of tokens per request from a log-based metric confirms it.

## Try it

Use Cloud Shell in a project with a Cloud Run service. This costs nothing.

1. Send a request to the service, then open **Logging > Logs Explorer**.
2. Run the query `resource.type="cloud_run_revision" AND log_id("run.googleapis.com/requests")` and open one entry to see the status, latency and revision.
3. Open **Monitoring > Metrics explorer** and chart *Cloud Run Revision > Request latencies* at the 95th percentile.
4. Nothing to clean up.

## Exam tips

- To troubleshoot GKE scheduling or API problems, enable **control-plane** logs and metrics; they are not all on by default.
- Correlate Cloud Run logs with traces by writing **structured JSON logs** with the `logging.googleapis.com/trace` field.
- For an agent, look for **per-step spans** (model and tool calls) and **token counts**; these explain both latency and cost.
- A sudden rise in tokens per request with the same traffic often means retries or loops, not more users.

## Key terms

- **Structured log**: a log line written as JSON, so its fields can be filtered and used in metrics.
- **Span**: one timed step within a trace, such as a model call or a tool call.
- **Token count**: how many input and output tokens a model call used, the main driver of model cost.
- **Control-plane metrics**: metrics from the Kubernetes API server, scheduler and controller manager.
