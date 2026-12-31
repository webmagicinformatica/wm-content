# Lab: Watch TTLs expire and renew a token

**Goal:** See with your own eyes how a renewal is capped by an explicit max TTL, how a periodic token goes back to its period at every renewal, what happens when a token expires, and how to look up and revoke a token by its accessor.

**Where and cost:** Your own computer or a free GitHub Codespace, with the Vault dev server `vault-lab` in Docker. Time: about 12 minutes, most of it waiting for clocks to run down. Cost: nothing. Token TTLs have no UI view, so this lab uses the CLI and one `curl` call.

**Before you start:**

- Continue in the same terminal setup as the lab "Create service and batch tokens and read the lookup": `vault-lab` is running and the `octo-app` policy exists.
- Point the CLI at the dev server as root:

  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  vault policy read octo-app
  ```

  If the policy is missing because you restarted the dev server, re-run the policy command from "Lab: Write a least-privilege policy for octo-app".
- Keep a second window or a clock handy: some steps ask you to wait.

## Create a token with an explicit max TTL

1. Create a token that starts with a 2 minute TTL and can never live longer than 5 minutes in total:

   ```bash
   T1=$(vault token create -policy=octo-app -ttl=2m -explicit-max-ttl=5m -field=token)
   date
   ```

   Note the time `date` prints: the token must be gone 5 minutes after it.

2. Look it up:

   ```bash
   vault token lookup "$T1" | grep -E '^(ttl|creation_ttl|explicit_max_ttl)'
   ```

   Expected: `creation_ttl` `2m`, `explicit_max_ttl` `5m`, and `ttl` just under `2m`.

## Renew it and hit the cap

3. Wait about 90 seconds, so that less than 4 minutes are left before the 5 minute limit:

   ```bash
   sleep 90
   ```

4. Ask for 4 more minutes:

   ```bash
   vault token renew -increment=4m "$T1"
   ```

   Expected: the renewal succeeds, but `token_duration` is about `3m30s`, not `4m`, and Vault prints a warning that the TTL of "4m" exceeded the effective max_ttl and is capped. Renewal never goes past the explicit max TTL.

5. Confirm with a lookup:

   ```bash
   vault token lookup "$T1" | grep -E '^(ttl|expire_time)'
   ```

   `expire_time` is now about 5 minutes after the time you noted in step 1.

## Create a periodic token and renew it

6. Create a periodic token with a 2 minute period (root may do this; other tokens need `sudo` on `auth/token/create` or a token role):

   ```bash
   P=$(vault token create -policy=octo-app -period=2m -field=token)
   vault token lookup "$P" | grep -E '^(period|ttl|explicit_max_ttl)'
   ```

   Expected: `period` `2m`, `ttl` just under `2m`, `explicit_max_ttl` `0s`.

7. Wait 30 seconds, check the TTL, then renew with no increment:

   ```bash
   sleep 30
   vault token lookup "$P" | grep '^ttl'
   vault token renew "$P" | grep token_duration
   ```

   Expected: the lookup shows about `1m30s` left; after the renewal, `token_duration` is back to `2m`.

8. Do it once more:

   ```bash
   sleep 30
   vault token renew "$P" | grep token_duration
   ```

   Expected: `2m` again. Each renewal resets the TTL to the period, and there is no max TTL, so this could go on for as long as you keep renewing in time.

## Look up and revoke the periodic token by its accessor

9. Do this step and the next two straight away: the periodic token lasts only 2 minutes after its last renewal. If it has expired, create it again with step 6. Get the periodic token's accessor:

    ```bash
    ACC=$(vault token lookup -format=json "$P" | jq -r .data.accessor)
    echo "$ACC"
    ```

    Expected: a random string, different from the token and without an `hvs.` prefix.

10. Look the token up by accessor, first with the CLI and then with `curl`:

    ```bash
    vault token lookup -accessor "$ACC"

    curl --silent --header "X-Vault-Token: $VAULT_TOKEN" \
         --request POST --data "{\"accessor\": \"$ACC\"}" \
         $VAULT_ADDR/v1/auth/token/lookup-accessor | jq '.data | {id, period, ttl, policies}'
    ```

    Expected: the same properties as a normal lookup (`period` `2m` from the CLI, `120` seconds in the JSON, and `policies` with `octo-app`), but the token ID is hidden: `n/a` in the CLI and an empty `id` in the JSON. An accessor never reveals the token.

11. Revoke the token by its accessor:

    ```bash
    vault token revoke -accessor "$ACC"
    vault token lookup "$P"
    ```

    Expected: `Success! Revoked token (if it existed)`, and then an error from the lookup: the periodic token is gone, even though you never used the token itself to revoke it.

## Let the first token expire

12. Check how long `T1` has left, and wait until it reaches zero (if this already fails, `T1` has expired: that is the expected result):

    ```bash
    vault token lookup "$T1" | grep '^ttl'
    ```

    Wait for that time (for example `sleep 100` if it shows `1m40s`), then look it up again:

    ```bash
    vault token lookup "$T1"
    ```

    Expected: an error, because the token was revoked when it expired. Vault doesn't keep expired tokens.

## Check your work

You are done when you have seen all three:

- A renewal asking for `4m` that was capped below `4m` by the `5m` explicit max TTL, and the token gone after 5 minutes.
- A periodic token whose TTL went back to `2m` at each renewal.
- A token looked up and revoked using only its accessor.

## Clean up

Nothing else to clean up: the tokens are expired or revoked. Keep the `vault-lab` container and the `octo-app` and `token-maker` policies for the next lab.
