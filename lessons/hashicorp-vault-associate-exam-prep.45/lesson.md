# Vault Agent templates and process supervisor mode

Your app was written years ago. It reads its settings from a file called `config.env` and knows nothing about Vault. You still want its database user and API address to come from Vault, and to change when the secret changes. Vault Agent templates do exactly that: the agent fetches the secret and writes the file, and the app keeps reading a file as it always has.

## The `template` stanza

A `template` block in the agent configuration has three main parts:

- **`source`**: the path to a template file, **or** `contents`: the template written inline in the configuration.
- **`destination`**: the file the agent writes, the rendered output.
- Optional settings such as `perms` (file permissions for the output) and an `exec` block with a command to run after rendering, for example to reload a web server. Older configurations use a `command` field for this; check the current documentation for your version.

Templates use **Consul Template** syntax, the same language used by the Consul Template tool. The template uses the agent's auto-auth token, so the agent must have auto-auth configured.

## Reading a KV v2 secret

```hcl
template_config {
  static_secret_render_interval = "1m"
}

template {
  destination = "/etc/octo-app/config.env"
  contents    = <<EOT
{{ with secret "octo/data/app/config" }}
DB_USER={{ .Data.data.db_user }}
API_URL={{ .Data.data.api_url }}
{{ end }}
EOT
}
```

Two details catch people out:

1. The path is the **API path**, so a KV v2 secret needs `data/` in it: `octo/data/app/config`, not `octo/app/config`.
2. In a KV v2 response the fields sit under **`.Data.data`**. The outer `.Data` also holds `metadata`, such as the version number. For a KV v1 secret, the fields are directly under `.Data`.

`{{ with secret ... }}` reads the secret once and makes it the current value until `{{ end }}`, so each field is a short reference.

## When the agent re-renders

The agent keeps the output file current without being restarted:

- **Leased secrets** (dynamic database credentials, for example): the agent renews the lease. When the lease can no longer be renewed, it fetches new credentials and re-renders the file.
- **Static secrets** with no lease, such as KV: the agent reads them again on a fixed interval, `static_secret_render_interval` in the `template_config` block, and re-renders when the value has changed. The default interval is five minutes.
- After a render, the agent can **run a command**, for example to signal the app to reload its configuration.

If the app only reads its config at startup, rendering a new file is not enough: something has to restart or reload the app. That is the problem process supervisor mode solves.

## Process supervisor mode

Many apps expect their settings as **environment variables**, not files. In process supervisor mode, the agent starts the app itself as a child process:

```hcl
exec {
  command                   = ["./octo-app"]
  restart_on_secret_changes = "always"
}

env_template "DB_USER" {
  contents = "{{ with secret \"octo/data/app/config\" }}{{ .Data.data.db_user }}{{ end }}"
}
```

- Each `env_template` block renders one environment variable. The block's label is the variable name.
- The top-level `exec` block names the command that starts the app.
- The agent renders every `env_template`, then starts the app with those variables.
- When a secret changes, the agent stops the app and starts it again with the new values (`restart_on_secret_changes = "always"`). `restart_stop_signal` sets the signal it sends first.

The secret never lands in a file on disk, and the app never talks to Vault. Check the current documentation for the full list of `exec` options.

## On Kubernetes: the Vault Agent Injector

On Kubernetes, you don't add the agent to each pod by hand. The **Vault Agent Injector**, installed with the Vault Helm chart, watches for pods with annotations such as:

```yaml
vault.hashicorp.com/agent-inject: "true"
vault.hashicorp.com/role: "octo-app"
vault.hashicorp.com/agent-inject-secret-config: "octo/data/app/config"
```

It changes the pod as it is created: it adds an init container that renders the secrets before the app starts, and a Vault Agent sidecar that keeps them current. The files appear under `/vault/secrets/` in the app container, and the agent logs in with the Kubernetes auth method.

## Try it

1. Start from a working auto-auth configuration with a file sink.
2. Add the `template` and `template_config` blocks above, with your own destination path.
3. Run `vault agent -config=agent.hcl` and read the rendered file.
4. Change the secret with `vault kv put -mount=octo app/config db_user=octo2 api_url=https://api.example.com` and read the file again after the interval.
5. Stop the agent with Ctrl+C and delete the rendered file and the token files.

## Exam tips

- A template needs a `destination` and either `source` or `contents`.
- KV v2 paths in templates include `data/`, and the values are under `.Data.data`.
- The agent re-renders when a lease is renewed or re-issued, and re-reads static secrets on `static_secret_render_interval`.
- Process supervisor mode (`exec` plus `env_template`) runs the app with secrets as environment variables and restarts it when they change.
- The Vault Agent Injector adds the agent to pods from annotations.

## Key terms

- **Template**: a Consul Template file that the agent renders into a destination file.
- **`.Data.data`**: where KV v2 field values sit in a template.
- **Process supervisor mode**: the agent starts and restarts the app with secrets as environment variables.
- **Vault Agent Injector**: a Kubernetes webhook that adds agent containers from pod annotations.
