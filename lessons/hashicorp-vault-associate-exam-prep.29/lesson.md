# Read and write secrets with the CLI, UI and API

Your deploy script reads octo-app's database user from Vault with `curl` and `jq`, and it gets `null`. The secret is there: `vault kv get` shows it. The script is simply looking in the wrong place in the JSON. KV version 2 wraps your values one level deeper than most people expect. This page shows how to read and write secrets with all three tools, and where the values sit in each answer.

## The CLI

```bash
vault kv put -mount=secret octo-app/config db_user=octo_app api_url=https://api.example.com
vault kv get -mount=secret octo-app/config
vault kv get -mount=secret -field=db_user octo-app/config
vault kv get -mount=secret -version=1 octo-app/config
vault kv get -mount=secret -format=json octo-app/config | jq -r '.data.data.db_user'
vault kv list -mount=secret octo-app
```

- `vault kv get` prints a table: the secret path (with `data/` in it for version 2), a **Metadata** section with `created_time`, `deletion_time`, `destroyed` and `version`, and a **Data** section with your keys and values.
- `-field=db_user` prints only that value, with no table. This is the simplest way to read one value in a script.
- `-version=1` reads an older version (KV version 2 only).
- `-format=json` prints JSON. For KV version 2, the values are under `.data.data`.
- `vault kv list` shows the key names under a folder. Names that end in `/` are folders.

## The API for KV version 2

The API path includes `data/` after the mount:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"data": {"db_user": "octo_app", "api_url": "https://api.example.com"}}' \
  $VAULT_ADDR/v1/secret/data/octo-app/config | jq

curl --header "X-Vault-Token: $VAULT_TOKEN" \
  $VAULT_ADDR/v1/secret/data/octo-app/config | jq '.data'
```

- To write, `POST` to `/v1/secret/data/<path>` with your keys inside a `"data"` object. You can add `"options": {"cas": 1}` for check-and-set. The response shows the new version's metadata.
- To read, `GET` the same path. The response has a top-level `data` object holding two parts:
  - `.data.data`: your keys and values;
  - `.data.metadata`: `version`, `created_time`, `deletion_time`, `destroyed` and `custom_metadata`.
- Add `?version=1` to the URL to read an older version.

That double `data` is the most common mistake in scripts: `.data.db_user` returns `null` for version 2, while `.data.data.db_user` returns the value.

## The API for KV version 1

Version 1 has no `data/` segment and no wrapper:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"db_user": "octo_app"}' $VAULT_ADDR/v1/kv/octo-app

curl --header "X-Vault-Token: $VAULT_TOKEN" $VAULT_ADDR/v1/kv/octo-app | jq '.data'
```

The values go at the top level of the request body, and a read returns them directly in `.data`.

## Listing key names

To list the keys under a folder in KV version 2, use the `metadata/` path with the `LIST` method, or `GET` with `?list=true`:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request LIST \
  $VAULT_ADDR/v1/secret/metadata/octo-app | jq '.data.keys'
```

The answer lists names only, never values. A policy that allows listing needs the `list` capability on `secret/metadata/...`.

## The UI

1. Choose **Secrets** > **Secrets engines** (**Secrets Engines** in Vault 1.19), then the mount, for example `secret/`.
2. Open folders such as `octo-app/` and choose a secret to see its keys. Values are hidden until you choose to show them.
3. On the **Secret** tab, use the JSON toggle to see the whole secret as JSON.
4. Choose **Create new version** to write new values; Vault saves them as the next version.
5. Open the **Version History** tab to see every version, and which ones are deleted or destroyed.

Labels can differ slightly between Vault versions; check the current documentation if one is missing.

## Reading secrets safely in scripts

- Use `-field` or `jq -r` to take only the value you need, and keep it in a variable rather than printing it.
- Keep secret values out of shell history. Instead of typing a value on the command line, give `-` to read it from standard input, or `@file` to read it from a file:
  ```bash
  vault kv put -mount=secret octo-app/partner api_key=@api-key.txt
  ```
- Never put tokens or values in files you commit to Git.

## Worked example

You write `octo-app/config` with `db_user` and `api_url` through the API. `vault kv get` shows them in the Data table. `curl ... | jq '.data.data'` shows the same two keys, and `jq '.data.metadata.version'` returns `1`. A second write makes version 2, and the UI's version history shows both.

## Try it

1. Write a secret: `vault kv put -mount=secret demo/read color=blue size=small`.
2. Read one field: `vault kv get -mount=secret -field=color demo/read`.
3. Read it through the API and compare `.data` with `.data.data`:
   ```bash
   curl -s --header "X-Vault-Token: $VAULT_TOKEN" $VAULT_ADDR/v1/secret/data/demo/read | jq '.data.data'
   ```
4. List the folder: `vault kv list -mount=secret demo`.
5. Clean up: `vault kv metadata delete -mount=secret demo/read`.

## Exam tips

- KV version 2 API paths use `data/` to read and write and `metadata/` to list; the `vault kv` CLI adds them for you.
- In a KV version 2 API response, the values are in `.data.data` and the version details in `.data.metadata`.
- KV version 1 has no `data/` segment; values are directly in `.data`.
- `-field` returns a single value; `-format=json` returns JSON for jq.

## Key terms

- **`-field`**: a CLI flag that prints one value only.
- **`data/` path**: the KV version 2 API path for reading and writing values.
- **`metadata/` path**: the KV version 2 API path for listing keys and reading version history.
- **`LIST`**: the HTTP method Vault uses to list key names.
