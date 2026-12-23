# Vault Agent: auto-auth, token sinks and caching

Your app needs a database password from Vault. Before it can read anything, it has to log in, keep its token alive, and log in again when the token can no longer be renewed. Writing that code into every app, in every language your teams use, is slow and easy to get wrong. Vault Agent does this work next to the app, so the app itself needs no Vault login code.

## What Vault Agent is

Vault Agent is a **client daemon**: a small program that runs in the background next to your application, on the same virtual machine or as a sidecar container in the same pod. It is not a separate download. It is the same `vault` binary you already use, started in agent mode with a configuration file:

```bash
vault agent -config=agent.hcl
```

The agent has a few jobs:

- **Auto-auth**: it logs in to Vault on behalf of the app and keeps the token valid.
- **Sinks**: it writes the token to a place the app can read, usually a file.
- **Templates**: it fetches secrets and renders them into files (covered with templates and process supervisor mode).
- **Caching**: it can cache the tokens and leased secrets it obtains.

## How auto-auth works

Auto-auth uses an ordinary Vault auth method. You pick the one that suits the platform the app runs on:

| Where the app runs | Typical method |
|---|---|
| A virtual machine or a CI runner | AppRole |
| A Kubernetes pod | Kubernetes |
| AWS, Azure or Google Cloud | `aws`, `azure` or `gcp` |
| A platform that issues signed tokens | JWT |

Other methods, such as TLS certificates, are supported too; check the current documentation for the full list.

The flow is always the same:

1. When the agent starts, it reads its credentials (for AppRole, a role ID and a secret ID from files) and logs in.
2. Vault returns a token carrying the policies attached to the role.
3. The agent writes the token to every configured sink.
4. While it runs, the agent renews the token before its TTL runs out.
5. When the token can no longer be renewed, for example because it reached its max TTL, the agent logs in again and writes the new token to the sinks.

No token can be renewed past its max TTL, so a fresh login is the only way to continue. That is why the agent must be able to read valid login credentials again later.

## Sinks

A **sink** is where the agent writes the token. The usual sink is a file with tight permissions that only the app's user can read. A sink can also protect the token:

- `wrap_ttl` makes the agent write a **response-wrapped** token. The app unwraps it once to get the real token.
- `dh_type` and `dh_path` make the agent **encrypt** the token with a key derived through a Diffie-Hellman exchange with the app's public key, so only the app can decrypt it.
- You can configure **several sinks** if more than one process needs the token.

An agent that only renders templates still needs auto-auth, but it can run with no sink at all, because the templates use the token directly.

## A minimal configuration

```hcl
vault {
  address = "http://127.0.0.1:8200"
}

auto_auth {
  method "approle" {
    mount_path = "auth/approle"
    config = {
      role_id_file_path                   = "/etc/octo-app/role-id"
      secret_id_file_path                 = "/etc/octo-app/secret-id"
      remove_secret_id_file_after_reading = false
    }
  }

  sink "file" {
    config = {
      path = "/etc/octo-app/token"
    }
  }
}
```

- The `vault` block gives the address of the Vault server.
- The `method "approle"` block gives the mount path and the files that hold the role ID and the secret ID.
- By default the agent **deletes the secret ID file** after reading it, so the secret ID cannot be read twice. `remove_secret_id_file_after_reading = false` keeps it, which is convenient in a lab.
- The file sink writes the token to the path you give.

## Caching and Vault Proxy

With a `cache` block and a `listener`, Vault Agent can cache the tokens and leased secrets it obtains, so repeated requests don't all reach Vault. The other role the agent used to play, an **API proxy** that forwards an app's Vault API calls and adds the auto-auth token, has moved to **Vault Proxy**. Vault Proxy is a separate mode of the same binary, started with `vault proxy -config=proxy.hcl`, and it also supports auto-auth. Check the current documentation for which caching features each mode supports in your version.

| | Vault Agent | Vault Proxy |
|---|---|---|
| Logs in for you | Yes, auto-auth | Yes, auto-auth |
| Main output | Token sinks and rendered files | Forwarded API calls |
| Best for | Apps that read files or environment variables | Apps that already call the Vault API |

## Why it matters

- The app needs **no Vault login code**. It reads a file.
- Tokens and secrets **stay current** without app restarts or human help.
- Login credentials stay in one place, managed by the platform team.

## Try it

1. On your dev server, with an AppRole role that has a policy attached, save the role ID and a fresh secret ID to two files.
2. Write the configuration above into `agent.hcl`, with the file paths changed to your own folder.
3. In a second terminal, run `vault agent -config=agent.hcl` and watch the log say that authentication succeeded and the token was written.
4. Run `VAULT_TOKEN=$(cat <your sink file>) vault token lookup` and check the `policies` field.
5. Stop the agent with Ctrl+C, then delete the role ID, secret ID and token files.

## Exam tips

- Vault Agent is the `vault` binary in agent mode (`vault agent -config=...`), running next to the app.
- Auto-auth logs in, renews the token, and logs in again when the token can't be renewed.
- A sink is where the token is written, usually a file; it can be response-wrapped (`wrap_ttl`) or encrypted.
- For AppRole, the agent deletes the secret ID file after reading it unless `remove_secret_id_file_after_reading = false`.
- For proxying an app's API calls, the current answer is Vault Proxy, not Vault Agent.

## Key terms

- **Vault Agent**: the `vault` binary running as a client daemon next to an app.
- **Auto-auth**: the agent's automatic login and token renewal.
- **Sink**: the place the agent writes the token, usually a file.
- **Vault Proxy**: a separate mode of the binary that forwards API calls with an auto-auth token.
