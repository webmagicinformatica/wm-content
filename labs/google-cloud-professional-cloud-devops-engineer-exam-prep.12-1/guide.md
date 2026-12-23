# Lab: Trace a request through Cloud Run with OpenTelemetry

**Goal**: add OpenTelemetry tracing and trace-linked structured logs to `hello-devops`, ship it as `v4`, find a 200 ms span in Trace Explorer, and open that request's log lines straight from the trace.

**Where and cost**: your Google Cloud DevOps lab project, in Cloud Shell and the console. About 15 minutes. One Cloud Build run and a few dozen traced requests cost next to nothing; Cloud Trace and Cloud Logging volumes stay far inside their free allotments. Check the current pricing pages if you send heavy traffic.

**Before you start**: continue in Cloud Shell from the metrics and alerting labs. `hello-devops` runs `v2` in `us-central1` with `hello-runtime` as its service account, no `ERROR_RATE`, and all traffic on the latest revision. The Cloud Trace API was enabled in the first lab. Cloud Deploy first deployed this service, so the next Cloud Deploy release would replace the changes you make here with gcloud.

## Add OpenTelemetry to the app

1. Go to the app folder: `cd ~/devops-lab/app`
2. Replace `requirements.txt`. The OpenTelemetry packages are pinned to one matching set, because the SDK and the instrumentation libraries are released together:

   ```bash
   cat > requirements.txt <<'TXT'
   Flask==3.1.*
   gunicorn==23.*
   opentelemetry-api==1.46.2
   opentelemetry-sdk==1.46.2
   opentelemetry-instrumentation-flask==0.67b2
   opentelemetry-exporter-gcp-trace==1.15.0
   TXT
   ```

3. Replace `main.py`. The route still returns the same text, so the test from the pipeline lab still passes:

   ```bash
   cat > main.py <<'PY'
   import json
   import os
   import random
   import time

   from flask import Flask
   from opentelemetry import trace
   from opentelemetry.instrumentation.flask import FlaskInstrumentor
   from opentelemetry.sdk.resources import Resource
   from opentelemetry.sdk.trace import TracerProvider
   from opentelemetry.sdk.trace.export import SimpleSpanProcessor
   from opentelemetry.sdk.trace.sampling import ALWAYS_ON

   PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "")

   provider = TracerProvider(
       resource=Resource.create({"service.name": "hello-devops"}),
       sampler=ALWAYS_ON,
   )
   if os.environ.get("K_SERVICE"):
       # Only on Cloud Run: export spans to Cloud Trace
       from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

       provider.add_span_processor(
           SimpleSpanProcessor(CloudTraceSpanExporter(project_id=PROJECT_ID))
       )
   trace.set_tracer_provider(provider)
   tracer = trace.get_tracer(__name__)

   app = Flask(__name__)
   FlaskInstrumentor().instrument_app(app)


   def log(message, severity="INFO"):
       """Write one structured log line that Cloud Logging links to the current trace."""
       entry = {"severity": severity, "message": message}
       ctx = trace.get_current_span().get_span_context()
       if ctx.is_valid:
           entry["logging.googleapis.com/trace"] = (
               f"projects/{PROJECT_ID}/traces/{format(ctx.trace_id, '032x')}"
           )
           entry["logging.googleapis.com/spanId"] = format(ctx.span_id, "016x")
           entry["logging.googleapis.com/trace_sampled"] = ctx.trace_flags.sampled
       print(json.dumps(entry), flush=True)


   @app.route("/")
   def index():
       with tracer.start_as_current_span("slow-call"):
           time.sleep(0.2)  # a simulated slow dependency
           log("slow call finished")
       if random.random() < float(os.environ.get("ERROR_RATE", "0")):
           log("simulated failure", severity="ERROR")
           return "simulated failure\n", 500
       version = os.environ.get("APP_VERSION", "dev")
       greeting = os.environ.get("GREETING", "hello")
       log(f"served greeting for {version}")
       return f"{greeting} from hello-devops {version}\n"
   PY
   ```

