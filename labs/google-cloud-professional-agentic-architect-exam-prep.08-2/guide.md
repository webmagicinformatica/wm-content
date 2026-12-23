# Lab: Find a slow tool call in Cloud Trace

## Goal

You make the ticket tool slow on purpose, send traced requests to your Cloud Run agent, and find the slow tool span in Trace Explorer. Then you remove the delay, redeploy, and confirm that the new trace no longer shows it.

## Where and cost

- **Where:** your Google Cloud lab project, using Cloud Shell and the console.
- **Time:** about 12 minutes.
- **Cost:** small. Each redeploy runs a Cloud Build build, each request makes a few Gemini calls, and Cloud Trace stores the spans. Cloud Run scales to zero when idle. Check the current pricing pages for Cloud Build, Cloud Run, Cloud Trace and Gemini on Agent Platform. Your budget alert from the first lab still applies.

## Before you start

Continue in your ADK agent folder in Cloud Shell, with the authenticated Cloud Run service from the previous lab.

This lab calls the folder `support_desk`, the service `support-desk-agent` and the agent's service account `support-agent`. Use your own names wherever they differ. Set these variables once:

```bash
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1   # the region you deployed the service to in the previous lab
export SERVICE=support-desk-agent
export APP=support_desk
export AGENT_SA=support-agent@${PROJECT_ID}.iam.gserviceaccount.com
```

The command prints nothing. Run `echo $PROJECT_ID $REGION` and check that both values are set.

## Let the agent write traces

1. In the console, open **APIs & Services > Library**, search for `Cloud Trace API`, open it and click **Enable**. If the button says **Manage**, the API is already on.
2. Open **IAM & Admin > IAM** and click **Grant access**.
3. In **New principals**, type your agent's service account email. In **Select a role**, choose **Cloud Trace Agent**. Click **Save**.

CLI fallback:

```bash
gcloud services enable cloudtrace.googleapis.com
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:${AGENT_SA}" \
  --role="roles/cloudtrace.agent"
```

The output lists the updated policy, including a binding for `roles/cloudtrace.agent`.

## Add a delay and redeploy with tracing

4. In Cloud Shell, click **Open Editor** and open `support_desk/agent.py`.
5. Add `import time` at the top of the file. Then make `time.sleep(1)` the first line inside `get_ticket_status`. Leave the rest of the function as it is:

```python
import time

def get_ticket_status(ticket_id: str) -> dict:
    """Returns the status of a support ticket by its id."""
    time.sleep(1)  # lab only: simulate a slow backend
    # ... your existing lookup code stays here ...
```

6. Save the file. Redeploy with the same command you used in the previous lab, and add the tracing flag:

```bash
adk deploy cloud_run \
  --project "$PROJECT_ID" \
  --region "$REGION" \
  --service_name "$SERVICE" \
  --env GOOGLE_CLOUD_LOCATION=global \
  --trace_to_cloud \
  ./support_desk
```

ADK flag names change between versions. Run `adk deploy cloud_run --help` and check the current ADK documentation if `--trace_to_cloud` is not listed. Keep `--env GOOGLE_CLOUD_LOCATION=global` on every redeploy: without it, the deploy resets the agent's model location to `$REGION`, where current Gemini Flash models are not offered, and requests fail with a model `NOT_FOUND` error. If your ADK version has no `--env` flag and you used the `gcloud run services update` fallback in the previous lab, run that same update again after every redeploy in this lab. If your previous deploy passed extra settings, pass them again in the same way. If the tool asks whether to allow unauthenticated invocations, answer `N`.

The deploy ends with a service URL.

7. In the console, open **Cloud Run > Services > support-desk-agent** and open the **Security** tab. Check two things:
   - the service account is your agent's account;
   - authentication still requires it.

## Send three requests

8. Run this in Cloud Shell. Replace `T-1001` with a ticket id from your tool's dictionary.

```bash
URL=$(gcloud run services describe "$SERVICE" --region "$REGION" --format='value(status.url)')
TOKEN=$(gcloud auth print-identity-token)
for i in 1 2 3; do
  SID="s-$(date +%s)-$i"
  curl -s -X POST "$URL/apps/$APP/users/lab-user/sessions/$SID" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}' > /dev/null
  curl -s -o /dev/null -w "Request $i: %{http_code} in %{time_total}s\n" -X POST "$URL/run" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d "{\"app_name\":\"$APP\",\"user_id\":\"lab-user\",\"session_id\":\"$SID\",\"new_message\":{\"role\":\"user\",\"parts\":[{\"text\":\"What is the status of ticket T-1001?\"}]}}"
done
```

You should see three lines with status `200` and a time in seconds. Note the times; you compare them later.

## Find the slow span in Trace Explorer

9. In the console search bar, type `Trace Explorer` and open it. It is part of Google Cloud Observability. Traces can take a minute or two to appear.
10. Set the time range to the last 30 minutes. In the span table or the chart of spans, select one of your requests. The trace details open as a waterfall of spans.
11. Read the waterfall from top to bottom. You will see:
    - an invocation span for the whole request;
    - an agent run span;
    - model call spans, named with `call_llm`;
    - a tool span, named like `execute_tool get_ticket_status`.

    Exact span names can differ between ADK versions.
12. Click the tool span. Its duration is a little over one second, and it sits between two model calls. That is your slow tool call.

## Remove the delay and compare

13. In `agent.py`, delete the `time.sleep(1)` line and the `import time` line. Save the file, then run the deploy command from step 6 again.
14. Run the request loop from step 8 again. Each request should take about one second less than before.
15. In Trace Explorer, open one of the new traces. Find the `get_ticket_status` tool span and compare its duration with the old one. It is now a few milliseconds instead of more than a second. Most of the remaining time is in the model call spans.

## Check your work

- You can point to the slow `get_ticket_status` tool span (just over one second) in a trace from the first set of requests.
- In a trace from the second set, the same tool span no longer shows the delay.

## Clean up

Delete the Cloud Run service and its container images in Artifact Registry. The next lab runs the agent locally, so it does not need them.

1. Open **Cloud Run > Services**. Select `support-desk-agent`, click **Delete** and confirm.
2. Open **Artifact Registry > Repositories** and open `cloud-run-source-deploy`, the repository that source deploys use.
   - Select the image for your service and click **Delete**.
   - If nothing else in the repository is yours to keep, you can delete the whole repository instead.

CLI fallback:

```bash
gcloud run services delete "$SERVICE" --region "$REGION" --quiet
gcloud artifacts repositories delete cloud-run-source-deploy --location "$REGION" --quiet
```

Source deploys also upload your code to a Cloud Storage bucket, usually named `run-sources-PROJECT_ID-REGION`. Open **Cloud Storage > Buckets**, find it and delete it, or from Cloud Shell:

```bash
gcloud storage buckets list --format="value(name)" | grep run-sources
gcloud storage rm -r "gs://run-sources-${PROJECT_ID}-${REGION}"
```

Keep the agent folder and the agent's service account for the remaining labs.
