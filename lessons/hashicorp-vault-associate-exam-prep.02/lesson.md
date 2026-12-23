# What Vault does: secrets, identity-based access and the request path

A database password sits in a config file. A copy lives in a CI variable, and another was pasted into a chat months ago. Who has read it since? Nobody knows, and nobody can say when it will stop working, because it never expires. HashiCorp Vault exists to fix this.

## The problem: secret sprawl

**Secret sprawl** is what happens when passwords, API keys and certificates spread across many places:

- source code and config files
- CI/CD variables and build logs
- chat messages, tickets and wikis
- laptops and shared drives

Each copy is a risk. Sprawled secrets usually have **no expiry**, so a leaked one keeps working. There is **no record** of who read them, so you cannot tell whether a leak happened. And rotating one means finding every copy.

## Vault's model: identity-based access

Vault keeps secrets in one place and controls access by **identity**. A useful picture is a hotel front desk. You prove who you are once, you get a key card that opens only your floors for a limited time, and every door logs the card.

In Vault terms:

1. Every client **authenticates** through an **auth method** (a password, a cloud identity, a Kubernetes service account and so on).
2. Vault gives the client a **token**. Policies are attached to the token.
3. Every request carries the token, and Vault **checks the policies** before doing anything. Vault denies by default: if no policy allows the path, the answer is "permission denied".
4. Allowed requests are **routed** to the right component, usually a secrets engine.
5. When an **audit device** is enabled, Vault logs the request and the response. If audit devices are enabled and Vault cannot write to any of them, it refuses the request.

## The parts of Vault

| Part | What it does |
|---|---|
| Auth methods | Verify a client against a trusted source and return a token |
| Tokens | Carry the client's identity and policies on every request |
| Policies | Say which paths a token may use, and how |
| Secrets engines | Store, generate or encrypt data |
| Audit devices | Record every request and response |
| Storage backend | Holds Vault's data, encrypted, behind the barrier |

Secrets engines come in three broad kinds:

- **Static secrets**: you store a value and read it back, for example the key/value (KV) engine.
- **Dynamic secrets**: Vault creates a credential on demand, with a lease, for example a short-lived database user.
- **Encryption as a service**: the transit engine encrypts and decrypts data for apps without storing it.

Underneath everything is the **storage backend**. Vault encrypts all data before it reaches storage, so the storage itself is not trusted. This boundary is called the **barrier**.

## Everything is a path

Vault is organised like a file system of paths. Every component is mounted at one:

| Path | What lives there |
|---|---|
| `sys/` | The system backend: mounts, policies, seal status, health |
| `auth/` | Auth methods, such as `auth/token/` and `auth/userpass/` |
| `secret/` | A KV version 2 engine, mounted by default on a **dev server** only |
| `cubbyhole/` | Private storage for each token; no other token can read it |
| `identity/` | Entities and groups that link logins to one person or workload |

The CLI, the web UI and any SDK are all clients of the same **HTTP API** under `/v1/`. A command such as `vault kv get` becomes an HTTP request to a path. That is why policies are written in terms of paths.

## Editions

| Edition | Who runs it |
|---|---|
| Vault Community Edition | You; free, formerly called open source |
| Vault Enterprise | You; paid, with extra features |
| HCP Vault Dedicated | HashiCorp, on the HashiCorp Cloud Platform |

Features such as namespaces, replication, performance standbys, Sentinel policies, HSM auto-unseal and seal wrapping need Vault Enterprise (or HCP Vault Dedicated, where HashiCorp offers them). Each one is marked as Enterprise when it appears.

## A worked example: one request

On a **dev server** you can trace a request end to end:

```bash
vault server -dev
```

The dev server starts with in-memory storage, already initialised and unsealed, and prints a root token. In a second terminal:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
vault kv put -mount=secret octo-app/hello greeting=namaste
vault kv get -mount=secret octo-app/hello
```

The CLI sends each command as an HTTP call with your token. Vault looks up the token (here the root token, which passes every policy check), routes `secret/` to the KV engine, and the engine writes the value through the barrier into memory. The read takes the same path back.

A dev server is for learning only. It keeps everything in memory, so a restart loses all data. It runs without TLS and hands out a root token. Never use one in production.

## Try it

1. Start a dev server with `vault server -dev` (or with Docker, as in the dev server lab).
2. In another terminal, set `VAULT_ADDR` and the root token the server printed.
3. Run `vault secrets list` and find `cubbyhole/`, `identity/`, `secret/` and `sys/`.
4. Write and read the `octo-app/hello` secret as above.
5. Stop the server with Ctrl+C. Everything you wrote is gone, which is expected.

## Exam tips

- Almost every request needs a token, and an auth method is how a client gets one. Tokens carry the policies.
- Vault denies by default. A valid token without a matching policy gets "permission denied".
- `secret/` is mounted automatically only on a dev server. `sys/`, `cubbyhole/` and `identity/` are always there.
- The dev server is in memory, unsealed and has a root token: a question that mentions it for production is pointing at a wrong answer.
- Know which features need Vault Enterprise.

## Key terms

- **Secret sprawl**: copies of secrets spread across code, config, CI and chat with no expiry or record.
- **Auth method**: the component that verifies a client and returns a token.
- **Token**: the credential a client sends with every request; it carries policies.
- **Policy**: rules that allow actions on paths.
- **Secrets engine**: a component mounted at a path that stores, generates or encrypts data.
- **Audit device**: a component that logs every request and response.
- **Barrier**: the encryption boundary between Vault and its storage backend.
