# Lab: Call a protected tool with OAuth 2.0, limit the agent with a Principal Access Boundary policy and watch it in Agent Gateway

**Goal:** Put the refund tool behind a private API, the way a real backend would be. You deploy a tiny refunds API to Cloud Run that refuses unauthenticated calls. The agent's tool calls it with a Google-signed ID token that it gets as its own service account. You prove the call fails without a token and without the invoker role, and succeeds with both. Then you see how a Principal Access Boundary (PAB) policy caps what the agent can ever reach, and where to watch its traffic in Agent Gateway and Cloud Logging.

**Where and cost:** Cloud Shell and the console in your lab project. About 30 minutes. The Cloud Run service scales to zero and a few requests fit in the Cloud Run free tier. The source deploy runs one short Cloud Build build, which fits in the free build-minutes, and stores a small image in Artifact Registry, which has a small free storage allowance. PAB policies and IAM grants are free. The agent makes a few small Gemini calls. Check the current pricing pages for Cloud Run, Cloud Build, Artifact Registry and Gemini on Agent Platform. Your budget alert from the first lab still applies.

**Before you start:**

- Watch the lessons "Authentication for agent tools: OAuth 2.0 and secure tool execution", "Principal Access Boundary policies with Agent Identity" and "Agent Gateway: monitoring traffic and tracking agents".
- You need the support-desk agent in `~/agent-lab/support_desk` with the `issue_refund` tool and the approval gate from the approval lab, and the `support-agent` service account from the identity lab. Your user account must still have **Service Account Token Creator** on `support-agent`, as set up in that lab.
- In this lab the agent runs as `support-agent`. If your agent still screens prompts with the Model Armor callbacks from the Model Armor lab, grant `support-agent` the **Model Armor User** role first, or the screening calls will be refused:

  ```bash
  gcloud projects add-iam-policy-binding $(gcloud config get-value project) \
    --member="serviceAccount:support-agent@$(gcloud config get-value project).iam.gserviceaccount.com" \
    --role=roles/modelarmor.user --condition=None
  ```

- The Principal Access Boundary part needs a Google Cloud organization. If you use a personal account with no organization, you read that step instead of running it. Everything else works in any project.

## Step 1: Deploy a private refunds API

1. Open Cloud Shell and set some variables:

   ```bash
   source ~/adk-venv/bin/activate
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   export AGENT_SA=support-agent@${PROJECT_ID}.iam.gserviceaccount.com
   echo "$PROJECT_ID $REGION $AGENT_SA"
   ```

   The last command prints your project id, the region and the agent's service account email.

2. Create the API. It accepts a refund request, logs which identity called it, and returns a confirmation. It moves no money.

   ```bash
   mkdir -p ~/refunds-api && cd ~/refunds-api

   cat > main.py <<'EOF'
   """A tiny private refunds API for the lab. It records nothing and moves no money."""
   import base64
   import json

   from flask import Flask, jsonify, request

   app = Flask(__name__)


   def caller_email() -> str:
       """Reads the email claim from the ID token that Cloud Run already checked."""
       header = request.headers.get("Authorization", "")
       try:
           payload = header.split(" ", 1)[1].split(".")[1]
           payload += "=" * (-len(payload) % 4)
           return json.loads(base64.urlsafe_b64decode(payload)).get("email", "unknown")
       except (IndexError, ValueError):
           return "unknown"


   @app.post("/refunds")
   def create_refund():
       body = request.get_json(silent=True) or {}
       record = {
           "ticket_id": str(body.get("ticket_id", "")),
           "amount": float(body.get("amount", 0)),
           "caller": caller_email(),
       }
       # One structured log line per call: Cloud Logging stores it as jsonPayload.
       print(json.dumps({"severity": "INFO", "message": "refund recorded", **record}), flush=True)
       return jsonify({"status": "refunded", **record})
   EOF

   printf 'flask\ngunicorn\n' > requirements.txt
   echo 'web: gunicorn --bind :$PORT --workers 1 --threads 4 main:app' > Procfile
   ls
   ```

   `ls` shows `Procfile`, `main.py` and `requirements.txt`. Cloud Run checks the token before a request reaches this code, so the API only reads the caller's email from it for the log. It never checks the token itself.

