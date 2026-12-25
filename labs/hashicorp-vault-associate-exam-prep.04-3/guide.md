# Lab: One policy for every user: templated paths and the + wildcard

**Goal:** write one policy that gives each user a private folder of secrets, using a template that Vault fills in with the logged-in user's name, plus a `+` rule that lets everyone read every team's shared secret but nothing else under the team. Then prove with two users and `vault token capabilities` that nobody can reach anyone else's folder.

**Where and cost:** your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI and `jq`. About 20 minutes. No cloud account and no cost.

## Before you start

- The dev server `vault-lab` is running, and you did the labs "Enable userpass and log in with the CLI, UI and API" and "Write a least-privilege policy for octo-app". Point the CLI at the server as root:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
mkdir -p ~/vault-lab/templated && cd ~/vault-lab/templated
vault auth list
```

The list includes `userpass/`. If it doesn't (the dev server restarted), run `vault auth enable userpass`.

## 1. Find the mount accessor

1. A template refers to the auth method by its **accessor**, a fixed ID for that mount:

```bash
ACC=$(vault auth list -format=json | jq -r '."userpass/".accessor')
echo $ACC
```

It prints something like `auth_userpass_1ea9927c`. When a user logs in, Vault creates (or finds) their **entity** with an **alias** for this mount; the alias name is the username.

## 2. Write the templated policy

2. Write the policy. `{{identity.entity.aliases.<accessor>.name}}` becomes the username of whoever holds the token:

```bash
cat > user-home.hcl <<EOF2
# Each user's own folder in the KV v2 engine at secret/
path "secret/data/users/{{identity.entity.aliases.$ACC.name}}/*" {
  capabilities = ["create", "read", "update", "delete", "list"]
}
path "secret/metadata/users/{{identity.entity.aliases.$ACC.name}}/*" {
  capabilities = ["read", "list", "delete"]
}
# Any team's "shared" secret, and only that one
path "secret/data/teams/+/shared" {
  capabilities = ["read"]
}
EOF2
cat user-home.hcl
vault policy write user-home user-home.hcl
```

`cat` shows your accessor filled in (the shell replaced `$ACC`; the `{{ }}` part stays for Vault). Vault prints `Success! Uploaded policy: user-home`.

Two kinds of wildcard: `*` at the end matches anything after it, including more `/` segments; `+` matches exactly one path segment, anywhere in the path. So `teams/+/shared` matches `teams/blue/shared` but not `teams/blue/private/plan` or `teams/shared`.

3. Create two users with that one policy, and some team secrets:

```bash
vault write auth/userpass/users/lena password=lena-lab-pass policies=user-home
vault write auth/userpass/users/omar password=omar-lab-pass policies=user-home
vault kv put -mount=secret teams/blue/shared motto=ship-small
vault kv put -mount=secret teams/blue/private/plan step=one
```

## 3. Test it as Lena

4. Log in as Lena and keep her token in a variable, so your root token stays in `VAULT_TOKEN`:

```bash
LENA=$(vault login -method=userpass -token-only username=lena password=lena-lab-pass)
VAULT_TOKEN=$LENA vault kv put -mount=secret users/lena/notes todo=learn-vault
VAULT_TOKEN=$LENA vault kv list -mount=secret users/lena
```

The `put` prints the path `secret/data/users/lena/notes` and `version 1`; the list shows `notes`.

5. Try Omar's folder and the team paths:

```bash
VAULT_TOKEN=$LENA vault kv get -mount=secret users/omar/notes
VAULT_TOKEN=$LENA vault kv get -field=motto -mount=secret teams/blue/shared; echo
VAULT_TOKEN=$LENA vault kv get -mount=secret teams/blue/private/plan
```

The first fails with `Code: 403` and `permission denied`. The second prints `ship-small`. The third fails with `403` again: `+` matched only one segment.

6. Ask Vault what Lena's token may do, without trying:

```bash
for p in secret/data/users/lena/notes secret/data/users/omar/notes secret/data/teams/red/shared secret/data/teams/blue/private/plan; do
  echo "$p: $(VAULT_TOKEN=$LENA vault token capabilities $p)"
done
```

```text
secret/data/users/lena/notes: create, delete, list, read, update
secret/data/users/omar/notes: deny
secret/data/teams/red/shared: read
secret/data/teams/blue/private/plan: deny
```

`teams/red/shared` is readable although it doesn't exist yet: capabilities come from the policy, not from data.

## 4. The same policy for Omar

7. Log in as Omar and use his own folder:

```bash
OMAR=$(vault login -method=userpass -token-only username=omar password=omar-lab-pass)
VAULT_TOKEN=$OMAR vault kv put -mount=secret users/omar/notes todo=read-docs
VAULT_TOKEN=$OMAR vault kv get -mount=secret users/lena/notes
```

His write works and reading Lena's notes is denied. One policy now serves every user; adding a user doesn't need a new policy.

8. See the entity behind the template:

```bash
vault list identity/entity/name
LENA_ID=$(VAULT_TOKEN=$LENA vault token lookup -format=json | jq -r .data.entity_id)
vault read -format=json identity/entity/id/$LENA_ID | jq '.data.aliases[] | {name, mount_accessor}'
```

Lena's login created an entity (named `entity_...`) with one alias: `name` `lena`, and `mount_accessor` equal to the `ACC` value in your policy. The list also shows entities from earlier labs.

## Check your work

- `vault token capabilities` for Lena gives `deny` on Omar's folder and on `teams/blue/private/plan`, and `read` on `teams/red/shared`.
- Both users wrote to their own `users/<name>/notes` with the same policy.

## Clean up

```bash
vault kv metadata delete -mount=secret users/lena/notes
vault kv metadata delete -mount=secret users/omar/notes
vault kv metadata delete -mount=secret teams/blue/shared
vault kv metadata delete -mount=secret teams/blue/private/plan
vault delete auth/userpass/users/lena
vault delete auth/userpass/users/omar
vault policy delete user-home
cd ~ && rm -r ~/vault-lab/templated
```

Keep the userpass method and your other users and policies for the later labs. The entities created by the two logins stay; they are harmless.

## Troubleshooting

- **Lena's own write is denied.** The accessor in the policy doesn't match the mount she logged in through. Compare `grep aliases user-home.hcl` with `vault auth list -format=json | jq -r '."userpass/".accessor'`, then write the policy again.
- **The policy shows `aliases..name` with nothing between the dots.** `ACC` was empty when you wrote the file. Run step 1 again in the same terminal, then step 2.
- **`vault login` changed your root token.** Without `-token-only`, `vault login` stores the new token in `~/.vault-token`. Your `VAULT_TOKEN=root` export still wins, so the next commands keep using root.
