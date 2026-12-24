# Lab: Harden a Key Vault: RBAC, purge protection, firewall and a key rotation policy

**Goal:** create a Key Vault that follows current guidance: Azure RBAC for data access, purge protection, a secret with an expiry date, a key that rotates itself, and a firewall that denies by default.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 25 minutes. A Standard vault has no monthly fee; the few operations in this lab cost a fraction of a cent.

**Before you start:** `rg-sc500-labs` exists and the `Microsoft.KeyVault` provider is registered (first lab). You are Owner of the subscription.

## Create the vault

1. Open Cloud Shell in Bash. Vault names must be 3 to 24 characters and unique across Azure:

   ```bash
   KV=kv-sc500-$RANDOM
   az keyvault create -g rg-sc500-labs -n $KV -l eastus \
     --enable-rbac-authorization true \
     --enable-purge-protection true \
     --retention-days 7
   KV_ID=$(az keyvault show -n $KV --query id -o tsv)
   echo $KV
   ```

   In the output, `enableRbacAuthorization` and `enablePurgeProtection` are `true`, and `softDeleteRetentionInDays` is `7`. Purge protection cannot be turned off later.

## Give yourself data-plane roles

2. Being Owner lets you manage the vault, but not read its contents. Assign two data-plane roles to yourself:

   ```bash
   ME=$(az ad signed-in-user show --query id -o tsv)
   az role assignment create --assignee $ME --role "Key Vault Secrets Officer" --scope $KV_ID
   az role assignment create --assignee $ME --role "Key Vault Crypto Officer" --scope $KV_ID
   ```

   Role assignments can take a minute or two to apply. If the next step returns `Forbidden`, wait and try again.

## Add a secret with an expiry date

3. Create a secret that expires in 30 days:

   ```bash
   az keyvault secret set --vault-name $KV -n db-password \
     --value 'Lab-Only-123!' \
     --expires $(date -u -d '+30 days' +%Y-%m-%dT%H:%M:%SZ)
   ```

   The output's `attributes.expires` shows the date 30 days from today.

## Create a key with a rotation policy

4. Create an RSA key:

   ```bash
   az keyvault key create --vault-name $KV -n cmk-sc500 --kty RSA --size 2048
   ```

5. Write the rotation policy. It rotates the key 90 days after each version is created, notifies 30 days before expiry, and gives each new version a one-year expiry:

   ```bash
   cat > rotation-policy.json <<'EOF'
   {
     "lifetimeActions": [
       { "trigger": { "timeAfterCreate": "P90D" }, "action": { "type": "Rotate" } },
       { "trigger": { "timeBeforeExpiry": "P30D" }, "action": { "type": "Notify" } }
     ],
     "attributes": { "expiryTime": "P1Y" }
   }
   EOF
   az keyvault key rotation-policy update --vault-name $KV -n cmk-sc500 --value rotation-policy.json
   ```

   The output repeats the two lifetime actions.

6. Check the policy with `az keyvault key rotation-policy show --vault-name $KV -n cmk-sc500`. In the portal, the key's **Rotation policy** page shows the same settings.

## Restrict the firewall

7. Cloud Shell runs in Azure, so its public IP address is not the same as your browser's. Find both. Open a site such as `https://whatismyip.com` in your browser to get the browser's address, and run this in Cloud Shell to get Cloud Shell's:

   ```bash
   CS_IP=$(curl -s https://api.ipify.org); echo $CS_IP
   ```

8. Deny by default, keep the trusted-services exception, and allow both addresses:

   ```bash
   az keyvault update -n $KV --default-action Deny --bypass AzureServices
   az keyvault network-rule add -n $KV --ip-address $CS_IP
   az keyvault network-rule add -n $KV --ip-address <your browser IP>
   ```

   Cloud Shell's address can change when a new session starts. If a later command returns `ForbiddenByFirewall`, add the new address.

9. In the portal, open the vault and go to **Settings > Networking > Firewalls and virtual networks**. Check that **Allow public access from specific virtual networks and IP addresses** is selected, your addresses are listed, and **Allow trusted Microsoft services to bypass this firewall** is ticked.

## Delete and recover a secret

10. Delete the secret, list it in the soft-deleted state, then recover it:

    ```bash
    az keyvault secret delete --vault-name $KV -n db-password
    az keyvault secret list-deleted --vault-name $KV --output table
    az keyvault secret recover --vault-name $KV -n db-password
    ```

11. After a few seconds, `az keyvault secret show --vault-name $KV -n db-password --query value -o tsv` prints the value again. Because purge protection is on, nobody could have purged the secret during the 7-day retention period.

## Check your work

- The vault's **Overview** or **Properties** shows **Azure role-based access control** as the permission model and purge protection enabled.
- The `cmk-sc500` key shows its rotation policy (rotate after 90 days, notify 30 days before expiry).
- **Networking** shows the default action Deny, your IP addresses allowed, and the trusted services exception on.
- `db-password` exists again after recovery.

## Clean up

1. Delete the vault:

   ```bash
   az keyvault delete -n $KV
   ```

2. With purge protection on, the vault stays soft-deleted for 7 days and then disappears on its own; you cannot purge it sooner, and its name stays reserved until then. A soft-deleted vault costs nothing.
3. Keep `rg-sc500-labs`. A later lab about App Service creates a new vault, so you do not need to keep this one.
