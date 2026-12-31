# Lab: Revocable SAS with a stored access policy, and a storage firewall

**Goal:** create a shared access signature that you can revoke without rotating keys, by linking it to a stored access policy, and see the storage firewall block a request even when the caller has a valid identity and role.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. Costs well under a cent.

**Before you start:**

- Continue with the storage account and `data` container from the previous lab. In Cloud Shell, set the name again if needed: `NAME=<your account name>`.
- If you deleted the account, run steps 1 to 4 of the previous lab again to recreate it with the ten files.

## 1. Read an account key into a variable

Stored access policies and the SAS that uses them are signed with an account key. Keep the key in a shell variable only, never in a file or a chat:

```bash
KEY=$(az storage account keys list -n $NAME -g rg-az104-labs --query "[0].value" -o tsv)
```

The command prints nothing.

## 2. Create a stored access policy

The policy allows **read** and **list** until one day from now (in UTC):

```bash
EXPIRY=$(date -u -d '+1 day' '+%Y-%m-%dT%H:%MZ')
az storage container policy create --container-name data --name readonly \
  --permissions rl --expiry $EXPIRY --account-name $NAME --account-key $KEY
az storage container policy list --container-name data --account-name $NAME --account-key $KEY
```

The list shows `readonly` with permission `rl` and your expiry time. A container can hold up to five stored access policies.

## 3. Create a SAS that references the policy

```bash
SAS=$(az storage blob generate-sas --container-name data --name f1.txt \
  --policy-name readonly --account-name $NAME --account-key $KEY -o tsv)
echo $SAS
```

The token contains `si=readonly` (the policy name) and a signature, but no permissions or expiry of its own: those come from the policy.

## 4. Use the SAS

```bash
curl "https://$NAME.blob.core.windows.net/data/f1.txt?$SAS"
```

You see `hello 1`. Anyone with this URL could read the file, which is why SAS URLs are treated as secrets.

## 5. Revoke it by deleting the policy

```bash
az storage container policy delete --container-name data --name readonly \
  --account-name $NAME --account-key $KEY
sleep 30
curl -i "https://$NAME.blob.core.windows.net/data/f1.txt?$SAS"
```

The response starts with `HTTP/1.1 403` and the error code **AuthenticationFailed**: the SAS points to a policy that no longer exists. Policy changes can take up to about 30 seconds to apply, which is why the command waits. You revoked access without rotating the account key, so every other app using that key keeps working.

## 6. Turn on the storage firewall

1. In the portal, open the storage account and choose **Security + networking > Networking**.
2. Under **Public network access**, choose **Manage**, then **Enable** and **Enabled from selected networks**.
3. Under the IPv4 addresses, tick **Add your client IPv4 address**. This is your browser's address, not Cloud Shell's.
4. Choose **Save** and wait a minute or two for the change to apply.

## 7. See the firewall block Cloud Shell

Cloud Shell runs in Azure with a different public IP address from your browser. In Cloud Shell, run:

```bash
az storage blob list --account-name $NAME -c data --auth-mode login -o table
```

It fails with **AuthorizationFailure** ("This request is not authorized to perform this operation"). You still have the Storage Blob Data Contributor role: the network rule blocks the request before your role is even considered. In the portal, browsing the container from your own browser still works, because your IP is allowed.

## 8. Open the firewall again

1. Back on **Networking**, choose **Manage** again, then **Enable** and **Enabled from all networks**.
2. Choose **Save**. After a minute, run the `az storage blob list` command again and see the ten blobs.

## Check your work

- The SAS returned `hello 1` before you deleted the policy and **403** after.
- The firewall blocked the Cloud Shell request with **AuthorizationFailure**.

## Clean up

Clear the key from your session with `unset KEY SAS`. Keep the account for the next lab, or delete it if you are stopping here:

```bash
az storage account delete -n $NAME -g rg-az104-labs --yes
```
