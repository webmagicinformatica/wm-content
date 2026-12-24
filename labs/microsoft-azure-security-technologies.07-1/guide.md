# Lab: Lock down a storage account to Microsoft Entra ID and issue a user delegation SAS

**Goal:** build a storage account that accepts only Microsoft Entra ID authorization, share a file safely with a user delegation SAS, revoke it, and restrict the firewall.

**Where and cost:** Azure Cloud Shell (Bash) and a browser, in your lab subscription. About 25 minutes. A storage account holding one small file costs a fraction of a cent.

**Before you start:** `rg-sc500-labs` exists and you are Owner of the subscription.

## Create a hardened account

1. Open Cloud Shell in Bash and create the account:

   ```bash
   SA=stsc500ent$RANDOM
   az storage account create -g rg-sc500-labs -n $SA -l eastus --sku Standard_LRS \
     --min-tls-version TLS1_2 \
     --allow-blob-public-access false \
     --allow-shared-key-access false
   SA_ID=$(az storage account show -g rg-sc500-labs -n $SA --query id -o tsv)
   ```

   Public network access stays on for now; the last part of the lab restricts it.

## Grant yourself data access

2. Owner manages the account but does not include blob data access. Assign a data role:

   ```bash
   ME=$(az ad signed-in-user show --query id -o tsv)
   az role assignment create --assignee $ME --role "Storage Blob Data Contributor" --scope $SA_ID
   ```

   Wait a minute or two for the assignment to apply.

## Upload with Entra ID authorization

3. Create a container and upload a file. `--auth-mode login` uses your Entra ID token instead of a key:

   ```bash
   az storage container create --account-name $SA -n docs --auth-mode login
   echo "SC-500 lab file" > hello.txt
   az storage blob upload --account-name $SA -c docs -n hello.txt -f hello.txt --auth-mode login
   ```

   If you get `AuthorizationPermissionMismatch`, the role assignment has not applied yet; wait and run the commands again.

## See Shared Key refused

4. Get a key from the control plane and try to use it on the data plane:

   ```bash
   KEY=$(az storage account keys list -g rg-sc500-labs -n $SA --query "[0].value" -o tsv)
   az storage blob list --account-name $SA -c docs --account-key $KEY --output table
   ```

   The request fails with `KeyBasedAuthenticationNotPermitted`. The keys still exist, but the account refuses any request signed with them, including account SAS and service SAS.

## Issue a user delegation SAS

5. Create a read-only SAS valid for one hour. It is signed with a user delegation key that Entra ID authorization obtains, not with an account key:

   ```bash
   EXPIRY=$(date -u -d '+1 hour' +%Y-%m-%dT%H:%MZ)
   URL=$(az storage blob generate-sas --account-name $SA -c docs -n hello.txt \
     --permissions r --expiry $EXPIRY --as-user --auth-mode login --full-uri -o tsv)
   echo $URL
   ```

   The URL contains `skoid=` and `sktid=`: the object ID and tenant of the identity that signed it.

6. Open the URL in a new browser tab. You see the text `SC-500 lab file`.

## Revoke the SAS

7. Revoke all user delegation keys on the account:

   ```bash
   az storage account revoke-delegation-keys -g rg-sc500-labs -n $SA
   ```

8. Refresh the browser tab. After a short delay, the request fails with an authentication error. Every user delegation SAS issued from this account stops working, which is why short expiry times matter.

## Restrict the firewall

9. Set the default action to Deny and allow only your browser's public address. Get it from a site such as `https://whatismyip.com`, then run:

   ```bash
   az storage account update -g rg-sc500-labs -n $SA --default-action Deny
   az storage account network-rule add -g rg-sc500-labs --account-name $SA --ip-address <your browser IP>
   ```

   IP rules accept only public addresses, and they don't apply to requests from Azure services in the same region as the account; those need a virtual network rule, a private endpoint or a resource instance rule. Management commands such as `az storage account delete` go through Azure Resource Manager, so the firewall doesn't block them.

10. In the portal, open the account's **Security + networking > Networking** page. **Public network access** shows **Enabled from selected networks** with your browser address listed.

## Check your work

- Uploads work with `--auth-mode login`.
- The request with `--account-key` fails with `KeyBasedAuthenticationNotPermitted`.
- The SAS URL worked until you revoked the delegation keys.
- The firewall's default action is Deny, with your browser address allowed.

## Clean up

Delete the storage account:

```bash
az storage account delete -g rg-sc500-labs -n $SA --yes
```
