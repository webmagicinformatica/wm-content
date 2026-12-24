# Lab: Host a static web page in Azure Blob Storage

## Goal

Create a storage account, turn on its static website feature, upload one HTML page and open it from the web. On the way you see object storage in practice: a container, a blob, its URL and its access tier.

## Where and cost

- **Where:** your own Azure account (a free account works), in the Azure portal in your browser.
- **Time:** about 20 minutes.
- **Cost:** a few kilobytes of storage and a handful of requests cost a tiny fraction of a cent and are covered by free account credit. Delete the storage account at the end.

## Before you start

Use the resource group `rg-cloudfund` from the earlier lab (create it if you skipped that lab: search **Resource groups** > **+ Create**).

## 1. Create a storage account

1. In the Azure portal, search `Storage accounts` and select **+ Create**.
2. On the **Basics** tab:
   - **Subscription:** your subscription
   - **Resource group:** `rg-cloudfund`
   - **Storage account name:** a globally unique name of 3 to 24 lowercase letters and digits, for example `cloudfundweb` followed by your initials and a number, such as `cloudfundwebak42`
   - **Region:** the region near you that you used before
   - **Primary service** (if shown): **Azure Blob Storage or Azure Data Lake Storage Gen 2**
   - **Performance:** **Standard**
   - **Redundancy:** **Locally-redundant storage (LRS)**
3. Leave the other tabs at their defaults and select **Review + create**, then **Create**.
4. When the deployment finishes, select **Go to resource**.

## 2. Turn on the static website

5. In the storage account's left menu, open **Data management > Static website**.
6. Set **Static website** to **Enabled**.
7. **Index document name:** `index.html`. Leave the error document empty.
8. Select **Save**. The page now shows a **Primary endpoint** such as `https://cloudfundwebak42.z29.web.core.windows.net/`. Copy it. Azure also created a container named `$web`.

## 3. Upload a page

9. On your computer, create a file named `index.html` in a text editor with this content:

```html
<!DOCTYPE html>
<html lang="en">
  <head><meta charset="utf-8"><title>My cloud page</title></head>
  <body>
    <h1>Hello from object storage</h1>
    <p>This page is a blob in an Azure storage account.</p>
  </body>
</html>
```

10. In the storage account, open **Data storage > Containers** and select the `$web` container.
11. Select **Upload**, choose your `index.html` and select **Upload**. Make sure the file name is exactly `index.html`.

## 4. Open it and look at the blob

12. Open the primary endpoint URL in a new browser tab. Your heading and sentence appear. No web server was created: the storage service serves the file.
13. Back in the `$web` container, select `index.html`. On its **Overview**, look at:
    - **URL**: the blob's own address.
    - **Access tier**: for example **Hot (Inferred)**, inherited from the account's default tier.
    - **Content type**: `text/html`, set from the file name.
14. Optional: on the storage account's **Overview**, find **Access tier** (default Hot) and think about which tier you would choose for old backups instead.

If you prefer a command line, the same can be done in Azure Cloud Shell (Bash):

```bash
az storage blob service-properties update --account-name <account-name> --static-website --index-document index.html --auth-mode login
az storage blob upload --account-name <account-name> --container-name '$web' --file index.html --name index.html --auth-mode login
```

(Uploading with `--auth-mode login` needs the **Storage Blob Data Contributor** role on the account; the portal upload above works without it.)

## Check your work

Your page loads from the static website endpoint, and you can name the blob's access tier.

## Clean up

Delete the storage account: on its **Overview** select **Delete**, type the name to confirm and select **Delete**. If you are finished with all Azure labs, delete the whole resource group `rg-cloudfund` instead; the next Azure lab creates what it needs in it again.
