# Three ways in: the Vault CLI, the UI and the HTTP API

Your team lead reads a secret in the web UI, your deploy script reads it with `curl`, and you read it in a terminal. Are these three different systems? No. All three talk to the same HTTP API. Once you see that, every Vault command becomes an API call you can predict, and the exam's questions about the CLI, the UI and the API become one topic instead of three.

## One API, three clients

Vault exposes an HTTP API under `/v1/`. Everything else is a client of it:

- the **`vault` CLI**, a single binary that turns commands into API calls
- the **web UI** at `/ui`, a browser app that calls the same API
- **`curl`**, SDKs and your own code, which call the API directly

Because every client hits the same paths, a policy that allows `secret/data/octo-app/*` applies whichever client you use.

## The CLI

The CLI reads the server address from `VAULT_ADDR` and the token from `VAULT_TOKEN` or from a saved token. Commands you will use from day one:

```bash
vault status                                  # seal status, storage type, version; no token needed
vault login                                   # prompts for a token and saves it
vault kv get -mount=secret octo-app/hello     # read a KV secret
```

To see the API call behind any command, add `-output-curl-string`. The CLI prints the equivalent `curl` command instead of running the request:

```bash
vault kv get -output-curl-string -mount=secret octo-app/hello
```

The printed command calls `/v1/secret/data/octo-app/hello`. Notice the `data/` segment: the KV version 2 engine puts it in its API paths, and the `vault kv` commands add it for you.

### Where the CLI keeps your token

After `vault login`, the CLI stores the token with a **token helper**. The default helper writes it to the file `~/.vault-token` in your home directory, and later commands read it from there. Anyone who can read that file can use your token, so delete it when you finish working with a powerful token.

### Output formats and exit codes

- `-format=json` (or `yaml`, or the default `table`) changes the output. JSON is the format to use in scripts, with `jq`.
- `vault status` uses its **exit code** to report state: `0` means unsealed, `2` means sealed, and `1` means an error (for example, the server could not be reached).

```bash
vault status -format=json | jq .sealed     # true or false
vault status > /dev/null; echo $?           # 0, 1 or 2
```

## The web UI

Open `http://127.0.0.1:8200/ui` on a local server. You will find:

- a **sign-in page** with a method picker: Token, Userpass (called Username in Vault 1.19), OIDC and others
- the **secrets engines** list (under **Secrets** in current versions), where you browse mounts such as `secret/` down to each secret
- the **ACL policies** pages (under **Access control** in current versions, a top-level **Policies** item in Vault 1.19), where you read and write policies
- a **browser CLI** opened from an icon in the top bar, which runs commands such as `read`, `write` and `list` against the API

Menu names move a little between versions. If you can't find an item, look for it in the sidebar or check the current documentation.

## The HTTP API

Every call goes to `$VAULT_ADDR/v1/<path>`. The token travels in the `X-Vault-Token` header. Vault also accepts the standard `Authorization: Bearer` header, but `X-Vault-Token` is the one you will see most often. Bodies are JSON.

Read the secret:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" \
  $VAULT_ADDR/v1/secret/data/octo-app/hello | jq .data.data
```

Write a new version of it:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" \
  --request POST \
  --data '{"data": {"greeting": "namaste"}}' \
  $VAULT_ADDR/v1/secret/data/octo-app/hello
```

Without `--request`, `curl` sends a GET, which Vault treats as a read. A KV version 2 response nests your values twice: `.data.data` holds the key/value pairs, and `.data.metadata` holds the version and timestamps.

## A worked example: one read, three ways

| Client | How you read `octo-app/hello` |
|---|---|
| CLI | `vault kv get -mount=secret octo-app/hello` |
| UI | Secrets, then Secrets engines, then `secret/`, then `octo-app/`, then `hello` |
| API | `GET /v1/secret/data/octo-app/hello` with `X-Vault-Token` |

The CLI prints the metadata and then a data table with `greeting` and `namaste`. The UI shows the same key, with the value hidden until you choose to show it. The API returns JSON where `.data.data.greeting` is `namaste`. Three views, one secret, one API call underneath.

## Try it

1. Start the dev server from the dev server lab and export `VAULT_ADDR` and `VAULT_TOKEN`.
2. Run `vault status`, then `echo $?`, and note the `0`.
3. Run `vault kv put -mount=secret octo-app/hello greeting=namaste`, then read it with `vault kv get`.
4. Run the same read with `-output-curl-string` and run the printed command.
5. Sign in to the UI with the Token method and find the same secret.
6. Clean up: nothing to remove; the dev server's data disappears when you remove the container.

## Exam tips

- The CLI and the UI are clients of the HTTP API. Anything they do, you can do with an API call.
- The token header is `X-Vault-Token`.
- KV version 2 API paths include `data/` (and `metadata/`); the `vault kv` commands hide it.
- `vault status` exit codes: 0 unsealed, 2 sealed, 1 error.
- After `vault login`, the token is saved in `~/.vault-token` by the default token helper.

## Key terms

- **HTTP API**: Vault's REST-style interface under `/v1/`; every client uses it.
- **`X-Vault-Token`**: the HTTP header that carries a token.
- **Token helper**: the CLI component that stores your token after login; by default the file `~/.vault-token`.
- **`-output-curl-string`**: a CLI flag that prints the equivalent `curl` command.
- **Exit code**: the number a command returns to the shell; `vault status` uses it to report seal state.
