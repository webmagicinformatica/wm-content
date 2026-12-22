# Authentication for agent tools: OAuth 2.0 and secure tool execution

Your support-desk agent has two jobs that reach other systems. It reads a customer's open tickets in a helpdesk tool. It also posts a daily summary to an internal reporting API as itself. Both calls need a credential, so you must decide which kind, who it belongs to and where it is kept.

## What it is and why it matters

Agent tools call APIs. Every call should carry a credential that proves who is calling and limits what the caller can do. OAuth 2.0 is the authorization framework most APIs use for this. The caller does not send a password or a permanent key. It presents an **access token**, a short-lived string issued for specific **scopes**. Scopes are named permissions such as `tickets.read`.

This matters more for agents than for ordinary apps. An agent chooses its tool calls from text it reads, and prompt injection can manipulate that text. If a tool holds a broad, permanent key, a hijacked agent gets all of that power. If it holds a narrow, short-lived token, the damage is small and it expires.

## The four OAuth 2.0 roles

| Role | What it is | In the support-desk example |
|---|---|---|
| Client | The application making the call | The agent's tool code, or the app hosting the agent |
| Resource owner | Whoever owns the data | The customer whose tickets are read |
| Authorization server | Signs users in, asks for consent, issues tokens | The helpdesk provider's sign-in service |
| Resource server | The API that checks each token | The helpdesk tickets API |

## Two grants for two kinds of access

A **grant** is the way a client obtains a token.

- **Client credentials**: the agent acts as itself. It sends its client id and client secret to the token endpoint and gets a token. No user is involved. Use it for the agent's own resources, such as the reporting API.
- **Authorization code**: the agent acts on behalf of a user. The user signs in at the authorization server, sees the requested scopes and consents. The server sends a short-lived code to the client's redirect address, and the client exchanges the code for tokens. Where the provider supports it, add **PKCE** (Proof Key for Code Exchange), which stops a stolen code from being used by someone else.

The rule: if the data belongs to a user, the user consents. Don't reach a user's data through the agent's own broad access.

For Google APIs, the agent's own identity (a service account, or Agent Identity where available) gets OAuth access tokens through Application Default Credentials. The client libraries fetch and refresh tokens for you, so there is no client secret to manage.

## Scopes, expiry, refresh and storage

- **Scopes**: request the narrowest scope the tool needs. A token can never do more than its scopes allow.
- **Expiry**: access tokens are short-lived. The token response includes `expires_in`, the lifetime in seconds. Each provider sets its own lifetimes; check its documentation.
- **Refresh tokens**: longer-lived tokens that get a new access token without asking the user again. Treat them like passwords and revoke them when the user disconnects or the agent is retired.
- **Storage**: keep client secrets in **Secret Manager**, read at run time by the agent's identity. Store user tokens encrypted, per user, where the model cannot read them. Keep all of them out of code, container images and logs.

## Tool authentication in ADK

In the Agent Development Kit (ADK), a tool declares an **auth scheme** (for example OAuth 2.0 with its authorization URL, token URL and scopes) and an **auth credential** (for example the client id and secret). Prebuilt toolsets, such as those built from an OpenAPI description, accept this configuration, and custom function tools can request credentials through their tool context. For a user's data the flow is interactive:

1. The tool finds no valid token for this user and asks for a credential. ADK pauses the run.
2. ADK sends a credential request event (a function call named `adk_request_credential`) to your client application.
3. The application sends the user to the consent page. The user signs in and approves the scopes.
4. The application returns the callback result, and ADK exchanges the code for tokens.
5. The tool retries with the token. The model sees only the tool's result, never the token.

Class names and parameters change between releases, so check the current ADK authentication documentation.

## Keep keys out of prompts

Never paste an API key, token or secret into a system instruction, a prompt, a few-shot example or session state the model reads. A model can repeat what it reads. Prompts and responses are often logged. An injected instruction can ask the agent to send the key somewhere else. Credentials belong in tool code, outside the model's context.

## Worked example

The reporting tool uses client credentials. `auth.example.com` and `api.example.com` stand in for your provider's token endpoint and API.

```bash
CLIENT_SECRET=$(gcloud secrets versions access latest \
  --secret=tickets-client-secret)

ACCESS_TOKEN=$(curl -s -X POST https://auth.example.com/oauth2/token \
  -u "octo-app:${CLIENT_SECRET}" \
  -d grant_type=client_credentials \
  -d scope=tickets.read | jq -r .access_token)

curl -s https://api.example.com/v1/tickets \
  -H "Authorization: Bearer ${ACCESS_TOKEN}"
```

The first command reads the secret at run time. The second requests a token with one narrow scope. The response is JSON with `access_token`, `token_type` (usually `Bearer`), `expires_in` and often `scope`, and `jq` keeps only the token. The third command sends the token in the `Authorization` header. When the token expires, the tool requests a new one.

## Try it

1. Open Cloud Shell in your lab project.
2. Inspect your own access token:
   ```bash
   curl -s "https://oauth2.googleapis.com/tokeninfo?access_token=$(gcloud auth print-access-token)"
   ```
   You should see JSON with a `scope` list and `expires_in`, the seconds left. Don't share this output.
3. Enable Secret Manager (check the current pricing page first):
   ```bash
   gcloud services enable secretmanager.googleapis.com
   ```
4. Store a fake client secret:
   ```bash
   printf 'not-a-real-secret' | gcloud secrets create tickets-client-secret --data-file=-
   ```
5. Read it back. The command prints `not-a-real-secret`:
   ```bash
   gcloud secrets versions access latest --secret=tickets-client-secret
   ```
6. Clean up:
   ```bash
   gcloud secrets delete tickets-client-secret --quiet
   ```

## Exam tips

- A user's data means the authorization code grant with consent. The agent's own resources mean client credentials, or on Google Cloud the agent's own identity through Application Default Credentials.
- Prefer narrow scopes and short-lived tokens. Options that grant broad or permanent access are usually wrong.
- Secrets live in Secret Manager and are read by the agent's identity. Any option that puts a key in a prompt, an instruction or code is wrong.
- In ADK, the tool requests the credential, the client app handles consent and ADK exchanges the code. The token stays out of the model's context.

## Key terms

- **Access token**: a short-lived credential sent with each API call.
- **Scope**: a named permission attached to a token.
- **Refresh token**: a longer-lived token used to get new access tokens.
- **Client credentials grant**: a token for the client acting as itself.
- **Authorization code grant**: a token for a client acting for a user who consents.
- **Auth scheme and auth credential**: how an ADK tool declares the way it authenticates.
