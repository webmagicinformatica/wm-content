# Webhooks from the internet: public URLs, HTTPS and protection

Your payment provider offers to call a URL every time a customer pays. You paste in the Webhook node's production URL, `http://localhost:5678/webhook/...`, and nothing ever arrives. `localhost` means "this computer", so for the payment provider it points at its own server, not yours. To receive webhooks from the internet, a self-hosted n8n needs a public address, HTTPS and protection on every webhook.

## Why localhost isn't enough

A **webhook** is a URL that another app calls when something happens: a payment, a new CRM lead, a chat message. The app sends an HTTP request to the URL, and n8n starts the workflow with the request's data. On n8n Cloud, your instance already has a public HTTPS address. On a self-hosted n8n running on your laptop, nothing outside your computer can reach it.

## A domain, HTTPS and a reverse proxy

The production setup has three parts:

1. **A domain name** pointing at your server, for example `n8n.example.com`.
2. **A reverse proxy**: a web server such as Caddy, Nginx or Traefik that sits in front of n8n, holds the HTTPS certificate, and passes requests on to n8n's port 5678. Only port 443 is open to the internet.
3. **Settings that tell n8n its public address**, so the URLs it shows match what the outside world uses.

With Caddy, which gets and renews certificates on its own, the whole proxy configuration can be two lines in a `Caddyfile`:

```text
n8n.example.com {
    reverse_proxy localhost:5678
}
```

n8n normally builds webhook URLs from its own host, port and protocol. Behind a proxy that gives the wrong answer, such as `http://localhost:5678/webhook/...`. Set these environment variables on the n8n container:

```yaml
N8N_WEBHOOK_URL: https://n8n.example.com/
N8N_PROXY_HOPS: 1
```

`N8N_WEBHOOK_URL` sets the base for both test and production webhook URLs. It replaces the older `WEBHOOK_URL`, which still works but is deprecated. `N8N_PROXY_HOPS: 1` tells n8n there is one proxy in front of it. The proxy must pass on the `X-Forwarded-For`, `X-Forwarded-Host` and `X-Forwarded-Proto` headers; Caddy does this by default. After a restart, the Webhook node shows `https://n8n.example.com/webhook/...`.

## Tunnels are for testing

A **tunnel**, for example a Cloudflare Tunnel, gives a computer without a public address a temporary public URL. It's handy for trying a webhook from your laptop. n8n's documentation says to use it for local development and testing only, not production: the URL may change, and your laptop isn't a server.

## Protecting a webhook

A public URL can be called by anyone who finds it. Protect each one:

- **Authentication on the Webhook node**: Basic auth (username and password), Header auth (a secret header such as `X-Api-Key` with a long random value) or JWT auth. A caller without the right details is rejected with an authorization error, and the workflow doesn't run.
- **A long, unguessable path.** The node fills in a random path by default; keep it random rather than `/orders`.
- **The sender's signature.** Many apps, payment providers in particular, sign each request with a shared secret. Check it as their guide describes before trusting the data.
- **IP(s) Allowlist**: an option that accepts calls only from addresses you list; others get a 403.
- Store the secret values in n8n credentials, never in the node fields.

## Responding to the caller

The **Respond** setting decides what the caller gets back:

| Option | Use it when |
|---|---|
| Immediately | The caller only needs to know you received it; the work continues afterwards |
| When Last Node Finishes | The caller waits for the result of the last node |
| Using 'Respond to Webhook' Node | You choose exactly what to send and when, including the status code |

Status codes tell the caller what happened: 200 for success, 400 for a bad request, 401 or 403 for failed authorization. Many apps retry when they get an error or no answer in time, so answer quickly and do slow AI work after the response.

## Limits and validation

n8n accepts webhook payloads up to 16 MB by default (`N8N_PAYLOAD_SIZE_MAX` changes it on a self-hosted instance). Never trust incoming data, even from an authenticated caller. Before the AI step, check required fields with an If node, cap the length of free text, and run it through your guardrails.

## Worked example

A payment app calls `https://n8n.example.com/webhook/7f3c...` after each payment. Caddy receives the HTTPS request and passes it to n8n. The Webhook node uses Header auth with a credential holding a long random value that you also entered in the payment app. A request without that header is rejected and never starts the workflow. A valid one is checked by an If node for an amount and an order number, then answered Immediately with 200, and the rest of the workflow updates the order.

## Try it

1. In 'AI sandbox', add a Webhook node with Respond set to Immediately and Authentication set to Header auth; create a credential named `Sandbox webhook header` with the name `X-Api-Key` and a long random value.
2. Click **Listen for test event** and call the test URL from a terminal: `curl -X POST "<test URL>" -H "X-Api-Key: <your value>" -d "name=test"`.
3. Call it again without the header and see the authorization error.
4. Clean up: delete the Webhook node and the `Sandbox webhook header` credential.

## Common mistakes

- Pasting a `localhost` URL into an outside app.
- Forgetting `N8N_WEBHOOK_URL`, so n8n shows URLs that point at the wrong address.
- Leaving a production webhook with no authentication.
- Running real customer traffic through a test tunnel.
- Sending raw incoming text straight to a model without checks.

## Key terms

- **Webhook**: a URL another app calls to start your workflow.
- **Reverse proxy**: a web server in front of n8n that handles HTTPS.
- **`N8N_WEBHOOK_URL`**: tells n8n its public base URL behind a proxy.
- **Tunnel**: a temporary public URL for a computer without one, for testing.
- **Header auth**: a secret header that a caller must send.
- **Status code**: the number in a response that says what happened, such as 200 or 401.
