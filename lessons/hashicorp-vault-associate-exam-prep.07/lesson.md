# Environment variables the vault CLI reads

You open a new terminal, type `vault status`, and get an error about HTTPS, even though Vault is running on your own computer. Nothing is wrong with Vault. The CLI simply does not know where your server is, so it tries its default address. A handful of environment variables tell the CLI where to connect, which token to send, how to check TLS and how to print results. They are a named exam objective, and you will use them in every lab.

## Where to connect: VAULT_ADDR

`VAULT_ADDR` is the address of the Vault server. If it is not set, the CLI uses **`https://127.0.0.1:8200`**. A lab server that listens on plain HTTP therefore fails with a TLS or HTTPS error until you set the address:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
vault status
```

Changing one variable moves the CLI to another server. In the labs you switch between the dev server on port 8200 and the server-mode Vault on port 8210 this way.

## Which token to send: VAULT_TOKEN

`VAULT_TOKEN` is the token the CLI sends. When it is set, it **overrides** the token helper file `~/.vault-token` that `vault login` writes. This is a common source of confusion: you log in as one user, but an old `VAULT_TOKEN` in your shell is still sent, and you act as someone else. `vault login` prints a warning when `VAULT_TOKEN` is set for this reason. Run `unset VAULT_TOKEN` to fall back to the helper file.

## Namespaces: VAULT_NAMESPACE

`VAULT_NAMESPACE` sets the namespace for requests. Namespaces are a **Vault Enterprise** feature, also used in **HCP Vault Dedicated**, where the top-level namespace for your work is `admin`. On Community Edition there are no namespaces, so you leave it unset.

## TLS settings

| Variable | What it does |
|---|---|
| `VAULT_CACERT` | Path to a PEM file with the CA certificate used to verify the server |
| `VAULT_CAPATH` | Path to a directory of CA certificates |
| `VAULT_CLIENT_CERT` | Client certificate for mutual TLS, for example with the TLS certificate auth method |
| `VAULT_CLIENT_KEY` | Private key for that client certificate |
| `VAULT_TLS_SERVER_NAME` | Server name to use for SNI when connecting |
| `VAULT_SKIP_VERIFY` | Skip verification of the server's certificate |

`VAULT_SKIP_VERIFY` turns off the check that you are talking to the real server. Use it only in a throw-away lab. In any shared or production environment, give the CLI the CA certificate with `VAULT_CACERT` instead.

## Output and resilience

| Variable | What it does |
|---|---|
| `VAULT_FORMAT` | Output format: `table` (default), `json` or `yaml` |
| `VAULT_MAX_RETRIES` | How many times the CLI retries certain failed requests |
| `VAULT_CLIENT_TIMEOUT` | How long the CLI waits for a response |

`VAULT_FORMAT=json` is handy in scripts, combined with `jq`. Check the current documentation for the default retry count and timeout.

## Precedence

When the same setting comes from more than one place, the most specific wins:

1. a **command-line flag**, such as `-address=...` or `-format=json`
2. an **environment variable**, such as `VAULT_ADDR` or `VAULT_FORMAT`
3. the CLI's **default**

For the token, `VAULT_TOKEN` beats the token helper file.

```bash
export VAULT_FORMAT=json
vault status -format=table     # the flag wins: table output
```

## Dev-only variables and leaks

Some variables are read only by a dev server. `VAULT_DEV_ROOT_TOKEN_ID` sets the root token a dev server creates, and `VAULT_DEV_LISTEN_ADDRESS` sets the address it listens on. The lab's Docker command uses both, which is why your lab root token is simply `root`. Never use either outside a lab.

Tokens in environment variables leak easily:

- `export VAULT_TOKEN=hvs....` typed at a prompt is saved in your **shell history**.
- A `.env` file with a token that gets **committed** to Git is readable by everyone with access to the repository, forever.
- Child processes inherit the variables, so tools you run can read them.

Prefer `vault login`, which prompts without echoing, or read the token from a prompt (`read -rs VAULT_TOKEN && export VAULT_TOKEN`). Unset the variable when you are done.

## Worked example

You work with two servers. You `export VAULT_ADDR=http://127.0.0.1:8210`, log in with `vault login`, and `vault status` reports the server-mode Vault with Integrated Storage. You `export VAULT_ADDR=http://127.0.0.1:8200` and the same command now reports the dev server with in-memory storage. A request fails with permission denied: `echo $VAULT_TOKEN` shows an old token still set, overriding your login. `unset VAULT_TOKEN` fixes it.

## Try it

1. Run `env | grep ^VAULT_` to see what is set.
2. `unset VAULT_ADDR` and run `vault status`: note the HTTPS error.
3. `export VAULT_ADDR=http://127.0.0.1:8200` and run it again.
4. `export VAULT_FORMAT=json`, run `vault status`, then `vault status -format=table`.
5. Clean up: `unset VAULT_FORMAT`.

## Exam tips

- `VAULT_ADDR` sets the server address; the default is `https://127.0.0.1:8200`.
- `VAULT_TOKEN` overrides the token helper file `~/.vault-token`.
- A flag beats an environment variable, which beats the default.
- `VAULT_NAMESPACE` matters only with Vault Enterprise or HCP Vault Dedicated.
- `VAULT_SKIP_VERIFY` is for labs only; use `VAULT_CACERT` for real servers.

## Key terms

- **`VAULT_ADDR`**: the server address the CLI connects to.
- **`VAULT_TOKEN`**: the token the CLI sends; overrides the token helper.
- **Token helper**: the CLI component that stores the token from `vault login`, by default in `~/.vault-token`.
- **`VAULT_CACERT`**: the CA certificate used to verify the server.
- **Precedence**: the order in which the CLI chooses between flags, variables and defaults.
