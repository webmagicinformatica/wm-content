# Lab: Deploy the support-desk agent to Cloud Run

**Goal:** Deploy your ADK support-desk agent to Cloud Run as a private service. It runs as the agent's own service account. You will prove that a request with an identity token gets an answer and a request without one is refused.

**Where and cost:** Your Google Cloud lab project, using Cloud Shell and the console. It takes about 15 minutes, and the build alone takes several of those. You pay for a short Cloud Build run, a container image stored in Artifact Registry, a few Cloud Run requests and a few Gemini calls. Free tiers and trial credits usually cover a lab this size, but check the current pricing pages. The service scales to zero, so it costs nothing while idle. The stored image still has a small storage cost.

## Before you start

- You have the support-desk agent folder from the earlier ADK labs. It contains `__init__.py` and an `agent.py` that defines `root_agent`.
- You have the service account you created for the agent in the identity lab. It already holds its least-privilege roles.
- Your user account is an Owner of the lab project. Owners can deploy and invoke Cloud Run services.

## Prepare the deployment

1. Open Cloud Shell and go to the folder that **contains** your agent folder. Activate the virtual environment you created for ADK, for example `source ~/adk-venv/bin/activate`.
2. If your tools import extra libraries, list them in a `requirements.txt` file inside the agent folder so the container installs them. For example, the BigQuery retrieval tool needs `google-cloud-bigquery`.
3. Set some variables. Replace the agent folder name, region and service account with yours. Use the same region as in the earlier labs.

```bash
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1
export AGENT_DIR=support_desk
export SERVICE_NAME=support-desk-agent
export AGENT_SA=support-agent@${PROJECT_ID}.iam.gserviceaccount.com
echo "$PROJECT_ID $REGION $AGENT_DIR $SERVICE_NAME $AGENT_SA"
```

The last command should print your project id, the region, the folder name, the service name and the service account email on one line.

## Deploy with `adk deploy cloud_run`

4. Run the deployment. `--app_name` must match the agent folder name, because the API uses it in its paths. `--region` is where the Cloud Run service runs. `--env GOOGLE_CLOUD_LOCATION=global` sets where the agent sends its Gemini calls: without it, the command sets that variable to the service's region, `us-central1`, where current Gemini Flash models are not offered.

```bash
adk deploy cloud_run \
  --project=$PROJECT_ID \
  --region=$REGION \
  --service_name=$SERVICE_NAME \
  --app_name=$AGENT_DIR \
  --env GOOGLE_CLOUD_LOCATION=global \
  ./$AGENT_DIR
```

The command may print a yellow line saying it ignores `GOOGLE_CLOUD_LOCATION` in `.env` because `--region` was passed. That is expected: the `--env` flag sets the location for the deployed agent.

5. Answer the prompts as they appear:
   - If you are asked to enable APIs such as Cloud Run Admin, Cloud Build or Artifact Registry, answer `y`.
   - If you are asked to create an Artifact Registry repository for source deploys, answer `y`.
   - When asked **Allow unauthenticated invocations to [support-desk-agent] (y/N)?**, answer `N`. This keeps the agent private.
6. Wait for the build and deploy to finish. The output ends with a **Service URL** that ends in `run.app`.

If the build fails with a permission error, read the message and check the Cloud Run "deploy from source" documentation for the roles the build service account needs.

If `adk deploy cloud_run --help` does not list `--env`, upgrade ADK with `pip install --upgrade google-adk`. As a fallback, set the variable after the deploy: `gcloud run services update $SERVICE_NAME --region=$REGION --update-env-vars=GOOGLE_CLOUD_LOCATION=global`.

## Run the service as the agent's identity

The first revision runs as the project's default compute service account. Switch it to the agent's own account.

7. In the console, search for **Cloud Run** in the top search bar and open it. Click **support-desk-agent**.
8. Click **Edit & deploy new revision**.
9. Open the **Security** tab. Under **Service account**, select your agent's service account.
10. Click **Deploy** and wait until the new revision shows a green check.
11. Open the service's **Security** tab and confirm that **Require authentication** is selected. If the console layout differs, check the current Cloud Run documentation.

**CLI fallback** for steps 7 to 11:

```bash
gcloud run services update $SERVICE_NAME --region=$REGION --service-account=$AGENT_SA
gcloud run services get-iam-policy $SERVICE_NAME --region=$REGION
```

The first command deploys a new revision. The policy printed by the second command must not list `allUsers`. If it does, remove that binding:

```bash
gcloud run services remove-iam-policy-binding $SERVICE_NAME --region=$REGION \
  --member=allUsers --role=roles/run.invoker
```

Recent ADK versions may also let you pass extra `gcloud` flags such as `--service-account` during the deploy itself. Check `adk deploy cloud_run --help`.

## Call the service

12. Get the service URL and an identity token:

```bash
export APP_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format='value(status.url)')
export TOKEN=$(gcloud auth print-identity-token)
```

13. Create a session, then send a message. Replace `T-1001` with a ticket id from your `get_ticket_status` dictionary.

```bash
curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  "$APP_URL/apps/$AGENT_DIR/users/user_1/sessions/session_1" -d '{}'

curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  "$APP_URL/run" -d "{
    \"app_name\": \"$AGENT_DIR\",
    \"user_id\": \"user_1\",
    \"session_id\": \"session_1\",
    \"new_message\": {\"role\": \"user\", \"parts\": [{\"text\": \"What is the status of ticket T-1001?\"}]}
  }"
```

   - The first call returns a JSON session object with `"id": "session_1"`.
   - The second call returns a JSON list of events: a `functionCall` to `get_ticket_status`, its `functionResponse`, and a final event whose `text` gives the ticket's status.
   - If the second call returns an error that mentions `NOT_FOUND` or a model that was not found, check that the model is offered at the location the service uses: `gcloud run services describe $SERVICE_NAME --region=$REGION --format=yaml | grep -A1 GOOGLE_CLOUD_LOCATION` should show `global`.

14. Now send the same request without a token:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST -H "Content-Type: application/json" "$APP_URL/run" -d '{}'
```

   The command prints `403` (Forbidden), or `401`. Either one means Cloud Run refused the request before it reached your agent.

## Find the request in the logs

15. In the console, open **Cloud Run > support-desk-agent** and click the **Logs** tab.
16. Find the request log entry for `POST /run` with status `200`. Expand it to see the latency and the revision that served it. You may also see the refused request with a `403` status.
17. Click **View in Logs Explorer** to open the same entries with the full query. You will use these logs again in the tracing lab.

## Check your work

You are done when all of these are true:

- An authenticated `/run` request returns the agent's answer, including the `get_ticket_status` call.
- The request without a token is refused with `403` or `401`.
- The service's **Security** tab shows **Require authentication**.
- The latest revision runs as the agent's service account.
- The `POST /run` request appears in the service's **Logs** tab.

## Clean up

- Keep the `support-desk-agent` service for the next lab. It scales to zero when idle.
- Do not allow unauthenticated access to it at any point.
- You will delete the service and its container images in Artifact Registry at the end of the next lab.
