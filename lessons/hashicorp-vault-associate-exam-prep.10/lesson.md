# AppRole: role ID, secret ID and secure introduction

Your app, `octo-app`, runs on a plain Linux server. There is no Kubernetes service account and no cloud role to prove what it is. It still needs a Vault token at start-up. You could give it a long-lived token in a config file, but then anyone who reads the file has the token forever. AppRole solves this by splitting the login into two parts that travel separately.

## Two values, one login

An AppRole login needs two values:

- The **role ID** is like a username, or an employee number. It identifies the role. It is not a secret on its own, so it can be baked into the app's image or config.
- The **secret ID** is like a password, or a one-day visitor pass. It should be short-lived, ideally single-use, and treated as a secret.

Either one alone opens nothing. A thief who steals the image gets only the role ID. A thief who intercepts one secret ID still needs the role ID, and the secret ID may already be used up or expired.

## What a role defines

A role is created at `auth/approle/role/<name>`. It holds two kinds of settings.

**Token settings** (what the app gets after login):

| Parameter | Meaning |
|---|---|
| `token_policies` | Policies attached to the token |
| `token_ttl` | The token's starting time to live |
| `token_max_ttl` | The longest the token can live, renewals included |
| `token_bound_cidrs` | IP ranges allowed to use the token |

**Secret ID settings** (how the login credential behaves):

| Parameter | Meaning |
|---|---|
| `secret_id_ttl` | How long a secret ID stays valid |
| `secret_id_num_uses` | How many logins one secret ID allows (`0` means unlimited) |
| `secret_id_bound_cidrs` | IP ranges allowed to log in with a secret ID |

## The commands

Enable the method and create a role:

```bash
vault auth enable approle
vault write auth/approle/role/octo-app \
    token_policies=octo-app token_ttl=20m token_max_ttl=1h \
    secret_id_ttl=10m secret_id_num_uses=1
```

Read the role ID. It stays the same for the life of the role:

```bash
vault read auth/approle/role/octo-app/role-id
```

Generate a secret ID. The `-f` flag sends the write with no data. Each call returns a new `secret_id` and its `secret_id_accessor`:

```bash
vault write -f auth/approle/role/octo-app/secret-id
```

Log in with both:

```bash
vault write auth/approle/login role_id="$ROLE_ID" secret_id="$SECRET_ID"
```

The response holds a token with the role's policies and a `token_duration` of `20m`. With `secret_id_num_uses=1`, a second login with the same secret ID fails with an error saying the role ID or secret ID is invalid.

## Secure introduction

The hard part of any machine login is the first secret: how does the app get a credential safely? AppRole's answer is to send the two values through two different channels:

1. **The role ID travels with the deployment.** The CI pipeline or configuration tool writes it into the image or the config file.
2. **The secret ID arrives at run time from a trusted orchestrator.** A system that is already trusted by Vault, such as the deployment tool or a Vault Agent's host, gets a fresh secret ID just before the app starts and hands it over.
3. **The secret ID can be response-wrapped.** The orchestrator asks for it with `-wrap-ttl`, for example `vault write -wrap-ttl=60s -f auth/approle/role/octo-app/secret-id`. Vault returns only a single-use wrapping token. The app unwraps it with `vault unwrap` to get the real secret ID. If someone else unwrapped it first, the app's unwrap fails, and you know the handover was intercepted.

No single system sees both values for long, and the secret ID lives for minutes, not months.

## Pull and push

- **Pull mode**: Vault generates the secret ID, and a trusted client fetches it from the `secret-id` endpoint. This is the usual choice and the one shown above.
- **Push mode**: a client sets a secret ID value of its own choosing through the `custom-secret-id` endpoint. It is rarely needed; check the current documentation before using it.

## Vault Agent and AppRole

You don't have to write login code in the app. Vault Agent can use AppRole for **auto-auth**: it reads the role ID and secret ID from files (`role_id_file_path` and `secret_id_file_path` in its config), logs in, keeps the token renewed and writes it where the app can read it. You will see this when we look at Vault Agent.

## Try it

1. On the dev server, run `vault auth enable approle`.
2. Create a role: `vault write auth/approle/role/demo token_ttl=5m secret_id_num_uses=1`.
3. Save its role ID in a shell variable: `ROLE_ID=$(vault read -field=role_id auth/approle/role/demo/role-id)`.
4. Generate a secret ID: `SECRET_ID=$(vault write -f -field=secret_id auth/approle/role/demo/secret-id)`.
5. Log in with `vault write auth/approle/login role_id="$ROLE_ID" secret_id="$SECRET_ID"`. You get a token with a `token_duration` of `5m`. Run the same command again and read the error: the secret ID was single-use.
6. Clean up: `vault delete auth/approle/role/demo`. Keep the AppRole method enabled if you are about to do the AppRole lab; otherwise `vault auth disable approle`.

## Exam tips

- The **secret ID** is the value to protect. The role ID is not secret on its own, but both are needed to log in.
- `secret_id_num_uses=1` makes each secret ID single-use; `secret_id_ttl` makes it expire.
- Secure introduction: role ID with the deployment, secret ID at run time from a trusted orchestrator, ideally **response-wrapped**.
- AppRole is the usual answer for apps and automation that have **no platform identity**.
- Vault Agent can use AppRole for auto-auth.

## Key terms

- **AppRole**: an auth method for machines that logs in with a role ID and a secret ID.
- **Role ID**: the identifier of an AppRole role; like a username.
- **Secret ID**: the credential for an AppRole login; like a password, short-lived and often single-use.
- **Secure introduction**: delivering a workload its first credential safely.
- **Trusted orchestrator**: a system Vault already trusts that delivers secret IDs to apps.
- **Response wrapping**: returning a value inside a single-use wrapping token instead of in the clear.
