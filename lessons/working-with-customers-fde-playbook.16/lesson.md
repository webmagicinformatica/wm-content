# Authenticating to customer systems: API keys, OAuth 2.0 and service accounts

Anil Desai, Saffron Freight's IT platform manager, asks: how will your assistant log in to TrackOne, and what will it be allowed to see? Your answer decides whether the integration is safe, and whether the security review signs it off. This page covers the three common options and the rules that apply to all of them.

## API keys

An API key is one secret string the integration sends with every request.

- **Simple**: easy to issue and use.
- **Long-lived**: often valid until someone revokes it.
- **Often too powerful**: one key may open every record.

If a system only offers keys, ask for the narrowest scope it supports, store the key in a secret manager, and agree a rotation date and an owner.

## OAuth 2.0

OAuth 2.0 is the standard way to get **short-lived access tokens** limited by **scopes** (named permissions such as `shipments.read`).

### Client credentials: system to system

1. The integration has a client id and a client secret (or a certificate), registered with the customer's authorization server.
2. It sends them to the token endpoint and asks for the scopes it needs.
3. It receives a short-lived access token, valid only for the granted scopes.
4. It calls the API with `Authorization: Bearer <token>`, and asks for a new token when it expires.

```bash
curl -s -X POST https://auth.example.com/oauth2/token \
  -u "$CLIENT_ID:$CLIENT_SECRET" \
  -d grant_type=client_credentials \
  -d scope=shipments.read
```

A typical response:

```json
{"access_token": "eyJ...", "token_type": "Bearer", "expires_in": 3600, "scope": "shipments.read"}
```

The environment variables keep the secret out of your shell history, but curl still receives it on its own command line, where other users of the same machine can see it in the process list. Beyond a quick test, put the credentials in a config file that only you can read and pass it with `curl -K`, or use the SDK's secret-manager integration.

`expires_in` is the lifetime in seconds, set by the server. Check the granted `scope`: it can be narrower than what you asked for. TrackOne at Saffron uses exactly this flow.

### Authorization code: acting for a user

When your app acts **for a signed-in user**, use the authorization code flow with PKCE (Proof Key for Code Exchange, an extra check that the app redeeming the code is the one that started the sign-in). The user signs in at the authorization server and agrees; your app receives a code and exchanges it for tokens. The token is limited by both the scopes and **that user's own permissions**.

| | Client credentials | Authorization code (with PKCE) |
|---|---|---|
| Who it acts as | The integration itself | A signed-in user |
| User involved | No | Yes: signs in and consents |
| Access | What the scopes allow | Scopes and what the user may see |
| Typical use | Back-end sync, status lookups | Assistant reading data on a user's behalf |

## Service accounts and workload identity

When your code runs inside the customer's cloud, use a **service account** (a non-human identity) and, where the platform supports it, **workload identity**: the platform gives your running code short-lived credentials automatically, so there is no stored secret to leak. Never run an integration under a person's own account; it breaks when they leave and blurs the audit trail.

## Comparing the three

| Credential | Lifetime | Scope | Acts as |
|---|---|---|---|
| API key | Long, until revoked | Often broad | The integration |
| OAuth client credentials token | Short (minutes to hours) | Granted scopes | The integration |
| Service account with workload identity | Short, issued by the platform | Roles assigned to it | A named non-human identity |

## Least privilege

- **Read-only** wherever possible. The Saffron pilot only reads TrackOne.
- **Only the objects the pilot needs**: shipment status, not invoices or customer profiles.
- **Separate credentials per environment**, so a leaked test secret cannot reach production.

## Storing and ending credentials

- Keep secrets in a secret manager the customer approves: never in code, chat, email or tickets.
- Agree rotation (who, how often) and revocation at the end of the pilot, and record both in the handover pack.

## Acting for a user

When an AI assistant reads data on a user's behalf, it must see only what that user may see. If the assistant used a powerful service credential to fetch any ticket, an agent could ask about a ticket she is not allowed to open, and the assistant would leak it. Pass the user's identity through (authorization code flow, or the system's own permission checks) for anything user-specific.

## Try it

1. Find the developer documentation of an API you use and look for its OAuth 2.0 section.
2. Note which flows it supports, the token endpoint, and the scopes it defines.
3. Pick the narrowest scope that would let an integration read one kind of record.
4. If you created a test client or key while exploring, delete it.

## Common mistakes

- Using one admin API key for everything, with no rotation date.
- Running the integration under an engineer's personal account.
- The same credentials in test and production.
- Pasting a secret into chat "just for a minute".
- Letting an assistant read with a service credential when it acts for a user.

## Key terms

- **Scope**: a named permission an access token carries.
- **Access token**: a short-lived credential sent with API calls.
- **Client credentials flow**: OAuth 2.0 flow for system-to-system access.
- **Authorization code flow with PKCE**: OAuth 2.0 flow for acting on behalf of a signed-in user.
- **Workload identity**: platform-issued, short-lived credentials for running code, with no stored secret.
