# Policies: deny by default, and the default and root policies

Asha has just logged in to Vault with her username and password. The login worked and she has a token. She tries to read the octo-app secret and gets `permission denied`. Nothing is broken. Vault is doing exactly what it was built to do: her token carries no policy that allows that path, so the answer is no.

## Deny by default

A Vault policy is a set of rules that says which API paths a token may use and which operations it may perform on them. Vault starts from **deny by default**: any request that no policy allows is refused with a `403 permission denied` error. There is no "allow everything unless blocked" mode.

This matters because authentication and authorisation are separate steps:

- An **auth method** answers "who are you?" and returns a token.
- **Policies** answer "what may this token do?" on every single request.

A successful login on its own gives no access to secrets. Access comes only from the policies attached to the token.

## How policies are written and attached

Policies are written in **HCL** (HashiCorp Configuration Language) or JSON. Each rule is a `path` block with a list of `capabilities`:

```hcl
# Read the octo-app secrets
path "secret/data/octo-app/*" {
  capabilities = ["read"]
}

# Never touch billing
path "secret/data/billing/*" {
  capabilities = ["deny"]
}
```

You store a policy in Vault under a name, then attach that name to something:

- **Tokens**, usually through an auth method: the `token_policies` setting on a userpass user or an AppRole role, or `vault token create -policy=<name>`.
- **Entities**, the identity of one person or workload.
- **Groups**, which pass their policies to every member entity.

A token lookup shows both kinds: `policies` are attached to the token itself, and `identity_policies` come from its entity and groups. Vault checks identity policies at request time.

## Policies add up, and deny wins

A token usually has several policies. Vault combines them:

- **Policies are additive.** The token gets the union of everything its policies allow. If one policy grants `read` and another grants `list` on the same path, the token can do both.
- **An explicit `deny` wins on the same path.** Vault merges all the token's policies into one set of rules. If any policy puts `deny` on a path, the merged rule for that path is closed, whatever the other policies grant on that same path.

So you open doors with grants, and you close a specific door with a more specific `deny` even when a broader rule would have opened it. When different path rules match one request, Vault uses the most specific one. A `deny` on a broad glob such as `secret/data/billing/*` therefore does not close an exact path such as `secret/data/billing/db` that another policy grants. You'll see the matching rules when we look at policy paths.

## The two built-in policies

Every Vault server has two policies from the start: `default` and `root`.

### The default policy

The `default` policy is attached to every token unless you ask for it not to be: `vault token create -no-default-policy`, or `token_no_default_policy=true` on an auth method role or user. It gives a token the basic things it needs to look after itself:

```hcl
path "auth/token/lookup-self" {
    capabilities = ["read"]
}

path "auth/token/renew-self" {
    capabilities = ["update"]
}

path "cubbyhole/*" {
    capabilities = ["create", "read", "update", "delete", "list"]
}
```

That is a shortened extract. The full policy also lets a token revoke itself, check its own capabilities and use the response-wrapping tools. It does **not** give access to any secrets engine such as `secret/`. Read the whole thing on your own server with `vault policy read default`.

You **can edit** the default policy, for example to add a path every token should have. You **cannot delete** it.

### The root policy

The `root` policy allows everything, on every path. It **cannot be edited or deleted**. Only root tokens carry it: the token printed by `vault operator init`, one made with `vault operator generate-root`, or one created by another root token. You can't build an equivalent of root by attaching policies, and you shouldn't try. Root tokens are for initial setup and emergencies; you'll see how to revoke and regenerate them when we look at tokens.

| | `default` | `root` |
|---|---|---|
| Attached to | Every token, unless switched off | Root tokens only |
| What it allows | Look up, renew and revoke itself, cubbyhole, wrapping tools | Everything |
| Edit | Yes | No |
| Delete | No | No |

## Least privilege

Because Vault denies everything by default, the safe approach is natural: give each person or app only the paths and operations it needs, and nothing else. An app that reads one secret gets `read` on that one path. A person who manages a team's secrets gets those operations under the team's folder. If a token leaks, the damage stops at the edge of its policies.

## Worked example

octo-app logs in with AppRole and its role has `token_policies=octo-app`. Its token therefore carries `default` and `octo-app`.

1. It reads `secret/data/octo-app/hello`. The `octo-app` policy grants `read` there, so Vault answers.
2. It writes to the same path. No policy grants `create` or `update`, so the answer is `403`.
3. It looks up its own token. The `default` policy allows `auth/token/lookup-self`, so that works.
4. It reads `secret/data/billing/db`. Nothing allows it, so it is denied.

## Try it

On the lab dev server (root token `root`):

1. List the policies: `vault policy list`. You see `default` and `root`, plus any you have written. Vault 2.x also lists a built-in `default-ceiling` policy; it is newer than the 1.19 version the exam tests, so you can ignore it here.
2. Read the default policy: `vault policy read default`.
3. Try `vault policy delete default` and read the error: the default policy cannot be deleted.
4. Look up your own token with `vault token lookup` and find `policies`: the dev server's root token shows `[root]`.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- A request that no policy allows is denied. Vault never allows by default.
- A token's permissions are the union of its policies, and an explicit `deny` on a path beats any grant on that same path. Across different matching paths, the most specific path rule decides.
- The `default` policy is attached unless you set `no_default_policy`; it can be edited but never deleted.
- The `root` policy can be neither edited nor deleted, and only root tokens have it.
- Policies are attached to tokens, entities and groups; look for `identity_policies` in a token lookup.

## Key terms

- **Policy**: named rules that map API paths to allowed capabilities.
- **Deny by default**: anything not explicitly allowed is refused.
- **Capability**: an operation a policy allows on a path, such as `read`, or `deny` to block it.
- **default policy**: the built-in policy that lets a token manage itself.
- **root policy**: the built-in policy that allows everything; only root tokens carry it.
- **Least privilege**: giving only the access a task needs.
