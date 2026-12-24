# Lab: Require sign-in on an App Service app, restrict access and use a Key Vault reference

**Goal:** harden an App Service web app: HTTPS only with TLS 1.2, no basic-auth publishing, a secret read from Key Vault through a managed identity, sign-in with Microsoft Entra ID, and access restricted to your own IP.

**Where and cost:** Azure Cloud Shell (Bash) and the Azure portal, in your lab subscription. About 30 minutes. A B1 App Service plan bills by the hour while it exists (check the current pricing page); delete it the same day. The vault costs a fraction of a cent.

**Before you start:** `rg-sc500-labs` exists and you are Owner of the subscription. You need a second device, such as a phone on mobile data, to test the access restriction.

## Create the app

1. Open Cloud Shell in Bash and create a Linux plan and a web app:

   ```bash
   RG=rg-sc500-labs
   APP=app-sc500-$RANDOM
   az appservice plan create -g $RG -n plan-sc500 -l eastus --is-linux --sku B1
   az webapp create -g $RG -p plan-sc500 -n $APP --runtime "NODE:22-lts"
   echo https://$APP.azurewebsites.net
   ```

   Open the URL: you see the default App Service page.

## Harden transport and publishing

2. Turn on HTTPS only, require TLS 1.2 and disable FTP:

   ```bash
   az webapp update -g $RG -n $APP --https-only true
   az webapp config set -g $RG -n $APP --min-tls-version 1.2 --ftps-state Disabled
   ```

3. Turn off basic-auth publishing credentials for FTP and for the SCM (Kudu) site:

   ```bash
   for p in ftp scm; do
     az resource update -g $RG --namespace Microsoft.Web --resource-type basicPublishingCredentialsPolicies \
       --parent sites/$APP --name $p --set properties.allow=false
   done
   ```

   Each command returns `"allow": false`. Deployments now need a Microsoft Entra identity instead of a shared username and password.

## Store a secret in Key Vault

4. Create a vault with Azure RBAC and a secret:

   ```bash
   KV=kv-sc500app-$RANDOM
   az keyvault create -g $RG -n $KV -l eastus --enable-rbac-authorization true
   KV_ID=$(az keyvault show -n $KV --query id -o tsv)
   ME=$(az ad signed-in-user show --query id -o tsv)
   az role assignment create --assignee $ME --role "Key Vault Secrets Officer" --scope $KV_ID
   ```

   Wait a minute for the role, then:

   ```bash
   SECRET_URI=$(az keyvault secret set --vault-name $KV -n db-password --value 'Lab-Only-123!' --query id -o tsv)
   echo $SECRET_URI
   ```

## Give the app an identity and a reference

5. Turn on the app's system-assigned managed identity and let it read secrets:

   ```bash
   APP_PID=$(az webapp identity assign -g $RG -n $APP --query principalId -o tsv)
   az role assignment create --assignee-object-id $APP_PID --assignee-principal-type ServicePrincipal \
     --role "Key Vault Secrets User" --scope $KV_ID
   ```

6. Add an app setting that points at the secret instead of holding it:

   ```bash
   az webapp config appsettings set -g $RG -n $APP \
     --settings "DB_PASSWORD=@Microsoft.KeyVault(SecretUri=$SECRET_URI)"
   ```

7. In the portal, open the app's **Settings > Environment variables**. Next to `DB_PASSWORD`, the **Source** column shows **Key vault Reference** with a green tick. If it shows an error, wait a minute for the role assignment and select **Refresh**.

## Require sign-in

8. Open **Settings > Authentication > Add identity provider**.
9. **Identity provider:** Microsoft. **App registration type:** Create new app registration, with the suggested name. **Supported account types:** Current tenant - Single tenant. Under **App Service authentication settings**, choose **Require authentication** and **Unauthenticated requests:** HTTP 302 Found redirect. Select **Add**.
10. Open the app's URL in a private browser window. You are sent to the Microsoft sign-in page; after signing in and accepting the permissions, you see the app.

## Restrict access by IP

11. Find your public IP address from a site such as `https://whatismyip.com`. Open **Settings > Networking > Public network access** (or **Access restriction**), select **+ Add** under **Site access and rules**: **Name:** `allow-me`, **Action:** Allow, **Priority:** `100`, **Type:** IPv4, **IP Address Block:** `<your IP>/32`. Select **Add rule**, then **Save**.

    The CLI equivalent:

    ```bash
    az webapp config access-restriction add -g $RG -n $APP --rule-name allow-me \
      --action Allow --ip-address <your IP>/32 --priority 100
    ```

12. Check that **Unmatched rule action** is **Deny**. Once a rule exists, all other sources are denied.
13. Open the URL from your phone on mobile data, not Wi-Fi: you get **403 Forbidden**. From your computer it still works.

## Check your work

- Browsing the app asks you to sign in.
- `DB_PASSWORD` shows a resolved Key Vault reference.
- `az resource show -g $RG --namespace Microsoft.Web --resource-type basicPublishingCredentialsPolicies --parent sites/$APP --name scm --query properties.allow` prints `false`.
- Requests from another IP address get 403.

## Clean up

If Cloud Shell has restarted, set `RG`, `APP` and `KV` again (the app and vault names are on their resource pages).

1. Delete the web app and the plan, which bills by the hour:

   ```bash
   az webapp delete -g $RG -n $APP
   az appservice plan delete -g $RG -n plan-sc500 --yes
   ```

2. Delete the vault with `az keyvault delete -n $KV`, then remove it from soft delete with `az keyvault purge -n $KV` (it has no purge protection), or keep it if you want to practise more.
3. In **Entra ID > App registrations**, delete the registration that the Authentication page created (it has the app's name).
