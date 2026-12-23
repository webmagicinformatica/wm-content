# Observability for agents: Cloud Logging, Cloud Trace and metrics

A user tells you the support agent "takes forever" on some tickets. You open the request log for the service and see one line: status 200, 2.4 seconds. That tells you something was slow. It does not tell you what was slow.

An agent request is not one step. It is a chain of model calls and tool calls, and any link in that chain can be slow or fail. **Observability** means collecting enough signals to see inside that chain without changing the code each time something goes wrong.

## Three signals

| Signal | What it records | Where you read it on Google Cloud |
|---|---|---|
| Traces | One request end to end, with the timing of every step | Cloud Trace (Trace Explorer) |
| Logs | Single events, with as much detail as you write | Cloud Logging (Logs Explorer) |
| Metrics | Numbers over time across all requests | Cloud Monitoring dashboards and alerts |

Cloud Logging and Cloud Trace are part of Google Cloud Observability.

## What to capture

For every agent request, capture:

- **Model calls**: which model ran, how long it took, and how many tokens went in and out.
- **Tool calls**: the tool name, whether it succeeded, and how long it took.
- **Tokens**: they drive cost, so you need them per request.
- **Latency**: for the whole request and for every step.
- **Errors**: model errors, tool errors, timeouts and quota errors.

## Traces: OpenTelemetry from ADK into Cloud Trace

A **trace** is the record of one request. It is made of **spans**, and each span is one timed step, such as a model call or a tool call. Spans are nested: a tool call span sits under the agent run that started it.

The Agent Development Kit (ADK) is built with **OpenTelemetry**, an open standard for traces, metrics and logs. It creates spans for the agent run, each model call and each tool call. Depending on the version, spans also carry attributes such as the model name and token counts.

To send those spans to Cloud Trace, you turn on tracing when you deploy. With the ADK command line, the `--trace_to_cloud` option does this for Cloud Run; Agent Runtime has its own tracing setting. Flag names change quickly, so check `adk deploy cloud_run --help` and the current documentation.

Two things must also be in place:

- The Cloud Trace API is enabled in the project.
- The agent's service identity has permission to write traces, for example the Cloud Trace Agent role (`roles/cloudtrace.agent`).

In the console, **Trace Explorer** shows each trace as a **waterfall**: one bar per span, nested under the step that started it.

## Worked example: reading one waterfall

Here is the slow request from the start, with illustrative timings:

- Whole request: 2.4 s
- First model call: 0.6 s (it decides to call a tool)
- Tool `get_ticket_status`: 1.2 s
- Second model call: 0.5 s (it writes the answer)

The tool takes half the request. The model is not the problem; the tool is. The next place to look is that tool's own logs.

## Structured logs in Cloud Logging

Logs tell you what happened inside a step. On Cloud Run, if you print one JSON object per line to standard output, Cloud Logging stores it as a **structured** entry. The `severity` and `message` fields are recognised, and every other field lands in `jsonPayload`, where you can filter on it.

```python
import json
def log_tool_call(tool, ticket_id, duration_ms, status):
    print(json.dumps({
        "severity": "INFO",
        "message": "tool call finished",
        "tool": tool,
        "ticket_id": ticket_id,
        "duration_ms": duration_ms,
        "status": status,
    }))

log_tool_call("get_ticket_status", "T-1042", 1200, "ok")
```

You can then find every call to one tool in Logs Explorer or from Cloud Shell:

```bash
gcloud logging read 'jsonPayload.tool="get_ticket_status"' --limit=10
```

Use logs to find out what happened, and traces to find out where the time went. If you add the trace id to a log entry in the special field `logging.googleapis.com/trace` (value `projects/PROJECT_ID/traces/TRACE_ID`), you can jump from a slow span straight to its logs.

### Keep personal data out

- Log the ticket id, not the ticket text. Prompts and answers often hold personal data.
- Traces can capture prompt and response content too, depending on your settings. Check what yours records.
- Sensitive Data Protection can find and mask personal data where you need it.
- Limit who can read logs, and keep them only as long as you need them.

## Metrics and dashboards

Traces and logs explain single requests. Metrics show the trend across all of them.

- **Latency percentiles**: track p50, p95 and p99, not averages. The 95th percentile tells you how slow things get for one request in twenty, which an average hides.
- **Error rate**: failed requests divided by all requests, for the whole service and for each tool, so one failing tool does not hide in the total.
- **Cost per request**: tokens used multiplied by the current price. Check the current pricing page.

Cloud Run gives you request metrics already, such as request count and latency. **Log-based metrics** turn your structured log fields into numbers you can chart on a Cloud Monitoring dashboard.

## Alerts on the signals that matter

Alert on symptoms users feel, not on every single tool error:

- p95 latency above your target for several minutes
- a rising error rate
- cost per request jumping

Create these as alerting policies in Cloud Monitoring with a notification channel. Every alert should have a clear action; an alert nobody acts on trains people to ignore alerts.

## Try it

This uses the support-desk agent you deployed to Cloud Run when you deployed an ADK agent.

1. In Cloud Shell, set your project and the region of your Cloud Run service:
   ```bash
   export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
   export REGION=us-central1
   gcloud services enable cloudtrace.googleapis.com
   ```
2. Grant the agent's service account the Cloud Trace Agent role (replace `support-agent` with your service account's name):
   ```bash
   gcloud projects add-iam-policy-binding $GOOGLE_CLOUD_PROJECT --member="serviceAccount:support-agent@$GOOGLE_CLOUD_PROJECT.iam.gserviceaccount.com" --role="roles/cloudtrace.agent"
   ```
3. Redeploy from the folder that contains your agent folder, with the same options you used before plus `--trace_to_cloud`:
   ```bash
   adk deploy cloud_run --project=$GOOGLE_CLOUD_PROJECT --region=$REGION --service_name=support-agent --env GOOGLE_CLOUD_LOCATION=global --trace_to_cloud ./support_desk
   ```
4. Send three questions to the service the same way you did after deploying it.
5. In the console, search for **Trace Explorer**, open one trace and find the longest span.
6. Read the service's recent logs:
   ```bash
   gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="support-agent"' --limit=10 --freshness=1h
   ```
   You should see entries from the last hour, including your requests.
7. Create a log-based metric that counts error entries:
   ```bash
   gcloud logging metrics create agent-errors --description="Agent error log entries" --log-filter='resource.type="cloud_run_revision" AND resource.labels.service_name="support-agent" AND severity>=ERROR'
   ```
8. Clean up: delete the metric with `gcloud logging metrics delete agent-errors`. Delete the Cloud Run service when you no longer need it, as the deployment lab shows.

## Exam tips

- When a question asks which step of a request is slow, the answer is a trace, not logs or an average latency chart.
- Prefer percentiles such as p95 over averages for latency targets and alerts.
- Structured JSON logs make fields filterable and usable in log-based metrics; plain text lines do not.
- Expect a requirement to keep personal data out of logs: log ids, and mask with Sensitive Data Protection.
- Alerts belong on user-facing symptoms (latency, error rate, cost per request), each with a clear action.

## Key terms

- **Trace**: the record of one request across all its steps.
- **Span**: one timed step inside a trace.
- **OpenTelemetry**: an open standard for traces, metrics and logs.
- **Structured log**: a log entry with named fields you can filter on.
- **Percentile (p95)**: the value that 95% of requests are faster than.
- **Log-based metric**: a metric counted or measured from log entries.
- **Alerting policy**: a Cloud Monitoring rule that notifies you when a metric crosses a threshold.