3. Enable the APIs and deploy the service. `--no-allow-unauthenticated` keeps it private:

   ```bash
   gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
   gcloud run deploy refunds-api --source . --region=$REGION --no-allow-unauthenticated
   ```

   If you are asked to create an Artifact Registry repository, answer `y`. The build takes two to four minutes. The output ends with a **Service URL** that ends in `run.app`.

4. Save the URL:

   ```bash
   export REFUNDS_API_URL=$(gcloud run services describe refunds-api --region=$REGION --format='value(status.url)')
   echo $REFUNDS_API_URL
   ```

## Step 2: Prove the API is private

1. Call it with no token:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -X POST "$REFUNDS_API_URL/refunds" \
     -H "Content-Type: application/json" -d '{"ticket_id":"T-1001","amount":20}'
   ```

   The command prints `403` (or `401`). Cloud Run refused the call before it reached the code.

2. Call it with your own ID token:

   ```bash
   curl -s -X POST "$REFUNDS_API_URL/refunds" \
     -H "Authorization: Bearer $(gcloud auth print-identity-token)" \
     -H "Content-Type: application/json" -d '{"ticket_id":"T-1001","amount":20}'
   ```

   You get JSON with `"status": "refunded"` and `"caller"` set to your own email. As a project Owner, you already hold the Cloud Run invoker permission.

An ID token is an OAuth 2.0 and OpenID Connect token that Google signs. It says who the caller is, and its audience says which service it is for. Cloud Run checks the signature, the audience and the caller's `run.routes.invoke` permission on every request. The same pattern works for any service that accepts Google-signed tokens. For third-party APIs you would use an OAuth access token from that provider instead, as the lesson explains.

## Step 3: Make the refund tool call the API as the agent

1. Install the HTTP library and add the URL to the agent's settings:

   ```bash
   cd ~/agent-lab
   pip install --quiet requests
   echo "REFUNDS_API_URL=${REFUNDS_API_URL}" >> support_desk/.env
   tail -n 1 support_desk/.env
   ```

   The last line shows your service URL. It is not a secret.

2. Create `support_desk/refunds_client.py`. It replaces the printing refund tool with one that calls the API:

   ```bash
   cat > support_desk/refunds_client.py <<'EOF'
   """Refund tool that records refunds in the private refunds API."""
   import os

   import google.auth.transport.requests
   import google.oauth2.id_token
   import requests

   REFUNDS_API_URL = os.environ["REFUNDS_API_URL"]


   def issue_refund(ticket_id: str, amount: float) -> dict:
       """Issues a refund to the customer on a support ticket.

       Args:
           ticket_id: The support ticket id, for example T-1001.
           amount: The refund amount in US dollars.

       Returns:
           A dict with the status of the refund.
       """
       # The audience is the service URL. The token never reaches the model.
       token = google.oauth2.id_token.fetch_id_token(
           google.auth.transport.requests.Request(), REFUNDS_API_URL
       )
       response = requests.post(
           f"{REFUNDS_API_URL}/refunds",
           json={"ticket_id": ticket_id, "amount": amount},
           headers={"Authorization": f"Bearer {token}"},
           timeout=10,
       )
       if response.status_code in (401, 403):
           return {"status": "error",
                   "message": f"The refunds API refused the call (HTTP {response.status_code}). "
                              "Tell the user the refund could not be recorded. Do not retry."}
       if not response.ok:
           return {"status": "error",
                   "message": f"The refunds API failed (HTTP {response.status_code}). Do not retry."}
       return response.json()
   EOF
   ```

   `fetch_id_token` gets an ID token for the given audience from the environment. On Cloud Run or Agent Runtime it asks the metadata server, so the token belongs to the service's identity. In Cloud Shell, you point it at impersonated credentials for `support-agent` in the next step. The token stays inside the tool. The model only sees the tool's result.

3. In `support_desk/agent.py`, change the refund import so the tool comes from the new file. Keep the approval gate:

   ```python
   # Before:
   # from .refunds import issue_refund, refund_approval_gate
   # After:
   from .refunds import refund_approval_gate
   from .refunds_client import issue_refund
   ```

   Save the file. The `tools` list and the callbacks stay the same.

4. Run as the agent. Switch Application Default Credentials to `support-agent`, as you did in the identity lab, and point the ID token helper at the same file:

   ```bash
   gcloud auth application-default login --impersonate-service-account="$AGENT_SA"
   export GOOGLE_APPLICATION_CREDENTIALS=~/.config/gcloud/application_default_credentials.json
   ```

   Open the link, sign in and paste the code back. gcloud reports that it saved the credentials file.

5. Check whose token the tool will send:

   ```bash
   python3 - <<'EOF'
   import base64, json, os
   import google.auth.transport.requests, google.oauth2.id_token
   url = os.environ["REFUNDS_API_URL"]
   token = google.oauth2.id_token.fetch_id_token(google.auth.transport.requests.Request(), url)
   claims = json.loads(base64.urlsafe_b64decode(token.split(".")[1] + "=="))
   print("email:", claims.get("email"))
   print("aud:  ", claims.get("aud"))
   EOF
   ```

   You should see `email: support-agent@...` and `aud:` set to your service URL. You printed only the claims, never the token.

## Step 4: Watch the call fail, then grant the role

1. Start the web UI from `~/agent-lab` in the same terminal, so it keeps the variables you set:

   ```bash
   adk web --port 8000
   ```

   Open **Web preview > Change port** (port `8000`, then **Change and Preview**) and select `support_desk`.

2. Ask for a small refund, below the approval limit:

   ```
   Please refund 20 USD on ticket T-1001.
   ```

   The agent says the refund could not be recorded. In the **Events** tab, the `issue_refund` response shows `HTTP 403`. The agent had a valid token, but `support-agent` has no permission to invoke the service. A valid identity is not enough: the identity also needs a role.

3. In a second Cloud Shell tab (the **+** button), grant `support-agent` the invoker role on this one service only:

   ```bash
   gcloud run services add-iam-policy-binding refunds-api \
     --region=us-central1 \
     --member="serviceAccount:support-agent@$(gcloud config get-value project).iam.gserviceaccount.com" \
     --role=roles/run.invoker
   ```

   The output lists the service's policy with a `roles/run.invoker` binding for `support-agent`.

   **UI alternative:** open **Cloud Run > refunds-api > Security** (or the **Permissions** panel), click **Add principal**, enter the service account email and choose **Cloud Run Invoker**.

4. Wait a minute for the grant to take effect. Then click **New Session** in the web UI and ask for the same refund. This time the agent confirms it. The `issue_refund` response shows `"status": "refunded"` and `"caller": "support-agent@..."`.

5. Ask for `Please refund 90 USD on ticket T-1001.` It is above the approval limit, and no decision is recorded for it, so the approval gate from the previous lab still holds it with `pending_approval`, and no call reaches the API. Controls stack: the gate decides whether the tool runs, and IAM decides whether the API accepts the call.

**Agent Identity:** on Agent Runtime and other runtimes that support it, an agent can run as its own Agent Identity, a principal such as `principal://agents.global.org-ORGANIZATION_ID.system.id.goog/resources/aiplatform/projects/PROJECT_NUMBER/locations/REGION/reasoningEngines/ENGINE_ID` instead of a service account. In a project with no organization, the trust domain is `agents.global.proj-PROJECT_NUMBER.system.id.goog` instead. You grant it `roles/run.invoker` in the same way, and `fetch_id_token` gets its token from the metadata server. This lab uses a service account because it works in every project. Check the current Agent Identity documentation for the runtimes and principal formats.

