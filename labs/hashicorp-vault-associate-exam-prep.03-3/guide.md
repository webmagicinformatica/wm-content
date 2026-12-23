# Lab: Link two logins to one entity and add it to a group

**Goal:** Give Asha a second login on a separate userpass mount, then tell Vault that both logins belong to one person. You will create an entity with two aliases, put the entity in an internal group, and prove that both logins resolve to the same `entity_id`.

**Where and cost:** Your own computer (Linux, macOS, or Windows with WSL 2) or a free GitHub Codespace, with Docker, the `vault` CLI and `jq`. About 12 minutes. It costs nothing.

**Before you start:**

- Continue with the dev server `vault-lab` and the userpass user `asha` from the userpass lab. If you restarted the dev server, first re-run the `vault auth enable userpass` and `vault write auth/userpass/users/asha ...` commands from the lab "Enable userpass and log in with the CLI, UI and API".
- Set the CLI to use the dev server as root:

```bash
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
```

## Add a second userpass mount

1. Enable userpass a second time, at the path `contractors`:

   ```bash
   vault auth enable -path=contractors userpass
   ```

   You see `Success! Enabled userpass auth method at: contractors/`.

2. Create a user `asha` on that mount too (lab-only password):

   ```bash
   vault write auth/contractors/users/asha password=training123 token_policies=default
   ```

3. List the mounts and save both accessors in variables:

   ```bash
   vault auth list
   USERPASS_ACC=$(vault auth list -format=json | jq -r '."userpass/".accessor')
   CONTRACTORS_ACC=$(vault auth list -format=json | jq -r '."contractors/".accessor')
   echo "$USERPASS_ACC $CONTRACTORS_ACC"
   ```

   Both accessors start with `auth_userpass_`, but they are different: they are two separate mounts of the same type.

## Create the entity and its aliases

4. Create the entity `asha` and keep its ID:

   ```bash
   vault write identity/entity name=asha
   ENTITY_ID=$(vault read -field=id identity/entity/name/asha)
   echo "$ENTITY_ID"
   ```

   The first command prints the new entity's `id` and `name`. The variable holds the same ID.

5. Link the login on `userpass/` to the entity:

   ```bash
   vault write identity/entity-alias name=asha \
       canonical_id="$ENTITY_ID" mount_accessor="$USERPASS_ACC"
   ```

   You see the new alias `id` and its `canonical_id`, which is the entity ID. Asha's earlier logins had already created an entity for her automatically, with a name like `entity_1a2b3c4d`. Writing this alias moves her `userpass/` login to the new `asha` entity; the automatic entity stays behind with no aliases. That is expected.

6. Link the login on `contractors/` to the same entity:

   ```bash
   vault write identity/entity-alias name=asha \
       canonical_id="$ENTITY_ID" mount_accessor="$CONTRACTORS_ACC"
   ```

7. Check the entity's aliases:

   ```bash
   vault read -format=json identity/entity/name/asha | jq '.data.aliases[] | {name, mount_path}'
   ```

   Two objects: `asha` on `auth/userpass/` and `asha` on `auth/contractors/`. One entity, one alias per mount.

## Create the support group

8. Create an internal group `support` with the entity as a member and the `default` policy:

   ```bash
   vault write identity/group name=support type=internal \
       policies=default member_entity_ids="$ENTITY_ID"
   ```

9. Read it back:

   ```bash
   vault read identity/group/name/support
   ```

   Find `type` `internal`, `policies` `[default]` and the entity ID in `member_entity_ids`.

## Log in through each mount and compare

10. Log in through `userpass/` and look up the token:

    ```bash
    T1=$(vault login -token-only -method=userpass username=asha password=training123)
    VAULT_TOKEN=$T1 vault token lookup -format=json | jq '.data | {path, entity_id, policies, identity_policies}'
    ```

    `path` is `auth/userpass/login/asha`, `entity_id` matches `$ENTITY_ID`, and `identity_policies` is `["default"]`, which came from the `support` group.

11. Log in through `contractors/` and look up that token:

    ```bash
    T2=$(vault login -token-only -method=userpass -path=contractors username=asha password=training123)
    VAULT_TOKEN=$T2 vault token lookup -format=json | jq '.data | {path, entity_id, policies, identity_policies}'
    ```

    `path` is `auth/contractors/login/asha`, but `entity_id` is the same as in step 10. Two logins, one identity.

## Find them in the UI

12. Open `http://127.0.0.1:8200/ui` and sign in with **Method:** **Token** and **Token:** `root`.
13. Go to **Access control > Entities** (**Access > Entities** in Vault 1.19, the exam's version) and open `asha`. The **Aliases** tab lists the two aliases, one per mount. You may also see the automatically created `entity_...` entries from earlier logins.
14. Go to **Access control > Groups** (**Access > Groups** in Vault 1.19) and open `support`. Its members include the `asha` entity, and its policies include `default`.

If the menu names differ in your Vault version, look for Entities and Groups under the access or identity section, or check the current documentation.

## Check your work

- The tokens from steps 10 and 11 have the same `entity_id`.
- `vault read identity/group/name/support` lists the entity in `member_entity_ids`.

## Clean up

1. Disable the second mount. This also revokes the token from step 11:

   ```bash
   vault auth disable contractors
   unset T1 T2
   ```

2. Keep the entity `asha`, the group `support` and the first `userpass/` mount for the next labs. The entity keeps an alias that points at the disabled mount; it does no harm.
