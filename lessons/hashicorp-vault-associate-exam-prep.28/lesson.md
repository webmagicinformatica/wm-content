# Enable and tune secrets engines with the CLI, UI and API

octo-app needs its own KV store at `octo/`. One engineer types a CLI command, another clicks through the UI, and a pipeline sends a request to the API. All three end up with the same thing: a new mount in `vault secrets list`. The exam expects you to know all three ways to enable an engine, how to change its settings afterwards, and what happens when you disable it.

## The CLI

```bash
vault secrets enable -path=octo -description="octo-app secrets" kv-v2
vault secrets tune -default-lease-ttl=1h -max-lease-ttl=24h database/
vault secrets move octo/ octo-app/
vault secrets disable octo-app/
vault secrets list -detailed
```

- **enable** mounts an engine. `-path` sets the mount path (the engine type is the default), `-description` adds a note shown in lists, and `-default-lease-ttl` and `-max-lease-ttl` set lease times for this mount. For KV you can add `-version=2`, or use the type `kv-v2`.
- **tune** changes settings of an existing mount, such as its lease TTLs or description. Lease TTLs matter for engines that issue leases, such as database; a mount's values replace the system defaults (32 days) for everything under that mount.
- **move** changes a mount's path. Vault keeps the configuration and data, but **revokes all leases** issued at the old path. Any policy that names the old path must be updated.
- **disable** removes the mount.

## Disabling is permanent

When you disable a secrets engine, Vault **revokes all its secrets** (every lease it issued) and **deletes all its data** from storage. There is no undo and no recycle bin. Disabling a KV mount deletes every secret and every version in it. Before you disable a mount in a real system, check its path twice and make sure nothing still uses it.

## The UI

1. Sign in, then choose **Secrets** > **Secrets engines** in the left sidebar. (Vault 1.19, the version the exam tests, has a single **Secrets Engines** item.)
2. Choose **Enable new engine**.
3. Pick the engine type, for example **KV**, and choose **Next**.
4. Set the **Path**, for example `octo`. Choose **View additional settings** (**Method Options** in Vault 1.19) to set the description, lease TTLs and, for KV, the version.
5. Choose **Enable engine**.

The new mount then appears in the list of secrets engines. Button and field names can change slightly between Vault versions; if one is missing, check the current documentation.

## The API

Mounts live under the `sys/mounts` endpoints. With the root token on a lab server:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"type":"kv","description":"API test","options":{"version":"2"}}' \
  $VAULT_ADDR/v1/sys/mounts/api-test

curl --header "X-Vault-Token: $VAULT_TOKEN" $VAULT_ADDR/v1/sys/mounts | jq '.data | keys'

curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"default_lease_ttl":"1h","max_lease_ttl":"24h"}' \
  $VAULT_ADDR/v1/sys/mounts/api-test/tune

curl --header "X-Vault-Token: $VAULT_TOKEN" --request DELETE \
  $VAULT_ADDR/v1/sys/mounts/api-test
```

| Action | Method and path |
|---|---|
| Enable | `POST /v1/sys/mounts/<path>` with `type` and `options` |
| List | `GET /v1/sys/mounts` |
| Read settings | `GET /v1/sys/mounts/<path>/tune` |
| Tune | `POST /v1/sys/mounts/<path>/tune` |
| Disable | `DELETE /v1/sys/mounts/<path>` |

The enable, tune and disable calls return HTTP 204 with an empty body when they succeed. Note that KV version 2 is `"type":"kv"` with `"options":{"version":"2"}`.

## Who may do this

Managing mounts is an operator's job. The token needs a policy that grants the right capabilities on `sys/mounts/*` (and `read` on `sys/mounts` to list them); moving a mount uses `sys/remount`, which needs `update` and `sudo`. For example, an operator policy might include:

```hcl
path "sys/mounts/*" {
  capabilities = ["create", "read", "update", "delete", "list"]
}
path "sys/mounts" {
  capabilities = ["read"]
}
```

Application tokens, such as octo-app's, normally have no access to `sys/mounts` at all. They read secrets from a mount; they don't create or remove mounts. The API documentation lists the exact capabilities each endpoint needs.

## Worked example

You enable `octo/` with the CLI, `legacy/` (KV version 1) in the UI and `api-test/` with curl. `vault secrets list` now shows all three next to the defaults. You tune `api-test/` with a one-hour default lease TTL and read it back with `GET /v1/sys/mounts/api-test/tune`. Then you disable `api-test/` with a `DELETE` request, and it disappears from the list, together with anything stored in it.

## Try it

1. On your dev server, enable a mount and give it a description:
   ```bash
   vault secrets enable -path=tune-demo -description="Tune demo" kv-v2
   ```
2. Tune it and read the settings back:
   ```bash
   vault secrets tune -default-lease-ttl=1h tune-demo/
   vault read sys/mounts/tune-demo/tune
   ```
3. Move it: `vault secrets move tune-demo/ tune-demo2/`, then run `vault secrets list`.
4. Clean up: `vault secrets disable tune-demo2/`.

## Exam tips

- Enable with `vault secrets enable`, list with `vault secrets list`, change settings with `vault secrets tune`.
- Disabling an engine revokes its secrets and deletes its data. There is no undo.
- KV version 2 through the API: `POST /v1/sys/mounts/<path>` with `"type":"kv"` and `"options":{"version":"2"}`.
- Managing mounts needs a policy on `sys/mounts/*`; app tokens normally don't have it.
- Moving a mount keeps its data but revokes its leases.

## Key terms

- **Enable**: mount a secrets engine at a path.
- **Tune**: change an existing mount's settings, such as lease TTLs or description.
- **Move (remount)**: change a mount's path; leases at the old path are revoked.
- **Disable**: unmount an engine; its secrets are revoked and its data deleted.
