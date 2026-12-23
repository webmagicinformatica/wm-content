# Deploying an ADK agent to Agent Runtime and Cloud Run

Your support-desk agent answers tickets well in `adk web` inside Cloud Shell. Then another team asks for an address that their help-desk app can call. You need the agent running on managed infrastructure, behind authentication, with a safe way to ship the next version and to undo it.

## Two targets for one agent

Deploying does not change your agent. The same folder, with `agent.py` and its `root_agent`, can go to either target.

- **Cloud Run**: ADK packages the agent into a container with a small web server. This is the same API server that `adk api_server` starts. You call it over HTTP.
- **Agent Runtime** (formerly Agent Engine): you upload the agent itself. The platform hosts it with managed sessions, and you call it through the Agent Platform SDK or its REST API.

Choosing between them is covered when we compare runtimes. Here you focus on how to deploy and call each one.

## Deploying to Cloud Run with `adk deploy cloud_run`

Run the command from the folder that contains your agent folder:

```bash
adk deploy cloud_run \
  --project=agent-lab-ab \
  --region=us-central1 \
  --service_name=support-agent \
  --env GOOGLE_CLOUD_LOCATION=global \
  ./support_desk
```

What it does, in order:

1. Generates a Dockerfile around your agent code and its requirements.
2. Builds a container image with Cloud Build.
3. Stores the image in Artifact Registry.
4. Deploys a Cloud Run service from the image, with environment variables that point the agent at Gemini on Agent Platform.

`--region` is where the Cloud Run service runs. By default the command also sets `GOOGLE_CLOUD_LOCATION`, the location the agent sends model calls to, to that same region. Current Gemini Flash models are offered at the `global` location rather than in `us-central1`, so `--env GOOGLE_CLOUD_LOCATION=global` keeps the service in `us-central1` and sends model calls to `global`. If the deployed agent returns `NOT_FOUND` for the model, check that the model is offered at the location in `GOOGLE_CLOUD_LOCATION`.

A `--with_ui` option adds the development web page. Leave it off for production. Flags change between ADK versions, so check `adk deploy cloud_run --help` before you rely on one.

**Authentication.** If the deploy asks whether to allow unauthenticated invocations, answer `N`. An agent can call tools and spend money, so it must never be open to anyone on the internet. A hidden URL is not security. Callers need the Cloud Run Invoker role (`roles/run.invoker`):

```bash
gcloud run services add-iam-policy-binding support-agent \
  --region=us-central1 \
  --member=serviceAccount:helpdesk-app@agent-lab-ab.iam.gserviceaccount.com \
  --role=roles/run.invoker
```

## Deploying to Agent Runtime

You can deploy from Python with the Agent Platform SDK:

```python
import vertexai
from vertexai import agent_engines
from support_desk.agent import root_agent

vertexai.init(project="agent-lab-ab", location="us-central1", staging_bucket="gs://agent-lab-ab-staging")
app = agent_engines.AdkApp(agent=root_agent)
remote = agent_engines.create(
    agent_engine=app,
    requirements=["google-cloud-aiplatform[adk,agent_engines]"],
    env_vars={"GOOGLE_CLOUD_LOCATION": "global"},  # model calls go to the global endpoint
)

for event in remote.stream_query(user_id="u1", message="Status of ticket T-1001?"):
    print(event)
```

You wrap the agent in an ADK app, create the remote agent, then stream a query with a user id and a message. The agent runs in `us-central1`. Agent Runtime sets `GOOGLE_CLOUD_LOCATION` to the deployment region by default, and `env_vars` overrides it so the model calls go to `global`. The events come back much as they do in the web UI. ADK also has an `adk deploy agent_engine` command. The SDK module and the command may still use the older name, Agent Engine, and the API is changing, so check the current documentation for the exact calls and options.

There is no anonymous endpoint: callers need IAM permission on Agent Platform in your project.

## Identity, settings and secrets

| Concern | Do this |
|---|---|
| Identity | Run as the agent's own service account, not the default compute account |
| Permissions | Grant only the roles its tools need, for example calling Gemini models and reading one dataset |
| Settings | Environment variables for plain values: model name, project, region |
| Secrets | Secret Manager, never environment variable values, code or instructions |

