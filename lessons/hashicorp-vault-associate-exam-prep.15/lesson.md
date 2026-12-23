# Capabilities: create, read, update, patch, delete, list, sudo and deny

An operator on call needs to seal Vault in an emergency. Their policy grants `update` on `sys/seal`, and the command still fails with `permission denied`. A path is only half of a policy rule. The other half is the list of **capabilities**: which operations the token may perform on that path. Sealing needs one more capability than you might expect.

## From HTTP verbs to capabilities

Every Vault request is an HTTP request, and each HTTP method maps to a capability:

| HTTP method | Capability | Typical CLI command |
|---|---|---|
| `POST` or `PUT` to a path that doesn't exist yet | `create` | `vault kv put` for a new secret |
| `POST` or `PUT` to a path that exists | `update` | `vault kv put` for a new version, `vault write` |
| `GET` | `read` | `vault kv get`, `vault read` |
| `PATCH` | `patch` | `vault kv patch` |
| `DELETE` | `delete` | `vault kv delete`, `vault delete` |
| `LIST` (or `GET` with `?list=true`) | `list` | `vault kv list`, `vault list` |

Two more capabilities don't map to a method: `sudo` and `deny`.

## create vs update

`create` covers writing to a path that doesn't exist yet. `update` covers changing data at a path that already exists. For a KV version 2 secret, the first `vault kv put` needs `create`, and every later write to the same secret needs `update`. That is why most policies that let someone write KV secrets grant both.

Many endpoints don't check whether something already exists. For those, Vault treats every write as an update, so `update` is the capability that matters. Generating an AppRole secret ID with `vault write -f auth/approle/role/octo-app/secret-id` is one example.

## read, patch and delete

- `read` returns the data at a path. For KV v2 that is the `data/` path.
- `patch` allows a partial update with the HTTP `PATCH` method. `vault kv patch` uses it to change one field without sending the whole secret.
- `delete` removes data at a path. For KV v2, `vault kv delete` soft-deletes the latest version through the `data/` path.

## list: keys, not values

`list` returns the **names** under a path, never the values. A token with only `list` can see that `octo-app/config` exists, but cannot read it.

A list request is made against a folder, with a trailing slash, such as `secret/metadata/team-a/`. Vault adds the slash for you on `LIST` requests. Your policy must match that folder path. Either an exact rule on `secret/metadata/team-a/` or a glob `secret/metadata/team-a/*` will do, because the glob also matches the folder path itself.

## sudo: for root-protected paths

Some API paths are **root-protected**: they need `sudo` on top of the normal capability for the operation. `sudo` on its own does nothing; it is always added to another capability. Examples:

- `sys/seal` needs `update` **and** `sudo`. That is the operator's missing capability above.
- `sys/raw`, which reads Vault's raw storage, needs `sudo` (and is disabled unless the server enables it).
- `sys/leases/revoke-prefix/...`, used by `vault lease revoke -prefix`, needs `update` and `sudo`.

The API documentation marks each endpoint that needs `sudo`. Grant it only on the exact paths that need it.

```hcl
path "sys/seal" {
  capabilities = ["update", "sudo"]
}
```

## deny overrides everything

`deny` blocks the path. It overrides every other capability on that path, in the same policy or in any other policy the token carries. Even `sudo` doesn't get past it. Use it to close one path inside a broader grant, for example a payroll secret inside a team folder.

## Fine-grained controls

A rule can also limit the request body and response wrapping. In brief:

- `allowed_parameters`: only these parameters may be sent (an empty list means any value).
- `denied_parameters`: these parameters are refused.
- `required_parameters`: these must be present.
- `min_wrapping_ttl` and `max_wrapping_ttl`: limits on the response-wrapping TTL. A minimum of one second makes wrapping mandatory on that path.

For example, a help desk may reset user passwords but not change their policies:

```hcl
path "auth/userpass/users/*" {
  capabilities = ["update"]
  allowed_parameters = {
    "password" = []
  }
}
```

Parameter constraints are not supported for KV version 2 paths, because the values are nested inside a `data` object. Newer Vault versions also add a few special-purpose capabilities, such as `subscribe` for event notifications; check the current documentation if you meet one.

## Worked example

A team wants to manage its own KV v2 secrets under `team-a`:

```hcl
path "secret/data/team-a/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}

path "secret/metadata/team-a/*" {
  capabilities = ["list"]
}
```

A team member can create a secret, write new versions (`update`), change one field (`patch`), read it and delete it, and list the folder. Without `update`, the second write to the same secret would be denied. Without the `metadata/` rule, `vault kv list` would be denied.

## Try it

On the lab dev server (root token `root`):

1. Write a policy with only `create`:
   ```bash
   printf 'path "secret/data/cap-test/*" {\n  capabilities = ["create"]\n}\n' > cap.hcl
   vault policy write cap-test cap.hcl
   T=$(vault token create -policy=cap-test -field=token)
   ```
2. `VAULT_TOKEN=$T vault kv put -mount=secret cap-test/demo a=1` works: the secret is new.
3. Run the same command again with `a=2`. It is denied, because the secret now exists and that needs `update`.
4. Clean up: `vault token revoke $T`, `vault policy delete cap-test`, `vault kv metadata delete -mount=secret cap-test/demo` and `rm cap.hcl`.

## Exam tips

- `create` is for a path that doesn't exist yet, `update` for one that does; KV writes usually need both.
- `list` shows key names only; KV v2 listing needs `list` on the `metadata/` path.
- Sealing Vault needs `update` and `sudo` on `sys/seal`.
- `deny` on a path beats every other capability on it, including `sudo`.

## Key terms

- **Capability**: an operation a policy allows on a path.
- **Root-protected path**: an endpoint that also needs `sudo`.
- **sudo**: the extra capability for root-protected paths.
- **deny**: the capability that blocks a path.
- **Parameter constraints**: `allowed_parameters`, `denied_parameters` and `required_parameters`.