## Step 5: Limit the agent with a Principal Access Boundary policy

**This step needs an organization. If you use a personal account, read along: the commands fail without one.**

The invoker role says what `support-agent` may do. A Principal Access Boundary policy sets the outer limit of where it can ever have access. Here the boundary is your lab project. If someone later grants `support-agent` a role in another project by mistake, that role has no effect.

1. Check whether your project belongs to an organization:

   ```bash
   gcloud projects describe $PROJECT_ID --format="value(parent.type,parent.id)"
   ```

   If the output is `organization` and a number, continue. If it is empty, stop here and read the rest of this step.

2. You need **Principal Access Boundary Admin** and **Principal Access Boundary User** on the organization, and **Project IAM Admin** on the project. Ask your organization administrator if you don't have them. Then set the organization id and write the rule file:

   ```bash
   export ORG_ID=$(gcloud projects describe $PROJECT_ID --format="value(parent.id)")
   cat > pab-rules.json <<EOF
   [
     {
       "description": "Support agent: own lab project only",
       "effect": "ALLOW",
       "resources": ["//cloudresourcemanager.googleapis.com/projects/${PROJECT_ID}"]
     }
   ]
   EOF
   ```

3. Create the policy:

   ```bash
   gcloud iam principal-access-boundary-policies create support-agent-pab \
     --organization=$ORG_ID --location=global \
     --display-name="Support agent boundary" \
     --details-rules=pab-rules.json \
     --details-enforcement-version=latest
   ```

   The command waits for a long-running operation and then prints the new policy.

