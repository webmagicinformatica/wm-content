# Lab: Create a storage account, upload a blob, change its access tier and copy it with AzCopy

## Goal

Create a general-purpose v2 storage account, store a small file as a blob, move it to the Cool access tier, and copy it to a second container with AzCopy using your Microsoft Entra sign-in instead of account keys.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash).
- **Time:** about 20 minutes.
- **Cost:** a few kilobytes of data cost nothing measurable. The Cool tier has a 30-day minimum storage period, so deleting the blob earlier adds an early deletion charge, but for a tiny file it rounds to nothing. Delete the account when you finish.

## Before you start

You need `rg-az900-labs` and your region. On your computer, create a small text file named `hello.txt` with one line of text in it, for example `Hello from AZ-900`.

## Create the storage account

1. In the portal search bar, type `Storage accounts`, select **Storage accounts**, then **+ Create**.
2. On the **Basics** tab, enter:
   - **Subscription:** your subscription
   - **Resource group:** `rg-az900-labs`
   - **Storage account name:** a globally unique name of 3 to 24 lowercase letters and numbers, for example `staz900ab1234` (use your initials and some digits). It becomes part of the URL `https://<name>.blob.core.windows.net`.
   - **Region:** `<your-region>`
   - **Primary service** (if shown): **Azure Blob Storage or Azure Data Lake Storage Gen2**, or leave it empty
   - **Performance:** **Standard**
   - **Redundancy:** **Locally-redundant storage (LRS)**
3. Leave the other tabs at their defaults (the account is a Standard general-purpose v2 account with the Hot default tier and anonymous access off). Select **Review + create**, then **Create**.
4. When the deployment completes, select **Go to resource**.

In this guide, `<account>` means your storage account name.

## Create a private container and upload a file

5. In the account's left menu, select **Data storage > Containers**, then **+ Container** (or **+ Add container**).
6. Enter **Name:** `docs`. Leave **Anonymous access level** as **Private (no anonymous access)**. Select **Create**.
7. Open `docs` and select **Upload**. Select **Browse for files**, choose `hello.txt` and select **Upload**.
8. The blob `hello.txt` appears in the list with **Access tier** **Hot (Inferred)**: it uses the account's default tier.

## Change the blob's access tier

9. Select `hello.txt` to open it, then select **Change tier** on the toolbar.
10. Set **Access tier** to **Cool** and select **Save**.
11. On the blob's **Overview**, the **Access tier** field now shows **Cool**. Cool is for data you read rarely and keep for at least 30 days; it costs less to store and more to read than Hot.

## Give yourself data access and create a second container

Owner lets you manage the account, but reading and writing blob data with your Entra sign-in needs a data role.

12. Go back to the storage account and select **Access control (IAM)**, then **+ Add > Add role assignment**.
13. On the **Role** tab, search for `Storage Blob Data Contributor`, select it and select **Next**.
14. On the **Members** tab, keep **User, group, or service principal**, select **+ Select members**, choose your own account and select **Select**.
15. Select **Review + assign**, then **Review + assign** again. Role assignments can take a few minutes to apply.
16. While you wait, open **Containers** again and create a second container: **Name:** `backup`, **Anonymous access level:** **Private (no anonymous access)**, then **Create**.

## Copy the blob with AzCopy in Cloud Shell

17. Open **Cloud Shell** (the `>_` icon) in **Bash**.
18. Tell AzCopy to use your Cloud Shell sign-in, and set your account name (replace `<account>`):

```bash
export AZCOPY_AUTO_LOGIN_TYPE=AZCLI
ACCOUNT=<account>
```

19. Copy the blob from `docs` to `backup`:

```bash
azcopy copy "https://$ACCOUNT.blob.core.windows.net/docs/hello.txt" "https://$ACCOUNT.blob.core.windows.net/backup/hello.txt"
```

AzCopy prints a job summary ending with **Final Job Status: Completed** and **Number of File Transfers Completed: 1**. If it reports a 403 (authorization) error, the role assignment has not applied yet: wait a few minutes and run it again.

20. List both containers with your sign-in:

```bash
az storage blob list --account-name "$ACCOUNT" --container-name docs --auth-mode login --output table
az storage blob list --account-name "$ACCOUNT" --container-name backup --auth-mode login --output table
```

Each table shows `hello.txt` with its **Blob Tier**. The original in `docs` is `Cool`. AzCopy keeps the source's access tier by default, so the copy is usually `Cool` too.

## Check your work

- The `docs` container holds `hello.txt` with access tier **Cool**.
- The `backup` container holds a copy of `hello.txt`.

## Clean up

1. Open the storage account's **Overview** and select **Delete**.
2. Type the account name to confirm and select **Delete**. The role assignment on the account goes with it.

A few kilobytes cost nothing measurable, but deleting the account keeps things tidy. Don't share SAS URLs from this or any account: they grant access to anyone who has them. Keep `rg-az900-labs` for the next labs.
