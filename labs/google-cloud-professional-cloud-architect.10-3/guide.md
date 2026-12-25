# Lab: Find the root cause of failing requests with Logs Explorer and Error Reporting, then write a blameless postmortem

**Goal:** practise a troubleshooting method, not just the tools. You deploy a small Cloud Run function with a hidden bug, see the symptom in metrics, narrow it down with Logs Explorer, find the stack trace in Error Reporting, fix the cause, verify the fix, and write a short blameless postmortem.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console. About 30 minutes. The function's requests and build fall within the free tiers of Cloud Run and Cloud Build, and Error Reporting and the default logs have no charge at this volume. Delete the function at the end.

**Before you start:** watch the lesson "Troubleshooting and root cause analysis: a method, the tools and blameless postmortems". Continue in the project from the first lab. Your user account is an Owner of the project.

## Step 1: Deploy the service with a bug

1. Enable the APIs and write the function. It returns the price per item of an order; one input breaks it:

   ```bash
   gcloud services enable cloudfunctions.googleapis.com cloudbuild.googleapis.com run.googleapis.com artifactregistry.googleapis.com
   export REGION=us-central1
   mkdir -p ~/rca-lab && cd ~/rca-lab
   cat > main.py <<'EOF'
   import functions_framework

   @functions_framework.http
   def unit_price(request):
       total = float(request.args.get("total", "10"))
       items = int(request.args.get("items", "1"))
       return {"unit_price": round(total / items, 2)}
   EOF
   echo "functions-framework==3.*" > requirements.txt
   ```

2. Deploy it as a Cloud Run function:

   ```bash
   gcloud functions deploy unit-price --gen2 --region=$REGION \
     --runtime=python312 --source=. --entry-point=unit_price \
     --trigger-http --allow-unauthenticated
   export URL=$(gcloud functions describe unit-price --region=$REGION --format="value(serviceConfig.uri)")
   curl -s "$URL?total=30&items=3"; echo
   ```

   The deployment takes two or three minutes. The last command prints `{"unit_price":10.0}`.

## Step 2: Create the incident

Simulate a day of traffic in which some clients send an empty order:

```bash
for i in $(seq 1 30); do
  curl -s -o /dev/null -w "%{http_code} " "$URL?total=$i&items=$(( i % 5 ))"
done; echo
```

Most requests print `200`, but every fifth one prints `500`. Pretend you didn't write this loop: a customer reports "some checkout requests fail".

## Step 3: Confirm and scope the symptom

Start from what users see, then narrow down.

1. In the console, open **Cloud Run**, select the `unit-price` service and open **Metrics**. The **Request count** chart shows 2xx and 5xx responses. Note the share of 5xx: about 20%.
2. Write the scope in one line: which service, since when, how many requests, which users. Here: `unit-price`, starting with your test, about 1 in 5 requests.

## Step 4: Find the error in the logs

1. Open **Logs Explorer**. In the query box, paste and run:

   ```
   resource.type="cloud_run_revision"
   resource.labels.service_name="unit-price"
   severity>=ERROR
   ```

2. Expand one entry. Its text holds a Python traceback ending in `ZeroDivisionError: float division by zero`, on the line `return {"unit_price": round(total / items, 2)}`.
3. Find the request that caused it. Change the query to show the request log lines with status 500:

   ```
   resource.type="cloud_run_revision"
   resource.labels.service_name="unit-price"
   httpRequest.status=500
   ```

   Expand one and read `httpRequest.requestUrl`. Every failing URL has `items=0`.

   **CLI alternative:**

   ```bash
   gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="unit-price" AND httpRequest.status=500' \
     --limit=5 --format="value(httpRequest.requestUrl)"
   ```

## Step 5: See the error grouped in Error Reporting

Open **Error Reporting**. After a minute or two it lists one error group, `ZeroDivisionError: float division by zero`, for `unit-price`, with the number of occurrences, the first and last time seen, and the stack trace. Error Reporting groups repeated crashes into one problem and can notify you about new error groups, so you don't read thousands of log lines.

Select **Acknowledge** to show the team someone is working on it.

## Step 6: Fix the root cause and verify

The root cause isn't "a 500 error": it is that the code doesn't validate `items`, so an empty order crashes the function. Fix it by rejecting bad input with a clear client error:

```bash
cat > main.py <<'EOF'
import functions_framework

@functions_framework.http
def unit_price(request):
    total = float(request.args.get("total", "10"))
    items = int(request.args.get("items", "1"))
    if items < 1:
        return {"error": "items must be at least 1"}, 400
    return {"unit_price": round(total / items, 2)}
EOF
gcloud functions deploy unit-price --gen2 --region=$REGION \
  --runtime=python312 --source=. --entry-point=unit_price \
  --trigger-http --allow-unauthenticated
for i in $(seq 1 10); do curl -s -o /dev/null -w "%{http_code} " "$URL?total=$i&items=$(( i % 5 ))"; done; echo
```

The output now shows `200` and `400`, and no `500`. A 400 tells the caller what to fix; a 500 told them nothing. In Error Reporting, set the error group to **Resolved**. If it happens again, Error Reporting reopens it.

## Step 7: Write a blameless postmortem

Create a short postmortem in Cloud Shell, focused on the system, not on a person:

```bash
cat > postmortem.md <<'EOF'
# Postmortem: unit-price returned 500 for empty orders

Impact: about 20% of requests failed with HTTP 500 during the test window.
Detection: customer report; no alert existed for the 5xx rate.
Root cause: the function divided by the item count without validating it.
Trigger: clients sent orders with items=0.
Resolution: input validation returns HTTP 400; deployed and verified.

What went well: logs and Error Reporting pointed to the exact line within minutes.
What went wrong: no unit test for zero items; no alert on 5xx rate.

Action items (each with an owner and a date):
1. Add a unit test for items=0 and other invalid input.
2. Add an alerting policy on the 5xx ratio for unit-price.
3. Document the API's input rules for client teams.
EOF
cat postmortem.md
```

Notice what the document doesn't contain: who wrote the bug. Action items fix the system so the next person can't make the same mistake.

## Check your work

- You found `ZeroDivisionError` in Logs Explorer and linked it to requests with `items=0`.
- Error Reporting showed the error group, and you marked it resolved.
- After the fix, the loop shows no `500` responses.
- `postmortem.md` has impact, root cause, resolution and action items.

## Clean up

```bash
gcloud functions delete unit-price --region=$REGION --quiet
rm -rf ~/rca-lab
```

The function's container images stay in an Artifact Registry repository named `gcf-artifacts` in `us-central1`. Delete it if you created no other functions: `gcloud artifacts repositories delete gcf-artifacts --location=$REGION --quiet`. Deployments also leave small source buckets whose names start with `gcf-v2-sources-` and `gcf-v2-uploads-`; list them with `gcloud storage buckets list --format="value(name)"` and delete them with `gcloud storage rm -r gs://BUCKET_NAME` if only this lab used them.

## Troubleshooting

- **The deployment fails with a message about the build service account's permissions.** In some new projects, builds run as the Compute Engine default service account, which needs the **Cloud Build Service Account** role (`roles/cloudbuild.builds.builder`). Grant it in **IAM** as the error message suggests, and deploy again.
- **No error group in Error Reporting.** It needs a stack trace in the logs and can take a few minutes. Run the loop in step 2 again.
- **`404` instead of `500` or `200`.** Use the URL from `gcloud functions describe` and keep the `?total=...&items=...` part in quotes.
