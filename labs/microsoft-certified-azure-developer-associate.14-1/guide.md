# Lab: Trace a Python app with OpenTelemetry and query it with KQL

**Goal:** send OpenTelemetry traces, logs and an exception from a Python script to Application Insights with the Azure Monitor OpenTelemetry Distro, follow one run as an end-to-end transaction, and query the telemetry with KQL.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3) and the Azure portal. About 30 minutes. Application Insights bills for the data its Log Analytics workspace ingests; a few runs of this script ingest very little. Delete everything at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Register the providers and add the extension once:

```bash
az provider register -n Microsoft.Insights --wait
az provider register -n Microsoft.OperationalInsights --wait
az extension add --name application-insights --upgrade
```

## 1. Create a workspace and a workspace-based Application Insights resource

```bash
az monitor log-analytics workspace create -g rg-ai200-labs -n law-ai200 -l eastus
az monitor app-insights component create -g rg-ai200-labs -a appi-ai200 -l eastus \
  --workspace $(az monitor log-analytics workspace show -g rg-ai200-labs -n law-ai200 --query id -o tsv)
export APPLICATIONINSIGHTS_CONNECTION_STRING=$(az monitor app-insights component show -g rg-ai200-labs -a appi-ai200 --query connectionString -o tsv)
```

The connection string tells the exporter where to send telemetry. It isn't a secret like a key, but keep it out of source code anyway.

## 2. Write an instrumented script

```bash
pip install --quiet azure-monitor-opentelemetry requests
cat > app.py <<'PY'
import logging
import random
import sys
import time

from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace

configure_azure_monitor(logger_name="ragapp")   # reads APPLICATIONINSIGHTS_CONNECTION_STRING
import requests                                  # imported after configure so its calls are traced

tracer = trace.get_tracer(__name__)
log = logging.getLogger("ragapp")

def answer(question: str, fail: bool) -> None:
    with tracer.start_as_current_span("answer-question") as span:
        span.set_attribute("question.length", len(question))
        with tracer.start_as_current_span("embed-question"):
            time.sleep(random.uniform(0.05, 0.2))
        with tracer.start_as_current_span("vector-search") as search:
            time.sleep(random.uniform(0.1, 0.4))
            search.set_attribute("search.top_k", 5)
        requests.get("https://example.com", timeout=10)   # an outgoing HTTP dependency
        log.warning("answered with low confidence")
        if fail:
            raise ValueError("model returned an empty answer")

fail = len(sys.argv) > 1 and sys.argv[1] == "fail"
try:
    answer("How do I rotate a secret?", fail)
except ValueError:
    log.error("request failed")
PY
export OTEL_SERVICE_NAME=rag-api
for i in 1 2 3 4; do python app.py; done
python app.py fail
```

The exception recorded on the span is exported to the `exceptions` table automatically. Each run creates one trace: a parent span with two child spans, an HTTP dependency for the call to example.com, a warning log and, in the last run, an exception. `OTEL_SERVICE_NAME` becomes the cloud role name. The exporter sends data in batches and flushes it when the script exits.

## 3. Follow a transaction

Telemetry takes a few minutes to appear. In the portal, open **appi-ai200 > Investigate > Search** (Transaction search), choose **Last 30 minutes**, select an `answer-question` item and open its end-to-end transaction view. You see `answer-question` with `embed-question`, `vector-search` and the HTTP call under it on one timeline, and the trace for the failing run shows the exception.

## 4. Query with KQL

Open **appi-ai200 > Monitoring > Logs**, close the queries gallery, and run each query (the classic table names work here):

```kusto
dependencies
| where timestamp > ago(1h)
| summarize count(), percentiles(duration, 50, 95) by name, type
| order by percentile_duration_95 desc
```

The in-process spans (`embed-question`, `vector-search`) appear as dependencies of type `InProc`, and the call to example.com as `HTTP`.

```kusto
exceptions
| where timestamp > ago(1h)
| summarize count() by type, outerMessage
```

```kusto
exceptions
| where timestamp > ago(1h)
| join kind=inner (dependencies | where timestamp > ago(1h)) on operation_Id
| project operation_Id, problemId, dependency = name, duration
```

The join keeps only the dependencies from the failing run, because they share its `operation_Id`. When both tables have a column with the same name, such as `timestamp`, KQL renames the right-hand one (`timestamp1`).

## Check your work

- The end-to-end transaction view shows the custom spans and the HTTP call under one operation.
- Your KQL queries return durations by dependency, one exception of type `ValueError`, and the joined rows for the failing run.

## Clean up

These are the last labs, so delete the whole lab resource group, which removes Application Insights, the workspace and anything left from earlier labs:

```bash
az group delete --name rg-ai200-labs --yes --no-wait
```

Check after a few minutes with `az group list -o table`. Keep or delete the budget as you like.
