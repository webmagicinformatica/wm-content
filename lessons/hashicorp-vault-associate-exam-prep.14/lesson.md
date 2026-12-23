# Policy paths: exact paths, the * glob and the + segment wildcard

You write a policy that grants `read` on `secret/octo-app/*`, attach it, and the app still gets `permission denied`. The policy looks right. The problem is the path: the app's request goes to `secret/data/octo-app/hello`, and your rule never matched it. Most policy mistakes are path mistakes, so it pays to read paths the way Vault does.

## A path block names an API path

Every rule in a policy starts with `path` and the API path it covers, **without** the `/v1/` prefix:

```hcl
path "secret/data/octo-app/config" {
  capabilities = ["read"]
}
```

The request `GET /v1/secret/data/octo-app/config` is checked against `secret/data/octo-app/config`. A path with no wildcard is an **exact path**: it matches that one path and nothing else.

## The * glob: only at the end

An asterisk is a **glob**. It matches any characters, including further slashes, but only as the **last character** of the path. It is a prefix match, not a regular expression.

| Policy path | Matches | Does not match |
|---|---|---|
| `secret/data/octo-app/*` | `secret/data/octo-app/hello`, `secret/data/octo-app/db/prod` | `secret/data/octo-app` (no slash after it) |
| `secret/data/octo-*` | `secret/data/octo-app/hello`, `secret/data/octo-web` | `secret/data/billing/db` |

A path such as `secret/*/octo-app` is not a glob in the middle. Vault does not support that, so don't write it. When you need a wildcard in the middle, use `+`.

## The + segment wildcard

A plus sign matches **exactly one path segment**: the text between two slashes. It can appear anywhere in the path:

```hcl
path "secret/data/+/config" {
  capabilities = ["read"]
}
```

This matches `secret/data/octo-app/config` and `secret/data/billing/config`, but not `secret/data/team-a/web/config` (two segments) and not `secret/data/config` (no segment).

You can combine the two. `kv/+/team_*` means: `kv/`, then exactly one segment, then a segment starting with `team_`, and anything after that. It matches `kv/data/team_red` and `kv/metadata/team_blue/app`. It does not match `kv/team_red` (the `+` segment is missing) or `kv/data/apps/team_red` (two segments where `+` allows one).

## When several rules match

A request often matches more than one rule, in one policy or across several. Vault does **not** add up the capabilities of different paths. It picks the **single most specific rule** and uses only that one. Rules with exactly the same path in different policies are combined first: their capabilities add up, and a `deny` on that path wins.

An exact path always beats a wildcard. Between wildcard paths, Vault compares them in order; the documentation calls these the priority rules. Path P1 has lower priority than P2 if:

1. The first `+` or `*` comes earlier in P1.
2. P1 ends in `*` and P2 doesn't.
3. P1 has more `+` segments.
4. P1 is shorter.
5. P1 is smaller in alphabetical order.

In practice: fewer wildcards, wildcards later, and longer paths win.

### A worked example

A token has two policies:

```hcl
path "secret/data/*" {
  capabilities = ["read"]
}

path "secret/data/octo-app/*" {
  capabilities = ["create", "update"]
}
```

It reads `secret/data/octo-app/config`. Both rules match. The second is more specific (its glob comes later), so Vault uses it, and it has no `read`. The read is **denied**, even though the first rule grants `read`. If the token should also read there, add `read` to the specific rule: put every capability a token needs on a path into the rule that wins for that path.

## KV version 2 paths

KV version 2 stores data and metadata under different API paths. The `vault kv` commands hide this, but policies do not. For a mount at `secret/`:

| Operation | API path in the policy |
|---|---|
| Read or write a secret | `secret/data/<path>` |
| List keys, read versions and metadata | `secret/metadata/<path>` |
| Soft-delete specific versions | `secret/delete/<path>` |
| Undelete versions | `secret/undelete/<path>` |
| Destroy versions | `secret/destroy/<path>` |

Deleting the latest version with a plain `vault kv delete` is a `DELETE` on the `data/` path; the `delete/` path is used when you name versions.

So `vault kv get -mount=secret octo-app/hello` needs `read` on `secret/data/octo-app/hello`, and `vault kv list -mount=secret octo-app` needs `list` on `secret/metadata/octo-app/`. When a `vault kv` command is denied, add `-output-curl-string` to see the API path it really calls.

## Templated policies

A templated policy puts identity values into the path, so one policy gives every user their own folder:

```hcl
path "secret/data/users/{{identity.entity.name}}/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}
```

Common parameters:

- `{{identity.entity.id}}`: the entity's ID.
- `{{identity.entity.name}}`: the entity's name.
- `{{identity.entity.aliases.<mount accessor>.name}}`: the user's login name on one auth mount, for example the userpass username. The mount accessor comes from `vault auth list`.

When Asha's token makes a request, Vault fills in her values, so she reaches `secret/data/users/asha/...` and nobody else's folder. The documentation lists more parameters, including group names and metadata.

## Try it

On the lab dev server (root token `root`), use `vault token capabilities`, which prints what the current token may do on a path:

1. Save a small policy and create a token with it:
   ```bash
   printf 'path "secret/data/+/config" {\n  capabilities = ["read"]\n}\n' > plus.hcl
   vault policy write plus-test plus.hcl
   T=$(vault token create -policy=plus-test -field=token)
   ```
2. Check three paths: `vault token capabilities $T secret/data/octo-app/config` prints `read`; `vault token capabilities $T secret/data/a/b/config` prints `deny`; `vault token capabilities $T secret/data/config` prints `deny`.
3. Clean up: `vault token revoke $T`, `vault policy delete plus-test` and `rm plus.hcl`.

## Exam tips

- `*` is allowed only at the end of a path and matches any characters after it, slashes included.
- `+` matches exactly one segment and can appear anywhere; `kv/+/team_*` needs one segment between `kv/` and `team_`.
- The most specific matching rule decides; capabilities of different paths are not merged.
- KV v2 policies must name `data/` for reads and writes and `metadata/` for listing.

## Key terms

- **Exact path**: a policy path with no wildcard; matches only itself.
- **Glob (`*`)**: a prefix match at the end of a policy path.
- **Segment wildcard (`+`)**: matches exactly one path segment.
- **Templated policy**: a policy with identity parameters in its paths.
- **Mount accessor**: the unique ID of an auth method mount, used in alias parameters.
