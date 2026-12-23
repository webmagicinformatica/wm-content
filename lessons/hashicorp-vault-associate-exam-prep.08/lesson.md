# Why auth methods exist: from a login to a token

Think about who needs secrets from Vault on a normal working day. A developer opens a terminal. A CI pipeline starts a deploy. A pod in Kubernetes starts and needs its database password. Before Vault answers any of them, each one has to prove who or what it is. Vault doesn't keep one big list of users for all of them. It uses **auth methods**, and every one of them ends in the same place: a token.

## What an auth method does

An auth method is the part of Vault that checks a client's identity against a trusted source and then decides which policies that client gets. The trusted source depends on the method:

| Auth method | What it checks |
|---|---|
| userpass | A username and password stored in Vault |
| LDAP | Your directory server, for example Active Directory |
| OIDC | An identity provider that supports OpenID Connect |
| AWS, Azure, Google Cloud | The cloud platform's identity for a machine or role |
| Kubernetes | A Kubernetes service account token |

Every auth method does two jobs:

1. **Verify.** Is the password right? Is the cloud identity genuine? Is the service account token valid?
2. **Map.** Based on the user, the role or the group, choose the policies the client should get.

## Every login ends in a token

Whatever the method, a successful login returns the same thing: a Vault **token**. The token carries the policies the auth method chose, a time to live (TTL) and a few other properties. From then on, the client sends the token with every request, in the `X-Vault-Token` header for the API, or through the token the CLI stored after `vault login`.

Vault checks the token's policies on each request. It doesn't go back to the LDAP server or the cloud provider every time the client reads a secret. That is why HashiCorp calls tokens the core method of authentication in Vault. Auth methods are the front doors; the token is what you carry once you are inside.

## The token auth method is always there

One auth method is special. The **token** auth method is mounted at `auth/token/`. It is the method you use when you already have a token, and it is also where tokens are created, looked up, renewed and revoked. It is enabled when Vault starts, and it cannot be disabled. If you run `vault auth disable token`, Vault refuses and returns an error.

## Auth methods are mounted at paths

Like secrets engines, auth methods are mounted at paths, always under `auth/`. Enable userpass with no options and it is mounted at `auth/userpass/`. Add `-path` and you can mount the same type again somewhere else:

```bash
vault auth enable userpass
vault auth enable -path=staff userpass
```

Now there are two separate userpass mounts, `auth/userpass/` and `auth/staff/`, and each has its own users. A login names the path: the API call goes to `auth/staff/login/<username>`, and the CLI takes `-path`:

```bash
vault login -method=userpass -path=staff username=asha
```

Why mount one type twice? Some common reasons:

- contractors get their own userpass mount with shorter token TTLs;
- two LDAP directories, or two Kubernetes clusters, each need their own configuration;
- a team wants to test a new configuration without touching the mount everyone uses.

## Listing auth methods and their accessors

`vault auth list` shows every enabled auth method. Trimmed, the output looks like this (your accessor values will be different):

```text
Path         Type        Accessor                  Description
----         ----        --------                  -----------
staff/       userpass    auth_userpass_1a2b3c4d    n/a
token/       token       auth_token_5e6f7a8b       token based credentials
userpass/    userpass    auth_userpass_9c0d1e2f    n/a
```

Each mount has an **accessor**, a unique ID such as `auth_userpass_9c0d1e2f`. The path is where clients send logins; the accessor is how other parts of Vault refer to the mount. You will meet it in two places:

- **Identity.** An entity alias links an account on one mount to an entity, and it names the mount by its accessor (`mount_accessor`).
- **Templated policies.** A policy path such as `secret/data/home/{{identity.entity.aliases.auth_userpass_9c0d1e2f.name}}/*` puts the user's login name from that mount into the path.

Add `-detailed` to `vault auth list` to see more columns, such as each mount's default and maximum TTL.

## A worked example

On a dev server, an admin enables userpass and creates a user:

```bash
vault auth enable userpass
vault write auth/userpass/users/asha password=training123 token_policies=default
vault login -method=userpass username=asha
```

`vault login` asks for the password and prints a table. The fields that matter here are `token` (a value starting with `hvs.`, the prefix of a service token), `token_policies` with `["default"]` and `token_duration`. On a dev server with no tuning, the duration is `768h`, Vault's default of 32 days. The password is never sent again; from now on, the CLI sends the token.

## Try it

1. Start the dev server from the earlier lab, then set `VAULT_ADDR=http://127.0.0.1:8200` and `VAULT_TOKEN=root`.
2. Run `vault auth list`. On a fresh dev server you see only `token/`.
3. Run `vault auth enable -path=staff userpass`, then `vault auth list` again. Note the accessor of `staff/`.
4. Run `vault auth disable token` and read the error: the token auth method cannot be disabled.
5. Clean up: `vault auth disable staff`.

## Exam tips

- Every successful login, whatever the auth method, returns a **token**. Later requests carry the token, not the original password or identity.
- The **token auth method** is always enabled at `auth/token/` and **cannot be disabled**.
- Auth methods are mounted under `auth/`. The same type can be enabled several times with `-path`, and logins must name that path.
- `vault auth list` lists auth methods; `vault secrets list` lists secrets engines. Don't mix them up in a question.
- A mount's **accessor** is what entity aliases (`mount_accessor`) and templated policies use.

## Key terms

- **Auth method**: a Vault component that verifies a client against a trusted source and maps it to policies.
- **Token**: the credential Vault returns after a login; it carries policies and a TTL.
- **Token auth method**: the built-in method at `auth/token/` that creates and manages tokens; it cannot be disabled.
- **Mount path**: where an auth method is enabled, such as `auth/userpass/` or `auth/staff/`.
- **Accessor (of a mount)**: a unique ID for an auth method mount, used by identity and templated policies.
