# Choosing a policy from requirements: worked scenarios

A ticket arrives: "octo-app needs to read its database config from Vault." You could grant `read` on `secret/*` and close the ticket in a minute. It would work, and it would also let octo-app read every secret on the mount. Turning a written requirement into a policy that allows exactly what is needed is a skill you will use at work and on the exam. Here are five common requirements, each with a correct policy and the mistake people often make.

All examples use the KV version 2 mount at `secret/`, so reads and writes go to `data/` and listing goes to `metadata/`.

## A method for any requirement

1. **Who** needs access? That tells you where to attach the policy: an AppRole role, a userpass user, an entity or a group.
2. **What operations**? Read only, write, list, or an admin action.
3. **Which API paths**? Translate CLI paths into API paths, including `data/` and `metadata/` for KV v2.
4. **What must stay closed**? Add a `deny` for exceptions inside a broader grant.
5. Check the result with `vault token capabilities` before you hand it over.

## Scenario 1: an app reads one secret

*octo-app reads `octo-app/config` on the `secret/` mount, and nothing else.*

```hcl
path "secret/data/octo-app/config" {
  capabilities = ["read"]
}
```

The mistake: `path "secret/octo-app/config"`. That is the CLI path, not the API path. The `vault kv get` command adds `data/` for you, but the policy must name it. The other mistake is granting `read` on `secret/*` "to be safe", which gives the app every secret on the mount.

## Scenario 2: a team manages its own secrets

*Team A creates, reads, updates, patches and deletes secrets under `team-a/`, and lists them.*

```hcl
path "secret/data/team-a/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}

path "secret/metadata/team-a/*" {
  capabilities = ["list"]
}
```

The mistake: only the `data/` rule. Reading and writing work, but `vault kv list -mount=secret team-a` is denied, because listing uses the `metadata/` path. Granting only `create` is another trap: the first write works and the second write to the same secret is denied, because changing an existing secret needs `update`.

## Scenario 3: everyone reads shared config except one path

*All staff may read anything under `shared/`, except `shared/payroll`.*

```hcl
path "secret/data/shared/*" {
  capabilities = ["read"]
}

path "secret/data/shared/payroll" {
  capabilities = ["deny"]
}
```

Attach it to a group that every staff entity belongs to. The `deny` on the exact path wins: it is the most specific rule, and a `deny` beats any grant on its path, even one from another policy. The mistake is trying to "leave out" one path from a glob. A glob can't exclude anything, so you need the explicit `deny`.

## Scenario 4: operators may seal Vault

*The on-call operators must be able to seal Vault in an emergency.*

```hcl
path "sys/seal" {
  capabilities = ["update", "sudo"]
}
```

`sys/seal` is root-protected, so `update` alone is not enough. The mistake in the other direction is `path "sys/*"` with `sudo`. That gives the operators every root-protected endpoint under `sys/`, such as managing audit devices and auth methods. Grant `sudo` only on the exact paths that need it.

## Scenario 5: each user gets a private folder

*Every person has a folder under `users/<their name>/` that only they can use.*

```hcl
path "secret/data/users/{{identity.entity.name}}/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}

path "secret/metadata/users/{{identity.entity.name}}/*" {
  capabilities = ["list"]
}
```

Vault fills in the entity name at request time, so Asha reaches only `users/asha/`. Attach this one policy to a group of all users. The mistake is writing one policy per person (`asha.hcl`, `ravi.hcl` and so on). That works at first, but it grows with every new user and is easy to get wrong. Templated policies need the token to have an entity; logins through auth methods create one.

## Common mistakes at a glance

| Mistake | What happens | Fix |
|---|---|---|
| Forgetting `data/` on a KV v2 path | Reads and writes denied | `secret/data/<path>` |
| Forgetting `metadata/` | Listing denied | `list` on `secret/metadata/<path>` |
| A `*` in the middle: `secret/*/config` | Not a supported glob | Use `+`: `secret/data/+/config` |
| Granting `sudo` on `sys/*` | Far too much power | `sudo` only on exact paths |
| A broad grant "to be safe" | Breaks least privilege | Grant the specific path |

## Too much or too little

When you review a policy, ask two questions:

- **Does it allow too little?** Walk through each operation the requirement names and find the rule that allows it. Missing `update`, `list` or `sudo` are the usual gaps.
- **Does it allow too much?** Look for globs higher in the tree than needed, capabilities nobody asked for, and `sudo` on wide paths.

## Try it

On the lab dev server (root token `root`):

1. Save scenario 3 as `shared.hcl` and run `vault policy write shared shared.hcl`.
2. Create a token: `T=$(vault token create -policy=shared -field=token)`.
3. Run `vault token capabilities $T secret/data/shared/wiki`. It prints `read`.
4. Run `vault token capabilities $T secret/data/shared/payroll`. It prints `deny`.
5. Clean up: `vault token revoke $T`, `vault policy delete shared` and `rm shared.hcl`.

## Exam tips

- KV v2 policies need `data/` for reads and writes and `metadata/` for listing.
- Writing and then changing a secret needs both `create` and `update`.
- Use `deny` to remove one path from a broader grant; a glob cannot exclude.
- Sealing Vault needs `update` and `sudo` on `sys/seal`, not `sudo` on all of `sys/`.

## Key terms

- **Requirement**: who needs which operations on which data.
- **Exception**: a path inside a grant that must stay closed, handled with `deny`.
- **Templated policy**: one policy that uses identity values to give each user their own path.
