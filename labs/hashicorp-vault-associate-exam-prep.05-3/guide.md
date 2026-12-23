# Lab: Revoke a parent token and keep an orphan

**Goal:** Build a small token tree, revoke the parent and see its child disappear while an orphan survives. Then create a token role, `ci-job`, that issues batch orphan tokens with the `octo-app` policy.

**Where and cost:** Your own computer or a free GitHub Codespace, with the Vault dev server `vault-lab` in Docker. Time: about 10 minutes. Cost: nothing. Token trees have no UI view, so this lab uses the CLI, with one UI check of the policies.

**Before you start:**

- Continue from the lab "Watch TTLs expire and renew a token": `vault-lab` is running, and the `octo-app` and `token-maker` policies exist.
- Point the CLI at the dev server as root and check both policies:

  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  vault policy list
  ```

  Expected: the list includes `default`, `octo-app`, `token-maker` and `root`.
- If you restarted the dev server, re-run the `octo-app` policy command from "Lab: Write a least-privilege policy for octo-app" and the `token-maker` policy command from "Lab: Create service and batch tokens and read the lookup".

## Build a parent, a child and an orphan

1. Create the parent token. It gets `token-maker`, so it is allowed to create tokens, and `octo-app`, so it can pass that policy on:

   ```bash
   PARENT=$(vault token create -policy=token-maker -policy=octo-app -ttl=1h -field=token)
   ```

2. Use the parent to create a child. Because the parent creates it, the child's policies must be a subset of the parent's:

   ```bash
   CHILD=$(VAULT_TOKEN=$PARENT vault token create -policy=octo-app -ttl=30m -field=token)
   ```

3. As root, create an orphan token. `-orphan` needs `sudo` on `auth/token/create` or a root token, which is why root runs this one:

   ```bash
   ORPHAN=$(vault token create -orphan -policy=octo-app -ttl=30m -field=token)
   ```

   All three are lab-only tokens on a throwaway dev server.

## Read the orphan field

4. Look up each token and read its `orphan` field:

   ```bash
   for t in "$PARENT" "$CHILD" "$ORPHAN"; do vault token lookup "$t" | grep '^orphan'; done
   ```

   Expected, in order: `false` for the parent (its parent is the root token you are using), `false` for the child, and `true` for the orphan.

## Revoke the parent

5. Revoke the parent with a normal revoke, which takes its whole branch:

   ```bash
   vault token revoke "$PARENT"
   ```

   Expected: `Success! Revoked token (if it existed)`.

6. Look up the child:

   ```bash
   vault token lookup "$CHILD"
   ```

   Expected: an error, because the child was revoked with its parent. If the lookup still succeeds, wait a few seconds and run it again.

7. Look up the orphan and use it:

   ```bash
   vault token lookup "$ORPHAN" | grep -E '^(orphan|ttl)'
   VAULT_TOKEN=$ORPHAN vault kv get -mount=secret octo-app/hello
   ```

   Expected: `orphan true`, a TTL still counting down, and the secret with `greeting` = `namaste`. The orphan didn't notice the revocation, because it has no parent.

   If the secret is missing because you restarted the dev server, write it again with `vault kv put -mount=secret octo-app/hello greeting=namaste`.

## Create a token role for CI jobs

8. Create the token role `ci-job`. It may hand out only `octo-app`, and every token it creates is a batch orphan. Batch tokens can't be renewed and token roles are renewable by default, so the role also needs `renewable=false`; without it, Vault rejects the role with an error that `token_type` can't be `batch` when the role generates renewable tokens:

   ```bash
   vault write auth/token/roles/ci-job \
       allowed_policies=octo-app \
       orphan=true \
       renewable=false \
       token_type=batch
   ```

   Expected: `Success! Data written to: auth/token/roles/ci-job`.

9. Read the role back:

   ```bash
   vault read auth/token/roles/ci-job
   ```

   Check `allowed_policies` `[octo-app]`, `orphan` `true`, `renewable` `false` and `token_type` `batch`.

10. Create a token through the role and look it up:

    ```bash
    CI=$(vault token create -role=ci-job -policy=octo-app -ttl=10m -field=token)
    echo "${CI:0:4}"
    vault token lookup "$CI" | grep -E '^(type|orphan|policies|path)'
    ```

    Expected: the prefix `hvb.`, `type batch`, `orphan true`, policies `[default octo-app]` and `path auth/token/create/ci-job`.

11. Optional: ask the role for a policy it doesn't allow, such as `token-maker`:

    ```bash
    vault token create -role=ci-job -policy=token-maker -ttl=10m
    ```

    Expected: an error, because `token-maker` isn't in the role's `allowed_policies`. The role, not the caller, decides what can be handed out.

12. UI check: open http://127.0.0.1:8200/ui, sign in with **Method: Token** and **Token: `root`**, choose **Access control**, then **ACL policies** (**Policies** in Vault 1.19), open `octo-app` and confirm it is the read-only policy the role hands out.

## Check your work

You are done when:

- After you revoked the parent, the child's lookup failed and the orphan still read the secret.
- `vault read auth/token/roles/ci-job` shows `orphan true` and `token_type batch`, and a token created with `-role=ci-job` shows `type batch` and `orphan true`.

## Clean up

1. Revoke the orphan token. Revoking the parent didn't touch it, so you must revoke it yourself:

   ```bash
   vault token revoke "$ORPHAN"
   ```

2. Delete the role:

   ```bash
   vault delete auth/token/roles/ci-job
   ```

   Expected: `Success! Data deleted (if it existed) at: auth/token/roles/ci-job`.

3. The `ci-job` batch token expires on its own within 10 minutes. Delete the lab-only `token-maker` policy with `vault policy delete token-maker`. Keep the `vault-lab` container, the `octo-app` policy, the secret, the user asha and the AppRole role `octo-app` for the labs that follow.
