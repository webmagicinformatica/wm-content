# Lab: Lock down user consent and give an app a managed identity instead of a secret

**Goal:** stop users consenting to risky apps, route their requests to an admin, and show how a managed identity gets access to storage without any secret.

**Where and cost:** the Microsoft Entra admin center and Azure Cloud Shell (Bash), in a test tenant and your lab subscription. About 25 minutes. Consent settings and managed identities are free; a nearly empty storage account costs a fraction of a cent.

**Before you start:** you are Global Administrator (or Privileged Role Administrator) in a test tenant, and Owner of the lab subscription with `rg-sc500-labs`. Note your tenant's current user consent setting so that you can restore it.

## Limit user consent

1. Open the [Microsoft Entra admin center](https://entra.microsoft.com) and go to **Entra ID > Enterprise apps > Consent and permissions > User consent settings**.
2. Under **User consent for applications**, select **Allow user consent for apps from verified publishers, for selected permissions (Recommended)**. Select **Save**.

## Classify low-impact permissions

3. Select **Permission classifications** in the left menu, then **+ Add permissions**.
4. Choose **Microsoft Graph**, then select the delegated permissions `openid`, `profile`, `email`, `offline_access` and `User.Read`. Select **Add permissions**.

Users can now consent only to apps from verified publishers that ask for these low-impact permissions. Anything else needs an admin.

## Turn on the admin consent workflow

5. Go to **Entra ID > Enterprise apps > Consent and permissions > Admin consent settings**.
6. Set **Users can request admin consent to apps they are unable to consent to** to **Yes**.
7. Under **Who can review admin consent requests**, select **Add users** and add yourself.
8. Leave the notification and expiry settings at their defaults and select **Save**.

Reviewers can approve or deny requests, but the setting gives them no extra permissions: to grant tenant-wide consent they still need a role such as Cloud Application Administrator.

## Look at the secret you will avoid

9. Go to **Entra ID > App registrations > New registration**. **Name:** `sc500-demo-app`, **Supported account types:** **Single tenant only**. Select **Register**.
10. Open **Certificates & secrets > Client secrets** and select **+ New client secret** just to read the **Expires** options, then select **Cancel**. Do not create a secret. A secret is a password that expires, can leak, and must be rotated: a managed identity avoids all three for code that runs in Azure.

## Create a managed identity and a storage account

11. Open [Azure Cloud Shell](https://shell.azure.com) in Bash and create the identity:

    ```bash
    az identity create --resource-group rg-sc500-labs --name id-sc500-demo
    PRINCIPAL_ID=$(az identity show -g rg-sc500-labs -n id-sc500-demo --query principalId -o tsv)
    echo $PRINCIPAL_ID
    ```

    The last command prints a GUID: the identity's service principal object ID.

12. Create a storage account that refuses account keys. Storage account names must be 3 to 24 lowercase letters and numbers and unique across Azure, so the command adds a random suffix:

    ```bash
    SA=stsc500demo$RANDOM
    az storage account create -g rg-sc500-labs -n $SA -l eastus \
      --sku Standard_LRS --allow-shared-key-access false
    SA_ID=$(az storage account show -g rg-sc500-labs -n $SA --query id -o tsv)
    ```

## Grant the identity least-privilege access

13. Give the identity read access to blob data on this one account:

    ```bash
    az role assignment create --assignee-object-id $PRINCIPAL_ID \
      --assignee-principal-type ServicePrincipal \
      --role "Storage Blob Data Reader" --scope $SA_ID
    ```

    The output shows the role definition name and the scope ending in your storage account name.

14. List the role assignments on the account:

    ```bash
    az role assignment list --scope $SA_ID --output table
    ```

    You see a row for `id-sc500-demo` with the role `Storage Blob Data Reader`. Any app that runs with this identity (a VM, an App Service app or a function) can now read blobs without a key or a secret.

## Check your work

- **User consent settings** shows the verified-publishers option selected.
- **Admin consent settings** shows the request workflow on, with you as a reviewer.
- The role assignment list shows `id-sc500-demo` with **Storage Blob Data Reader** on the storage account.

## Clean up

1. Delete the storage account and the identity. If Cloud Shell restarted and `$SA` is empty, set it again from `az storage account list -g rg-sc500-labs --query "[?starts_with(name,'stsc500demo')].name" -o tsv`:

   ```bash
   az storage account delete -g rg-sc500-labs -n $SA --yes
   az identity delete -g rg-sc500-labs -n id-sc500-demo
   ```

2. In **App registrations**, delete `sc500-demo-app`.
3. If this is not a throwaway test tenant, set **User consent settings** and **Admin consent settings** back to your organization's previous choices.
