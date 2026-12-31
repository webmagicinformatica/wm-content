# Lab: Catch a malicious upload with Defender for Storage malware scanning

**Goal:** turn on Microsoft Defender for Storage for one storage account with on-upload malware scanning, upload the harmless EICAR test file, and follow the result: the blob's scan tag, the security alert and how you'd respond.

**Where and cost:** Azure Cloud Shell (Bash), the Azure portal and Microsoft Defender for Cloud, in your lab subscription. About 30 minutes. Defender for Storage is billed per storage account per month, prorated by the hour, plus a small charge per GB scanned; an hour on one account with two tiny files costs a few US cents. Turn it off and delete the account at the end.

**Before you start:** `rg-sc500-labs` exists and `Microsoft.Security` is registered (first lab). You did the storage lab of this section. You are Owner of the subscription.

## Create the account and a container

1. In Cloud Shell:

   ```bash
   RG=rg-sc500-labs
   SA=stsc500mal$RANDOM
   az storage account create -g $RG -n $SA -l eastus --sku Standard_LRS --allow-blob-public-access false
   SA_ID=$(az storage account show -g $RG -n $SA --query id -o tsv)
   ME=$(az ad signed-in-user show --query id -o tsv)
   az role assignment create --assignee-object-id $ME --assignee-principal-type User \
     --role "Storage Blob Data Owner" --scope $SA_ID
   az storage container create --account-name $SA -n uploads --auth-mode login
   echo $SA
   ```

   Storage Blob Data Owner (not Contributor) is needed to read blob index tags later.

## Turn on Defender for Storage for this account only

2. In the portal, open the storage account > **Security + networking > Microsoft Defender for Cloud**. Select **Enable on storage account** (the wording can be **Enable Defender for Storage**).
3. Open the settings and check that **On-upload malware scanning** is **On**, and set a monthly scanning cap per storage account (for example 10 GB) so scanning can never cost more than you expect. Leave **Sensitive data threat detection** at its default and save.

Enabling per account is useful for a lab or to protect only some accounts; in production you'd usually enable the plan for the whole subscription and exclude accounts you don't need. The plan can take a few minutes to start scanning.

## Upload a clean file and the EICAR test file

4. The EICAR string is a harmless test file that every antimalware engine detects. Write it and a clean file, then upload both:

   ```bash
   printf '%s' 'X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*' > eicar.txt
   echo "quarterly report" > clean.txt
   az storage blob upload --account-name $SA -c uploads -f clean.txt -n clean.txt --auth-mode login
   az storage blob upload --account-name $SA -c uploads -f eicar.txt -n eicar.txt --auth-mode login
   ```

   If Cloud Shell or your browser's antimalware removes `eicar.txt`, that's the file being detected locally; create it again just before the upload.

## Read the scan results

5. Wait a minute, then read the index tags that malware scanning writes on each blob:

   ```bash
   az storage blob tag list --account-name $SA -c uploads -n clean.txt --auth-mode login
   az storage blob tag list --account-name $SA -c uploads -n eicar.txt --auth-mode login
   ```

   Expected: `Malware Scanning scan result` is `No threats found` for `clean.txt` and `Malicious` for `eicar.txt`, each with a `Malware Scanning scan time UTC` tag.
6. Open **Defender for Cloud > Security alerts**. Within a few minutes an alert like **Malicious file uploaded to storage account** appears for your account. Open it: it names the blob, the malware family (EICAR test file) and suggested actions.

## Plan the response

7. Scan results can drive automatic responses, so a malicious upload is never processed:
   - **Block access by tag:** an ABAC condition on the role assignment that lets apps read only blobs whose scan tag is `No threats found`.
   - **Soft delete or move the file:** a Logic App or Azure Function triggered by the Event Grid scan-result event or by the alert (Defender for Cloud **Workflow automation**).
   - In the account's Defender settings, look at **Send scan results to Event Grid topic** and **Soft delete malicious blobs** (if shown in your portal); these are the built-in options.
   Note which one you'd use for an upload portal that hands files to back-end processing.

## Check your work

- `eicar.txt` is tagged `Malicious` and `clean.txt` `No threats found`.
- **Security alerts** shows a malicious-file alert for your storage account.

## Clean up

8. In the storage account's **Microsoft Defender for Cloud** page, disable Defender for Storage (or delete the account, which also stops billing).
9. Delete the account and the local files:

   ```bash
   az storage account delete -g $RG -n $SA --yes
   rm -f eicar.txt clean.txt
   ```

10. Dismiss the alert in **Security alerts**.

## Troubleshooting

- **No index tags after five minutes:** check that on-upload malware scanning is on for this account, and that the account allows index tags (on hierarchical namespace accounts blob index tags are a preview you have to opt in to, and append and page blobs aren't scanned).
- **`AuthorizationPermissionMismatch` on upload or tag list:** the Storage Blob Data Owner role hasn't applied yet (wait a minute), or you assigned Contributor, which can't read index tags. You can also read the tags in the portal: open the blob > **Blob index tags**.
- **The tag says `Scan aborted` or `Scan timed out`:** retry the upload; the size cap may also stop scans once reached.