What each part does:

- `FlaskInstrumentor` creates a server span (`GET /`) for every request, and continues the trace when the request carries a `traceparent` header.
- `start_as_current_span("slow-call")` is a manual child span around the 200 ms sleep.
- `log()` prints one JSON line. Cloud Run sends it to Cloud Logging as a structured entry, and the `logging.googleapis.com/trace` and `spanId` fields link it to the span.
- The exporter only starts on Cloud Run (`K_SERVICE` is set there), so the pytest step in Cloud Build runs without sending anything.
- `ALWAYS_ON` records every request, and `SimpleSpanProcessor` exports each span as it ends. Both suit a lab: Cloud Run only gives an instance CPU while it handles requests, so a background batch might wait. A busy production service would sample a fraction (for example `ParentBased(TraceIdRatioBased(0.1))`) and use `BatchSpanProcessor`.

## Grant the role, build and deploy v4

4. Let the runtime identity write spans:

   ```bash
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member=serviceAccount:hello-runtime@$PROJECT_ID.iam.gserviceaccount.com \
     --role=roles/cloudtrace.agent
   ```

   Console alternative: **IAM & Admin > IAM > Grant access**, principal `hello-runtime@<your project id>.iam.gserviceaccount.com`, role **Cloud Trace Agent**.

5. Build `v4` with the same command as every earlier build:

   ```bash
   gcloud builds submit --config cloudbuild.yaml \
     --service-account projects/$PROJECT_ID/serviceAccounts/ci-builder@$PROJECT_ID.iam.gserviceaccount.com \
     --substitutions _TAG=v4
   ```

   The `test` step shows `1 passed`, then the image builds and the build ends with `SUCCESS`.

6. Deploy it and tell the app its project ID:

   ```bash
   gcloud run services update hello-devops --region us-central1 \
     --image us-central1-docker.pkg.dev/$PROJECT_ID/devops-repo/hello-devops:v4 \
     --update-env-vars GOOGLE_CLOUD_PROJECT=$PROJECT_ID
   gcloud run services update-traffic hello-devops --region us-central1 --to-latest
   ```

## Send requests and find the slow span

7. Send 20 requests:

   ```bash
   URL=$(gcloud run services describe hello-devops --region us-central1 --format='value(status.url)')
   TOKEN=$(gcloud auth print-identity-token)
   for i in $(seq 1 20); do curl -s -H "Authorization: Bearer $TOKEN" $URL; done
   ```

   Each line ends with `from hello-devops v4`, and each takes a little over 200 ms.

8. In the console, open **Trace > Trace explorer** (or type `Trace explorer` in the console search bar). Set the time range to the last 30 minutes. Wait a minute and refresh if nothing shows yet.
9. In the filters, add **Span name** `GET /` (or **Service name** `hello-devops`). Click one of the points or rows to open the trace.
10. In the waterfall, find the `GET /` span and its child `slow-call`. The child bar takes about 200 ms, almost the whole request: this is the slow span. Click it to see its details and duration.

## Open the logs from the trace

11. In the span details panel, open the logs for the trace (the **Logs & events** tab or a **View logs** link, depending on the console version). You see `slow call finished` and `served greeting for v4`.
12. Confirm the trace ID matches. Open one log line in **Logging > Logs Explorer**: its `trace` field ends with the same 32-character trace ID shown at the top of the trace. You can also query it directly:

    ```
    trace="projects/YOUR_PROJECT_ID/traces/TRACE_ID"
    ```

If no traces appear after a few minutes, look in the Logs Explorer for errors from the revision; a `PermissionDenied` message means the role in step 4 is missing on `hello-runtime`.

## Check your work

- Trace Explorer shows traces for `hello-devops`, each with a `slow-call` span of about 200 ms.
- The log lines open from the trace, and their `trace` field carries the same trace ID.

## Clean up

Keep the service on `v4`: later labs use it, and tracing costs nothing at this volume. Nothing else was created.
