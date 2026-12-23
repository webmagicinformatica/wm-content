# Application Insights: requests, dependencies, distributed tracing and availability

Customers say checkout is slow, but only sometimes. The web app looks healthy, the API looks healthy, and the database team says nothing changed. Somewhere between them, time is lost. Application Insights, part of Azure Monitor, records what each request did and how long every call took, so you can follow one slow request across all three.

## Workspace-based resources

An Application Insights resource today is **workspace-based**: its telemetry is stored in a **Log Analytics workspace**, in tables such as `AppRequests`, `AppDependencies` and `AppExceptions`. That means you can query application telemetry with the same Kusto Query Language (KQL) you use for infrastructure logs, set one retention policy, and join app and platform data in one query.

Apps send telemetry using a **connection string**, which includes the ingestion endpoint. Ingestion with only an instrumentation key is no longer supported, so always configure the connection string, usually through the `APPLICATIONINSIGHTS_CONNECTION_STRING` setting.

## Instrumenting an app

There are two main ways to collect telemetry:

- **The Azure Monitor OpenTelemetry Distro**, for .NET, Java, Node.js and Python. It is Microsoft's packaging of OpenTelemetry: you add a package (or the Java agent), call one setup function, and common libraries such as web frameworks, HTTP clients and database drivers are traced automatically.
- **Autoinstrumentation** for Azure App Service and some other hosts, for supported languages. You turn Application Insights on in the portal and the platform adds the instrumentation, with no code change.

Use autoinstrumentation for a quick start; use the distro when you need custom telemetry or control over sampling.

## What gets collected

| Telemetry | What it is |
|---|---|
| Requests | Incoming calls your app handled, with duration and result code |
| Dependencies | Outgoing calls: HTTP, SQL, storage, queues, with duration and success |
| Exceptions | Errors, with stack traces |
| Traces | Log messages from your logging framework |
| Page views | Browser telemetry from the JavaScript SDK |
| Custom events and metrics | Business signals you record, such as "order placed" |

## Following a request: application map and transactions

Each request gets an **operation ID**, and the W3C Trace Context headers carry it to every downstream call. That is **distributed tracing**: telemetry from the web app, the API and the database call all share one ID.

- The **Application map** draws your components as nodes and the calls between them as lines, with call counts, average duration and failure rates. A slow or failing dependency stands out.
- **Transaction search** finds individual requests, exceptions or traces by time, name or property.
- **End-to-end transaction details** shows one operation as a timeline: the incoming request, every dependency it called, and how long each took.

The **Failures** and **Performance** views group the same data by operation, so you can start from "which operation is slowest" and drill into sample transactions.

## Availability

**Standard tests** call a URL from several Azure regions on a schedule and check the response code, content and TLS certificate. Set an alert rule so that you are notified when a chosen number of locations fail. Older URL ping tests are being retired; use standard tests for new work.

## Live metrics and sampling

**Live metrics** shows incoming requests, failures and performance counters with about a second of delay, which is useful while you deploy or fix an incident. It is not stored.

High-traffic apps can produce a lot of telemetry, and ingestion is billed. **Sampling** keeps a representative share of telemetry, and related items of one operation are kept or dropped together, so traces stay complete. Check the current documentation for the sampling options in your SDK, and the current pricing page for ingestion costs.

## Worked example

A Python API is instrumented with the distro:

```python
from azure.monitor.opentelemetry import configure_azure_monitor

configure_azure_monitor()  # reads APPLICATIONINSIGHTS_CONNECTION_STRING

from flask import Flask

app = Flask(__name__)

@app.route("/orders")
def orders():
    return {"orders": []}
```

`configure_azure_monitor()` runs before Flask is imported, so the web framework is instrumented. Every call to `/orders` becomes a request, and calls the API makes to other services become dependencies.

To find the slowest operations, query the workspace:

```kusto
AppRequests
| where TimeGenerated > ago(1h)
| summarize Requests = count(), Failed = countif(Success == false), P95 = percentile(DurationMs, 95) by Name
| order by P95 desc
```

In the slow checkout case, the application map shows the API's dependency on the database in red. Opening a sample transaction shows a SQL call that takes most of the request time, and the team adds the missing index.

## Try it

1. Create a Log Analytics workspace and a workspace-based Application Insights resource in a test resource group.
2. Create a Python virtual environment and install `azure-monitor-opentelemetry` and `flask`.
3. Save the code above, set `APPLICATIONINSIGHTS_CONNECTION_STRING` from the resource's **Overview** page, and run it with `flask run`.
4. Call `/orders` a few times, then open **Live metrics**, the **Application map** and **Transaction search**.
5. Clean up: delete the resource group.

## Exam tips

- Application Insights resources are workspace-based; use connection strings, not instrumentation keys.
- Distributed tracing: the application map and end-to-end transaction details follow one operation across components.
- Dependencies are outgoing calls; requests are incoming ones.
- Use standard availability tests from several regions with an alert rule.
- Sampling controls cost while keeping related telemetry together.

## Key terms

- **Dependency**: an outgoing call your app makes, such as to a database or another API.
- **Operation ID**: the identifier shared by all telemetry from one request.
- **OpenTelemetry**: an open standard and set of libraries for traces, metrics and logs.
- **Sampling**: keeping a representative share of telemetry to reduce volume and cost.
