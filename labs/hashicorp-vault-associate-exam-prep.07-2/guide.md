# Lab: Renew and revoke the database leases

**Goal:** Manage the leases behind octo-app's database users. You will look up a lease, renew it until it hits the role's `max_ttl`, revoke it, and then revoke every credential of the `readonly` role at once, checking in PostgreSQL each time.

**Where and cost:** Your own computer or a free GitHub Codespace, using the Vault dev server `vault-lab`, the PostgreSQL container `octo-db`, the `vault` CLI, the UI and `curl`. About 12 minutes. No cost.

**Before you start:**

- Continue with `octo-db`, the `database/` engine and the `readonly` role (`default_ttl=10m`, `max_ttl=30m`) from "Lab: Generate PostgreSQL credentials with the database secrets engine".
- Set the CLI variables:
  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  ```
- If you restarted the dev server, re-run the steps "Configure the database secrets engine" and "Create the readonly role" from that lab. If you also ran `rotate-root` there, first reset the admin password with `docker exec -it octo-db psql -U postgres -c "ALTER USER postgres PASSWORD 'rootpass';"` (a lab-only value).

## Look up a lease

1. The credentials from the previous lab may have expired, so read a fresh one and keep its lease ID and username in shell variables:
   ```bash
   vault read -format=json database/creds/readonly > ~/vault-lab/db-creds.json
   L=$(jq -r .lease_id ~/vault-lab/db-creds.json)
   U=$(jq -r .data.username ~/vault-lab/db-creds.json)
   echo "$L" "$U"
   ```
   You see a lease ID starting `database/creds/readonly/` and a username starting `v-token-readonly-`.
2. Look up the lease:
   ```bash
   vault lease lookup "$L"
   ```
   You see `id`, `issue_time`, `expire_time`, `last_renewal` (empty, because it was never renewed), `renewable` `true` and `ttl` a little under `10m`. Note the `ttl`.
3. (API) The same lookup over HTTP:
   ```bash
   curl --silent --header "X-Vault-Token: $VAULT_TOKEN" --request PUT \
     --data "{\"lease_id\": \"$L\"}" \
     $VAULT_ADDR/v1/sys/leases/lookup | jq .data
   ```
   The JSON shows the same fields, with `ttl` in seconds (about 600).
4. (UI) Open http://127.0.0.1:8200/ui signed in with the token `root`, choose **Access control** > **Leases** (**Access** > **Leases** in Vault 1.19) and look up the prefix `database/creds/readonly/`. Listing leases needs `sudo`, which the root token has. If your Vault version shows the menu differently, use the CLI instead:
   ```bash
   vault list sys/leases/lookup/database/creds/readonly
   ```
   The list shows the unique suffix of each live lease from this role.

## Renew up to the max TTL

5. Ask for 20 more minutes:
   ```bash
   vault lease renew -increment=20m "$L"
   ```
   The response shows the same `lease_id` with `lease_duration` `20m`. The increment counts from now, not from the old expiry.
6. Ask for an hour:
   ```bash
   vault lease renew -increment=1h "$L"
   ```
   Vault prints a warning that the TTL of "1h" exceeded the effective max_ttl and was capped, and `lease_duration` is just under `30m`: whatever is left of the role's 30-minute `max_ttl`, counted from when the credential was issued.
7. Run `vault lease lookup "$L"` again. `last_renewal` now has a time, and `expire_time` is about 30 minutes after `issue_time`. No renewal can move it further.

## Revoke one lease

8. Revoke it:
   ```bash
   vault lease revoke "$L"
   ```
   Vault reports that all revocation operations were queued successfully.
9. Check PostgreSQL for that user:
   ```bash
   docker exec octo-db psql -U postgres -c '\du' | grep "$U"
   ```
   No output: Vault dropped the user. `vault lease lookup "$L"` now fails with an `invalid lease` error.

## Revoke a whole role by prefix

10. Generate three more credentials:
    ```bash
    for i in 1 2 3; do vault read -field=username database/creds/readonly; echo; done
    ```
    You see three new `v-token-readonly-...` usernames.
11. Confirm they are in PostgreSQL:
    ```bash
    docker exec -it octo-db psql -U postgres -c '\du'
    ```
    The list shows `postgres` and the generated users, including any from the previous lab that have not expired.
12. Revoke every lease under the role's path. A prefix revoke needs a token with `sudo`; the root token has it:
    ```bash
    vault lease revoke -prefix database/creds/readonly
    ```
    Vault reports that all revocation operations were queued successfully.
13. Wait a few seconds and list the roles again:
    ```bash
    docker exec -it octo-db psql -U postgres -c '\du'
    ```
    Only `postgres` remains. `vault list sys/leases/lookup/database/creds/readonly` now reports that no value was found.

You won't run `-force` here: it removes leases from Vault even when the engine cannot drop the users, which can leave working accounts behind. Keep it for the case where the database is gone for good.

## Check your work

- Step 6 showed the lease capped just under 30 minutes, with a warning.
- After step 13, `\du` lists only `postgres`: every generated user is gone.

## Clean up

1. Stop and remove the database container:
   ```bash
   docker rm -f octo-db
   ```
2. Disable the engine:
   ```bash
   vault secrets disable database
   ```
   Disabling a secrets engine also revokes any leases still under it.
3. Remove the saved file and variables: `rm ~/vault-lab/db-creds.json` and `unset L U`.
4. Keep the dev server `vault-lab` and the `vault-net` network for the next labs.