4. Bind it to the agent's service account only. The binding targets every principal in the project, and the condition narrows it to `support-agent`:

   ```bash
   gcloud iam policy-bindings create support-agent-pab-binding \
     --project=$PROJECT_ID --location=global \
     --policy="organizations/${ORG_ID}/locations/global/principalAccessBoundaryPolicies/support-agent-pab" \
     --policy-kind=principal-access-boundary \
     --target-principal-set="//cloudresourcemanager.googleapis.com/projects/${PROJECT_ID}" \
     --condition-title="Support agent only" \
     --condition-expression="principal.type == 'iam.googleapis.com/ServiceAccount' && principal.subject == '${AGENT_SA}'"
   ```

   Binding conditions can only use `principal.type` and `principal.subject`. For a service account, the subject is its email.

   **For Agent Identity:** a PAB binding targets a principal set, not a single agent identity, so you would bind the policy to a set of agent identities (for example, all agents in a project) and narrow it with a condition. The supported principal sets and their exact formats are listed in the IAM documentation ("Supported principal sets" on the Principal Access Boundary pages). Check them before you use this, because PAB support for agent identities may still be in Preview.

5. Check the policy and binding:

   ```bash
   gcloud iam principal-access-boundary-policies describe support-agent-pab \
     --organization=$ORG_ID --location=global
   gcloud iam policy-bindings describe support-agent-pab-binding \
     --project=$PROJECT_ID --location=global
   ```

   Both print the resource you created.

6. Policies can take a few minutes to take effect. Then ask the agent for another small refund in a new session. It still works, because the refunds API is inside the boundary. A boundary never grants access. It only limits where roles can take effect. To see a denial, you would grant `support-agent` a role in a second project and call it there. The call would be refused even though the role exists, and the denial would appear in Cloud Audit Logs.

## Step 6: Watch the agent's traffic

**Agent Gateway.** In the console, search for **Agent Gateway**. It is under Agent Platform. A gateway sits between agents and the tools, models and agents they call. It checks each call against Agent Registry and IAM policies, and sends access logs to Cloud Logging and traces to Cloud Trace. Setting one up needs an organization setting, an Agent Registry in the same region, and an Agent Identity for each agent. For agents on Cloud Run, outbound traffic reaches the gateway through Secure Web Proxy, and parts of this may still be in preview. Your agent runs in Cloud Shell, so its traffic doesn't pass through a gateway. If your organization already has a gateway, open it and look for:

