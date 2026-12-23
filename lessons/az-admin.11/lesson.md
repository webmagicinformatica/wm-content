# Access keys, shared access signatures and stored access policies

A partner needs to upload files to one container for a week. A reporting tool needs read access to another container. And last month someone pasted a storage account key into a public chat. Azure Storage gives you several ways to grant access; choosing the right one, and knowing how to take it back, is a core administrator skill.

A simple picture helps: an **account key** is the master key to the building, a **SAS** is a visitor badge with an expiry time, and a **stored access policy** is the visitor list at the front desk: cross a name off and the badge stops working.

## Access keys

Every storage account has **two access keys** (key1 and key2). A key gives **full access** to all data in the account through **Shared Key** authorization, and it is used to sign service and account SAS tokens.

**Rotate without downtime** by using the two keys in turn:

1. Point applications to **key2** (ideally they read it from **Azure Key Vault**).
2. **Regenerate key1**.
3. Later, point applications to the new key1 and regenerate key2.

```bash
az storage account keys renew -g rg-data -n stcontoso --key primary
```

A **key expiration policy** on the account sets a rotation interval, so overdue keys are flagged. Best of all, **disallow Shared Key authorization** (`allowSharedKeyAccess false`): keys, account SAS and service SAS stop working, and every request must use **Microsoft Entra ID**.

## Shared access signatures

A SAS is a token appended to a URL that grants limited access for a limited time:

| Type | Signed with | Scope |
|---|---|---|
| **User delegation SAS** | A user delegation key from **Microsoft Entra** credentials | Blob Storage (and Data Lake Storage) only; **recommended** |
| **Service SAS** | An account key | One service (blobs, files, queues or tables) |
| **Account SAS** | An account key | One or more services, including service-level operations |

Important parameters: **signed permissions** (`sp`, such as `r` read, `w` write, `l` list, `d` delete), **start** and **expiry** (`st`, `se`), allowed **IP range** (`sip`), **HTTPS only** (`spr`), and for account SAS the services and resource types. The `sig` is the signature: anyone with the full URL has the access, so treat it like a password.

```text
https://stcontoso.blob.core.windows.net/uploads?sv=...&sp=w&st=2026-12-01T00:00Z&se=2026-12-08T00:00Z&spr=https&sig=...
```

A **SAS expiration policy** on the account sets a recommended maximum lifetime and flags SAS tokens that exceed it.

## Stored access policies

A **stored access policy** is defined on a **container, file share, queue or table**, with up to **five** per resource. A **service SAS** can reference it, and then takes its permissions and expiry from the policy. To revoke every SAS that uses it, **change or delete the policy**.

```bash
az storage container policy create --container-name uploads --name partner-week \
  --permissions w --expiry 2026-12-08T00:00Z --account-name stcontoso --auth-mode key
az storage blob generate-sas --container-name uploads --name report.csv \
  --policy-name partner-week --account-name stcontoso -o tsv
```

## Revoking access

| Access was granted by | Revoke it by |
|---|---|
| A service SAS linked to a stored access policy | Deleting or changing the policy |
| An ad hoc service or account SAS | **Regenerating the key** that signed it (which breaks everything else using that key) |
| A user delegation SAS | Revoking the user delegation keys, or removing the user's role |
| Microsoft Entra authorization | Removing the role assignment |

This table is why the safest choices are **Microsoft Entra roles** (such as Storage Blob Data Reader) for people and apps, a **user delegation SAS** when a token is needed, and **stored access policies** when you must use a service SAS.

## Worked example

The partner gets a **service SAS** with write-only permission on `uploads`, linked to the stored access policy **partner-week**. The reporting tool uses its **managed identity** with **Storage Blob Data Reader**. After the leaked key, both keys are regenerated in turn, the connection string moves into Key Vault, and Shared Key authorization is disabled on a new account that only uses Microsoft Entra ID.

## Try it

1. Create a container, upload a small file to it, and create a stored access policy with read and list permissions (as above, with `--permissions rl`).
2. Generate a SAS for a blob that references the policy and download the blob with `curl`.
3. Delete the policy, wait about 30 seconds for the change to apply, and run the same `curl`: it now returns 403.
4. Clean up: delete the container or the test account.

## Exam tips

- To revoke an ad hoc SAS, you must **regenerate the signing key**; a stored access policy avoids that.
- **User delegation SAS** is signed with Microsoft Entra credentials and is the recommended SAS for blobs.
- Stored access policies work with **service SAS** only, up to five per container, share, queue or table.
- Rotate keys one at a time so applications keep working.
- Disabling Shared Key forces Microsoft Entra authorization and breaks key-signed SAS tokens.

## Key terms

- **Access key**: a key that gives full access to a storage account.
- **Shared access signature (SAS)**: a signed token granting limited, time-bound access.
- **User delegation key**: a key obtained with Microsoft Entra credentials to sign a user delegation SAS.
- **Stored access policy**: server-side permissions and expiry that a service SAS can reference.
- **Shared Key authorization**: authorizing requests with an account key.
