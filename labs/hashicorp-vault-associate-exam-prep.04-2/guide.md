# Lab: Test a policy with token capabilities and fix a denial

**Goal:** Give Asha a `team-a` policy with a common mistake in it, use `vault token capabilities` to find out why listing is denied, fix the policy without logging in again, and then close one secret with a `deny` that beats the wildcard grant.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) with Docker, or a free GitHub Codespace, with the Vault dev server `vault-lab`. About 12 minutes. No cloud account and no cost.

**Before you start:**

- Continue in the same terminal from "Lab: Write a least-privilege policy for octo-app", with `VAULT_ADDR=http://127.0.0.1:8200` and `VAULT_TOKEN=root` set.
- You need the userpass user `asha` (password `training123`, a lab-only value). If you restarted the dev server, re-run the userpass commands from "Lab: Enable userpass and log in with the CLI, UI and API" first.

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
cd ~/vault-lab
```

## Write a policy that forgets metadata

1. Create a `team-a` policy that lets the team manage secrets under `team-a/`. It grants everything on the `data/` path, and forgets `metadata/`:

```bash
cat > ~/vault-lab/team-a.hcl <<'EOF'
path "secret/data/team-a/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}
EOF
vault policy write team-a ~/vault-lab/team-a.hcl
```

2. Attach it to Asha's userpass user. This endpoint changes only her policies, not her password:

```bash
vault write auth/userpass/users/asha/policies token_policies=team-a
vault read auth/userpass/users/asha
```

`token_policies` now shows `[team-a]`.

## Log in as Asha and hit the denial

3. Log in as Asha. `-token-only` prints just the token and doesn't store it, so your root token stays in place:

```bash
ASHA_TOKEN=$(vault login -token-only -method=userpass username=asha password=training123)
VAULT_TOKEN=$ASHA_TOKEN vault token lookup
```

`policies` shows `[default team-a]`.

4. Write and read a secret as Asha. Both work, because the first write needs `create` and the read needs `read`:

```bash
VAULT_TOKEN=$ASHA_TOKEN vault kv put -mount=secret team-a/app api_key=lab-only-key
VAULT_TOKEN=$ASHA_TOKEN vault kv get -mount=secret team-a/app
```

5. Now list the folder:

```bash
VAULT_TOKEN=$ASHA_TOKEN vault kv list -mount=secret team-a
```

It fails with `Code: 403` and `permission denied`. The URL in the error contains `secret/metadata/team-a`: listing uses the `metadata/` path, not `data/`.

## Find out why with token capabilities

6. With only a path, `vault token capabilities` checks the token in `VAULT_TOKEN`, here Asha's:

```bash
VAULT_TOKEN=$ASHA_TOKEN vault token capabilities secret/metadata/team-a/
VAULT_TOKEN=$ASHA_TOKEN vault token capabilities secret/data/team-a/x
```

The first prints `deny`: no rule matches the metadata folder. The second prints `create, delete, patch, read, update`: the data rule matches any secret under `team-a/`, even one that doesn't exist yet.

## Fix the policy

7. Add `list` on the metadata folder. The glob alone would also match the folder itself; the exact folder rule makes the top-level listing explicit, and the glob covers any sub-folder:

```bash
cat > ~/vault-lab/team-a.hcl <<'EOF'
path "secret/data/team-a/*" {
  capabilities = ["create", "read", "update", "patch", "delete"]
}

path "secret/metadata/team-a/" {
  capabilities = ["list"]
}

path "secret/metadata/team-a/*" {
  capabilities = ["list"]
}
EOF
vault policy fmt ~/vault-lab/team-a.hcl
vault policy write team-a ~/vault-lab/team-a.hcl
```

8. List again with the **same** token. Asha does not log in again:

```bash
VAULT_TOKEN=$ASHA_TOKEN vault token capabilities secret/metadata/team-a/
VAULT_TOKEN=$ASHA_TOKEN vault kv list -mount=secret team-a
```

Capabilities now prints `list`, and the list shows the key `app`. Tokens store policy names, so a changed policy applies to existing tokens at their next request.

## Close one path with deny

9. As root, create a payroll secret inside the team folder:

```bash
vault kv put -mount=secret team-a/payroll salary=lab-only-value
```

10. Add a `deny` rule for it to the end of the policy and upload it:

```bash
cat >> ~/vault-lab/team-a.hcl <<'EOF'

path "secret/data/team-a/payroll" {
  capabilities = ["deny"]
}
EOF
vault policy fmt ~/vault-lab/team-a.hcl
vault policy write team-a ~/vault-lab/team-a.hcl
```

11. Test it as Asha:

```bash
VAULT_TOKEN=$ASHA_TOKEN vault token capabilities secret/data/team-a/payroll
VAULT_TOKEN=$ASHA_TOKEN vault kv get -mount=secret team-a/payroll
VAULT_TOKEN=$ASHA_TOKEN vault kv get -mount=secret team-a/app
```

Capabilities prints `deny`, and reading `payroll` fails with `403 permission denied`, even though `secret/data/team-a/*` grants `read`. The exact `deny` rule is the most specific match, and `deny` overrides any grant on its path. Reading `app` still works.

12. Notice that `vault kv list -mount=secret team-a` as Asha still shows `payroll` as a name: the `deny` covers the `data/` path, and `list` only reveals key names, never values.

## Check your work

You are done when, with Asha's token:

- `vault kv put`, `vault kv get` and `vault kv list` under `team-a` all work.
- Reading `team-a/payroll` is denied with `403`.
- `vault token capabilities secret/data/team-a/payroll` prints `deny`.

## Clean up

Keep the `team-a` and `octo-app` policies and the user `asha`: the token labs use them. Remove only Asha's token from this shell:

```bash
VAULT_TOKEN=root vault token revoke "$ASHA_TOKEN"
unset ASHA_TOKEN
```

Keep `~/vault-lab/team-a.hcl` if you want to experiment further; it holds no secrets.