Environment variable values are visible in the console, so never put secrets there. On Cloud Run, set the identity and expose a secret as an environment variable at runtime:

```bash
gcloud run services update support-agent \
  --region=us-central1 \
  --service-account=support-agent@agent-lab-ab.iam.gserviceaccount.com \
  --set-secrets=TICKETS_API_KEY=tickets-api-key:1
```

The service account needs the Secret Manager Secret Accessor role (`roles/secretmanager.secretAccessor`) on that secret. Pinning a version number (`:1`) instead of `latest` makes each release repeatable. For Agent Runtime, the service identity and secret references are set in the deployment configuration; check the current documentation, including whether Agent Identity is available for your project.

## Rolling out and rolling back

| | Cloud Run | Agent Runtime |
|---|---|---|
| New version | Each deploy creates a new revision | Update the deployed agent or create a new one |
| Gradual release | Split traffic between revisions | Run a second agent and move callers |
| Roll back | Send all traffic to the previous revision | Redeploy the previous version from source control |

On Cloud Run, old revisions stay available. List them, then move traffic:

```bash
gcloud run revisions list --service=support-agent --region=us-central1
gcloud run services update-traffic support-agent --region=us-central1 \
  --to-revisions=support-agent-00002-abc=100
```

To release gradually, give the new revision a small share first, for example `--to-revisions=NEW=10,OLD=90` with real revision names. For both targets, tag every release in source control and run your evalset before each one.

## Worked example: call the deployed support-desk agent

```bash
SERVICE_URL=$(gcloud run services describe support-agent --region=us-central1 --format='value(status.url)')
TOKEN=$(gcloud auth print-identity-token)

curl -H "Authorization: Bearer $TOKEN" "$SERVICE_URL/list-apps"

curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  "$SERVICE_URL/apps/support_desk/users/u1/sessions/s1" -d '{}'

curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  "$SERVICE_URL/run" \
  -d '{"appName":"support_desk","userId":"u1","sessionId":"s1","newMessage":{"role":"user","parts":[{"text":"What is the status of ticket T-1001?"}]}}'
```

The first call returns a list containing `support_desk`. The second creates a session. The third returns a JSON list of events, ending with the agent's answer. The same request without the token returns `403 Forbidden`.

## Try it

Builds, image storage and model calls can cost money; check the current pricing page.

1. In Cloud Shell, go to the folder that contains `support_desk` and run `gcloud config set project agent-lab-ab` with your project id.
2. Run the `adk deploy cloud_run` command above. Answer `N` to unauthenticated invocations. Then make the service run as the agent's own service account: `gcloud run services update support-agent --region=us-central1 --service-account=support-agent@agent-lab-ab.iam.gserviceaccount.com` (with your project id).
3. Run the worked example. You should see the agent's name, then its answer.
4. Run `curl "$SERVICE_URL/list-apps"` without the header and confirm you get `403 Forbidden`.
5. Clean up if you are not continuing to the lab: `gcloud run services delete support-agent --region=us-central1`, then delete the image in Artifact Registry (check the repository the deploy created).

## Exam tips

- `adk deploy cloud_run` builds a container image and deploys a Cloud Run service; Agent Runtime hosts the agent object with managed sessions.
- A public, unauthenticated agent endpoint is never the right answer. Look for Cloud Run Invoker or IAM permissions.
- Secrets belong in Secret Manager, read by the agent's own service account with the Secret Accessor role.
- Rollback on Cloud Run means moving traffic to a previous revision, not rebuilding.

## Key terms

- **Revision**: an immutable version of a Cloud Run service created by each deploy.
- **Identity token**: a short-lived token that proves who is calling a Cloud Run service.
- **Cloud Run Invoker**: the IAM role that allows a principal to call a service.
- **Staging bucket**: a Cloud Storage bucket the SDK uses to upload the agent for Agent Runtime.
- **Secret Manager**: the Google Cloud service that stores and versions secrets.
