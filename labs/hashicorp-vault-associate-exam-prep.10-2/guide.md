# Lab: Run an app under Vault Agent's process supervisor, then use the agent as an API proxy

**Goal:** run octo-app as a child process of Vault Agent so that it gets its database password as an environment variable and is restarted when the password changes (process supervisor mode). Then run the agent as a local API proxy with caching, so an app can call Vault without holding a token. You also see why the two modes don't mix in one agent.

**Where and cost:** your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with the Vault dev server `vault-lab` in Docker, the `vault` CLI, `curl` and `jq`. About 20 minutes. No cloud account and no cost.

## Before you start

- The dev server `vault-lab` is running. If you removed it, start it again with the `docker run` command from the lab "Start a Vault dev server in Docker and talk to it three ways". The lab "Run Vault Agent with AppRole auto-auth and a template" introduces Vault Agent; nothing from it is needed here.
- In your first terminal:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
mkdir -p ~/vault-lab/supervisor && cd ~/vault-lab/supervisor
```

- This lab logs the agent in with a token file (the `token_file` auto-auth method) to keep the set-up short; the AppRole method from the previous lab works the same way.

## 1. A secret, a policy and a token for the app

1. Write the password (a lab-only value), a read-only policy, and a token with that policy into a file:

```bash
vault kv put -mount=secret octo-app/db password=first-lab-pass
vault policy write octo-supervised - <<'EOF'
path "secret/data/octo-app/db" {
  capabilities = ["read"]
}
EOF
vault token create -policy=octo-supervised -ttl=2h -field=token > app-token
chmod 600 app-token
```

`kv put` prints `version 1` (or a higher number if the path existed); the policy prints `Success!`. `app-token` holds one token starting with `hvs.`.

## 2. Process supervisor mode

2. Write the agent configuration. `env_template` renders a secret into an environment variable instead of a file, and `exec` starts the app with it. The `sh -c` command stands in for octo-app: it prints the password it got, then keeps running:

```bash
cat > supervisor.hcl <<EOF
vault {
  address = "http://127.0.0.1:8200"
}
auto_auth {
  method "token_file" {
    config = {
      token_file_path = "$HOME/vault-lab/supervisor/app-token"
    }
  }
}
template_config {
  static_secret_render_interval = "10s"
}
env_template "DB_PASSWORD" {
  contents             = "{{ with secret \"secret/data/octo-app/db\" }}{{ .Data.data.password }}{{ end }}"
  error_on_missing_key = true
}
exec {
  command                   = ["sh", "-c", "echo \"app started, DB_PASSWORD=\$DB_PASSWORD\"; while true; do sleep 5; done"]
  restart_on_secret_changes = "always"
  restart_stop_signal       = "SIGTERM"
}
EOF
grep -E 'token_file_path|command' supervisor.hcl
```

The path shows your home folder in full, and the command still contains `$DB_PASSWORD` (escaped, so the shell didn't replace it while writing the file).

3. Open a **second terminal** and start the agent there. It needs no `VAULT_TOKEN`:

```bash
cd ~/vault-lab/supervisor && vault agent -config=supervisor.hcl
```

After the start-up lines you see `(child) spawning: sh -c ...` and then the app's own output: `app started, DB_PASSWORD=first-lab-pass`. The password never touched the disk: the agent put it only in the child process's environment.

4. In the first terminal, change the password:

```bash
vault kv put -mount=secret octo-app/db password=second-lab-pass
```

Within about 10 seconds, the second terminal shows `stopping process`, `(child) stopping process`, a new `(child) spawning` line, and `app started, DB_PASSWORD=second-lab-pass`. The agent sent `SIGTERM` to the old process and started a new one with the new value. That is what "process supervisor" means: apps that read their configuration only at start-up still pick up rotated secrets.

5. Stop the agent with **Ctrl+C** in the second terminal. The log says it stops the child process and that the exec server stopped: the app doesn't outlive its supervisor.

## 3. The agent as an API proxy

6. Try adding a proxy to the supervisor configuration, as you might want to:

```bash
cat supervisor.hcl > mixed.hcl
cat >> mixed.hcl <<'EOF'
api_proxy {
  use_auto_auth_token = true
}
listener "tcp" {
  address     = "127.0.0.1:8100"
  tls_disable = true
}
EOF
vault agent -config=mixed.hcl
```

The agent refuses to start: `'api_proxy' cannot be specified with 'env_template' entries`. Process supervisor mode is a mode of its own; run a second agent if you also need a proxy.

7. Write a proxy-only configuration:

```bash
cat > proxy.hcl <<EOF
vault {
  address = "http://127.0.0.1:8200"
}
auto_auth {
  method "token_file" {
    config = {
      token_file_path = "$HOME/vault-lab/supervisor/app-token"
    }
  }
}
api_proxy {
  use_auto_auth_token = true
}
cache {}
listener "tcp" {
  address     = "127.0.0.1:8100"
  tls_disable = true
}
EOF
```

`listener` opens a local port for apps; `use_auto_auth_token = true` adds the agent's own token to requests that come without one; `cache {}` turns on caching of tokens and leases the agent obtains through the proxy. Since Vault 1.14 the separate `vault proxy` command does the same job and is HashiCorp's recommended way to run an API proxy; the agent's `api_proxy` still works. A process-supervisor agent also can't have file `template` stanzas.

8. Start it in the second terminal:

```bash
vault agent -config=proxy.hcl
```

The log ends with the listener starting on `127.0.0.1:8100`.

9. In the first terminal, call Vault through the agent with no token at all:

```bash
curl -s http://127.0.0.1:8100/v1/secret/data/octo-app/db | jq -r .data.data.password
curl -s http://127.0.0.1:8100/v1/secret/data/octo-app/other | jq -c .errors
curl -s -X PUT -d '{"data":{"password":"hacked"}}' http://127.0.0.1:8100/v1/secret/data/octo-app/db | jq -c .errors
```

The first prints `second-lab-pass`. The other two print `permission denied`: the proxy adds a token, but only the token's policy decides what is allowed. An app on the same computer now needs only the agent's address, not a Vault token, which is why the listener must stay on `127.0.0.1` (or a socket only the app can reach).

10. Stop the agent with **Ctrl+C**.

## Check your work

- The app printed `DB_PASSWORD=first-lab-pass`, then restarted by itself with `second-lab-pass`.
- The mixed configuration was refused, and `curl` through port 8100 read the password with no token but couldn't write it.

## Clean up

Make sure both agents are stopped, then remove the folder (it holds a token), the token, the policy and the secret:

```bash
vault token revoke "$(cat ~/vault-lab/supervisor/app-token)"
cd ~ && rm -rf ~/vault-lab/supervisor
vault policy delete octo-supervised
vault kv metadata delete -mount=secret octo-app/db
```

These labs end here. When you have finished with them, remove the dev server and the network:

```bash
docker rm -f vault-lab
docker network rm vault-net
```

The dev server keeps everything in memory, so this deletes all the lab data.

## Troubleshooting

- **`error authenticating` or `permission denied` in the agent log at start-up.** The token in `app-token` expired or was revoked, or the dev server restarted. Run the `vault token create` line from step 1 again.
- **The app shows `DB_PASSWORD=` with nothing after it.** Check the secret exists with `vault kv get -mount=secret octo-app/db`. With `error_on_missing_key = true` a missing field stops the agent with an error instead.
- **`bind: address already in use` on 8100.** Another agent still runs. Stop it with **Ctrl+C** in its terminal, or change the port in `proxy.hcl` and the `curl` commands.
