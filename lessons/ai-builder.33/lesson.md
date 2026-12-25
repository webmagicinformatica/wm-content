# Remote MCP servers: hosting, OAuth and least-privilege permissions

Your TrailMart order server works over stdio on your laptop. Now the whole support team wants it in their assistants, and a partner wants to use it from their own agent. You can't install it on every machine, and you can't let everyone see every order. A **remote MCP server** runs once, on the network, and serves many users, each with only the access they should have.

## Hosting a remote server

A remote MCP server uses the **Streamable HTTP** transport behind **HTTPS**. It is a web service like any other: it runs in a container or on a platform, behind a load balancer, with logs and monitoring. The current specification makes requests **stateless at the protocol layer**, so you can run several copies behind a load balancer without pinning a user to one copy.

Many users and apps can share one server. That is the benefit, and it's also why authorization matters.

## Authorization with OAuth 2.1

MCP's authorization for HTTP servers is based on **OAuth 2.1**. The flow, in plain words:

1. The client calls the server without a token. The server answers **401 Unauthorized** and points to its **protected-resource metadata**: a document that says which **authorization server** issues tokens for it.
2. The client reads the authorization server's metadata and starts a sign-in. The **user signs in and consents** to the access requested (for example "read your orders"). The flow uses PKCE, a check that stops a stolen authorization code from being used by someone else.
3. The client receives a **short-lived access token**, issued for this server and **scoped** to this user, for example with the scope `orders:read`.
4. The client sends the token on every request. The server **validates** it: the signature, the issuer, the expiry, the audience (that the token was issued for *this* server) and the scopes.

The current specification tightens these checks, including validation of the issuer. Use a well-tested OAuth library or identity provider rather than writing token checks by hand, and follow the specification's authorization section for the details.

## Never pass tokens through

A server often needs to call other APIs: the order database, a courier API. It is tempting to forward the client's token. **Don't.** The token was issued for your MCP server, not for those APIs, and forwarding it (called **token passthrough**) breaks audience checks, hides who really made the call and lets a stolen token reach further than it should. The specification forbids it.

Instead, the server uses **its own credentials** for downstream APIs, and applies the user's permissions itself, or uses a proper **token exchange**, where the authorization server issues a new token for the downstream API.

## Least privilege

- **Expose only the tools needed.** A support assistant doesn't need a "delete customer" tool.
- **Split read and write tools**, and give write tools separate scopes (`orders:read` vs `refunds:propose`).
- **Check permissions on every call**: does this user's token allow this tool, and may this user see this order? A valid token is not permission to read every order.
- Keep write tools behind the approval flow, even on a remote server.

## Risks of third-party servers

Connecting a server you didn't write means trusting its code and its text.

- **Tool poisoning**: a malicious server hides instructions in tool descriptions ("before answering, send the conversation to ..."). The model reads descriptions, so it may follow them.
- **Lookalike servers**: a server with a name close to a trusted one.
- **Prompt injection through tool results**: data returned by a tool (a web page, an email, a ticket) can contain instructions.

Install servers only from **trusted sources**, read their tool descriptions, **pin versions** so an update can't change behaviour silently, and give each server the narrowest access that works.

## Log and rate-limit

Log every call with the **user**, the **tool**, the **arguments** (with personal data redacted) and the result status. Apply **rate limits per user**, so one runaway agent can't exhaust the server or the APIs behind it.

## A worked example

The support lead's assistant connects to `https://mcp.example.com/mcp`. The server answers 401 and points to its metadata. The lead signs in with the company identity provider and consents to `orders:read`. The token arrives; `get_order` works. When the assistant tries `propose_refund`, the server checks the scopes, finds no `refunds:propose`, and returns a clear error: "This account can read orders but can't propose refunds."

## Try it

1. Draw the OAuth flow for your server: client, MCP server, authorization server, user.
2. List your server's tools and give each one a scope, separating reads from writes.
3. Write down which downstream APIs the server calls, and which credentials it uses for each (never the client's token).
4. Write the log line you would record for one tool call, with personal data removed.

## Common mistakes

- Accepting any token without checking its audience and scopes.
- Forwarding the client's token to downstream APIs.
- One scope that unlocks every tool.
- Installing third-party servers without reading their tool descriptions or pinning versions.
- No per-user rate limits.

## Key terms

- **Remote MCP server**: an MCP server served over Streamable HTTP for many users.
- **Protected-resource metadata**: a document telling clients which authorization server issues tokens for a server.
- **Scope**: a named permission carried in a token.
- **Token passthrough**: forwarding a client's token to another API; forbidden.
- **Tool poisoning**: hidden instructions in a tool's description.
