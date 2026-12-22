# Agent Identity: giving each agent its own permissions

Picture two agents in one project. A support-desk agent reads help-centre articles, and a billing agent reads invoices. Both run as the project's default service account, which can change almost anything. One morning a table is missing, and the logs say only that the default service account deleted it. You cannot tell which agent did it, and either agent could have done it. Giving each agent its own identity fixes both problems.

## Why an agent needs its own identity

An **identity**, or **principal**, is who a request comes from. Google Cloud checks every request against **IAM** (Identity and Access Management), the system that decides who may do what on which resource.

Agents often end up with one of two poor choices:

- **A shared service account.** It must hold every permission that any agent needs, so each agent gets far more access than its own tools use. Audit logs show one name for all of them.
- **A user's keys or credentials.** The agent can then do everything that person can do. Long-lived keys also tend to leak into code, prompts and chat logs.

An agent acts, not just answers. If someone hijacks it, for example through prompt injection, it can do whatever its identity allows. A separate identity with a small set of roles keeps that damage small and makes every action traceable to one agent.

## How Agent Identity works

**Agent Identity** gives an agent on Google Cloud its own distinct principal, designed for agents rather than borrowed from a person or a shared account. You then grant IAM roles to that principal in the usual way, at the narrowest level that works: a dataset, a bucket or a single project.

Agent Identity is new, and the console paths, the principal format and how it is created can change. Check the current Agent Identity documentation before you rely on a specific command. Where it is not yet available in your project, a **dedicated service account per agent** follows the same pattern and works with any runtime.

## Acting as the agent or on behalf of the user

An agent can call a tool in two ways.

| | As the agent | On behalf of the user |
|---|---|---|
| Credentials | The agent's own identity and roles | Access the user delegated, usually through OAuth 2.0 |
| Who can see what | Every user gets the same access | The agent sees only what that user can see |
| Audit log principal | The agent | The user |
| Good for | Shared data, such as help articles | Personal data, such as a user's files or mailbox |

If the data belongs to a user, acting on their behalf stops the agent from reaching anyone else's data. The details of OAuth flows come up when we look at authentication for agent tools.

## Worked example: an identity for the support-desk agent

This uses the service account fallback, so you can run it in any project. First create the identity with no roles, then grant the one project role it needs to call Gemini models on Agent Platform (Vertex AI).

```bash
PROJECT_ID=$(gcloud config get-value project)
gcloud iam service-accounts create support-agent \
  --display-name="Support desk agent"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:support-agent@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"
```

The agent's retrieval tool reads one BigQuery dataset. Grant read access on that dataset only, not on the project. Run this in the BigQuery console, replacing `my-project` with your project id:

```sql
GRANT `roles/bigquery.dataViewer`
ON SCHEMA `my-project.help_centre`
TO "serviceAccount:support-agent@my-project.iam.gserviceaccount.com";
```

To run queries, the identity also needs permission to create query jobs, for example `roles/bigquery.jobUser` on the project. That is the whole list: call Gemini, run queries, read one dataset.

When the agent is deployed, you attach the identity to the runtime (for example the service account of a Cloud Run service). To test locally as the agent, you can impersonate it with `gcloud auth application-default login --impersonate-service-account=<email>`, which needs the Service Account Token Creator role on that service account.

## Auditing what an agent did

**Cloud Audit Logs** record who did what, where and when.

- **Admin Activity** logs record changes to resources and are always written.
- **Data Access** logs record reads. They are off by default for most services, so turn them on where your agent reads sensitive data. Check each service's documentation.

Because the agent has its own principal, one filter lists everything it did:

```bash
SA="support-agent@$(gcloud config get-value project).iam.gserviceaccount.com"

gcloud logging read \
  "protoPayload.authenticationInfo.principalEmail=\"$SA\"" \
  --limit=10 --freshness=1d
```

Denied requests appear too, which helps you spot a missing role or a hijacked agent probing for access.

## Rotating and revoking access

- **Avoid downloaded keys.** An identity attached to the runtime gets short-lived tokens automatically, so there is nothing to rotate or leak.
- **Agent gains a tool:** add one narrow role for that tool.
- **Agent loses a tool:** remove its role the same day.
- **Agent retired or suspected hijacked:** disable the identity first so it can no longer authenticate, then remove its role bindings and delete it.
- **Review regularly.** Unused permissions add risk with no benefit.

## Try it

1. Open Cloud Shell in your lab project.
2. Create an identity: `gcloud iam service-accounts create try-agent --display-name="Try agent"`.
3. Grant one role: `gcloud projects add-iam-policy-binding "$(gcloud config get-value project)" --member="serviceAccount:try-agent@$(gcloud config get-value project).iam.gserviceaccount.com" --role="roles/aiplatform.user"`.
4. In the console, open **IAM & Admin > IAM**, find `try-agent` and confirm it has exactly one role.
5. Open **Logging > Logs Explorer**, run the query `protoPayload.methodName="SetIamPolicy"` and find the entry for your grant. Note that your own account is the principal, because you made the change.
6. Clean up: remove the binding, then delete the identity.

```bash
PROJECT_ID=$(gcloud config get-value project)
gcloud projects remove-iam-policy-binding "$PROJECT_ID" \
  --member="serviceAccount:try-agent@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"
gcloud iam service-accounts delete "try-agent@${PROJECT_ID}.iam.gserviceaccount.com" --quiet
```

## Exam tips

- An answer that uses a shared default service account or a user's key for an agent is usually wrong. Look for one identity per agent with narrow roles.
- If the data belongs to the user, choose delegated access on behalf of the user. If the data is shared, use the agent's own identity.
- "Which agent did this?" points to Cloud Audit Logs filtered by the agent's principal. This only works when agents have separate identities, and reads need Data Access logs.
- Prefer identities attached to the runtime, with short-lived tokens, over downloaded keys. To stop an agent quickly, disable its identity.

## Key terms

- **Principal:** the identity a request comes from, such as a user, a service account or an agent identity.
- **Agent Identity:** a distinct Google Cloud principal for an agent, which you grant IAM roles to.
- **Role binding:** a grant of one role to one principal on one resource.
- **Delegated access:** credentials a user grants an agent so it can act on their behalf, usually through OAuth 2.0.
- **Cloud Audit Logs:** logs of who did what on Google Cloud resources, split into Admin Activity and Data Access logs.
- **Impersonation:** acting as a service account with short-lived tokens instead of a key.