- the agent's identity on each call
- the destination, such as `refunds-api`, and whether the gateway allowed or blocked it
- denied calls to destinations that aren't registered

Check the current Agent Gateway documentation for setup steps and launch stages.

**Fallback: Cloud Logging.** You can see the same facts for this one tool in Cloud Logging:

1. Open **Logging > Logs Explorer**, paste this query and click **Run query**:

   ```
   resource.type="cloud_run_revision"
   resource.labels.service_name="refunds-api"
   jsonPayload.message="refund recorded"
   ```

   Each entry shows `ticket_id`, `amount` and `caller`. The agent's calls show `support-agent@...`, and your curl call shows your own email.

2. Replace the last line with `httpRequest.status=403` and run the query again. You see the refused calls: your curl with no token, and the agent's call before the role grant. They never reached the API's code, so only Cloud Run's request log records them.

## Check your work

- The call without a token was refused with `403` or `401`.
- The agent's first refund failed with `HTTP 403`, and the same refund succeeded after you granted `roles/run.invoker`.
- Logs Explorer shows a `refund recorded` entry with `caller` set to `support-agent@...`.
- With an organization: `support-agent-pab` and `support-agent-pab-binding` exist, and the agent's refund still works inside the boundary.

## Clean up

1. Stop `adk web` with **Ctrl+C**. Switch Cloud Shell back to your own credentials:

   ```bash
   unset GOOGLE_APPLICATION_CREDENTIALS
   gcloud auth application-default revoke
   ```

   Confirm with `Y`.

2. Restore the printing refund tool, because the API is about to go. In `support_desk/agent.py`, change the import back to `from .refunds import issue_refund, refund_approval_gate` and delete the `from .refunds_client import issue_refund` line. Then remove the URL from the settings:

   ```bash
   cd ~/agent-lab
   sed -i '/^REFUNDS_API_URL=/d' support_desk/.env
   ```

3. Delete the Cloud Run service, its image repository and the source bucket:

   ```bash
   gcloud run services delete refunds-api --region=$REGION --quiet
   gcloud artifacts repositories delete cloud-run-source-deploy --location=$REGION --quiet
   gcloud storage buckets list --format="value(name)" | grep run-sources
   gcloud storage rm -r "gs://run-sources-${PROJECT_ID}-${REGION}"
   ```

   Only delete the repository if nothing else in it is yours to keep. Use the bucket name the `list` command printed. Deleting the service also removes its invoker binding.

4. If you created the boundary, delete the binding first, then the policy:

   ```bash
   gcloud iam policy-bindings delete support-agent-pab-binding --project=$PROJECT_ID --location=global
   gcloud iam principal-access-boundary-policies delete support-agent-pab --organization=$ORG_ID --location=global
   ```

5. Delete the local API folder with `rm -rf ~/refunds-api`. Keep the `support-agent` service account and the agent folder for the next lab.

## Troubleshooting

- **`DefaultCredentialsError: Neither metadata server or valid service account credentials are found`.** `GOOGLE_APPLICATION_CREDENTIALS` is not set in the terminal that runs `adk web`. Run the `export` in step 3 again in that tab, then restart `adk web`.
- **The token check fails with a permission error on `iam.serviceAccounts.getOpenIdToken` or `generateIdToken`.** Your user needs **Service Account Token Creator** on `support-agent`, and the IAM Service Account Credentials API must be enabled. Both were set up in the identity lab. Run `gcloud services enable iamcredentials.googleapis.com` and check the grant.
- **Still `403` after granting `roles/run.invoker`.** Wait a minute and use a new session. Check that the grant names `support-agent` and the `refunds-api` service in `us-central1`.
- **The source deploy fails with a permission error during the build.** Read the message, then check the Cloud Run "deploy from source" documentation for the roles the build service account needs. This is the same fix as in the Cloud Run deployment lab.
- **`policy-bindings create` fails with a permission or organization error.** The project has no organization, or you lack the PAB roles. Read along for that step; the rest of the lab doesn't depend on it.
