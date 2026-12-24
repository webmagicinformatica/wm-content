# Hardening storage accounts: Microsoft Entra authorization, Shared Key, anonymous access, TLS and customer-managed keys

A connection string with a storage account key turns up in an old build log. That key works for every container, every blob and every operation in the account, from anywhere, until someone rotates it. Shared Key authorization is the master key under the doormat. Microsoft Entra ID authorization gives each person and app their own key, which you can scope, audit and revoke. Hardening a storage account starts there.

## Authorization options, from best to worst

1. **Microsoft Entra ID with Azure RBAC data roles**: **Storage Blob Data Reader**, **Storage Blob Data Contributor** and **Storage Blob Data Owner** (and the queue, table and file equivalents). Add **ABAC conditions** to narrow a role, for example to one container or to blobs with a certain index tag. Apps use managed identities, so there's no secret at all.
2. **User delegation SAS**: a shared access signature signed with Microsoft Entra credentials rather than the account key. It's limited by the signer's own permissions and can be revoked by revoking the user delegation key.
3. **Account SAS, service SAS and Shared Key**: all signed with the **account key**. Anyone with the key has full access to the data.

To remove the weakest options, set **AllowSharedKeyAccess = false**. Requests signed with the account key, including account and service SAS, are then refused. Before switching it off, check logs for Shared Key use, because some tools and services still depend on it. Setting **Default to Microsoft Entra authorization in the Azure portal** makes the portal use your identity instead of the key.

## Anonymous (public) blob access

**AllowBlobPublicAccess = false** at account level blocks anonymous read access to every container, whatever the container setting says. New accounts **disallow** it by default. Defender for Cloud flags accounts that still allow it with **Storage account public access should be disallowed**.

## Transport and replication settings

- **Secure transfer required** (`supportsHttpsTrafficOnly`): refuses plain HTTP. It's on by default.
- **Minimum TLS version**: Azure Storage accepts only **TLS 1.2 and later** now that TLS 1.0 and 1.1 support has been retired. Set `minimumTlsVersion` to `TLS1_2` explicitly anyway: accounts created with the CLI, PowerShell or templates don't set it unless you do, and Azure Policy checks the property.
- **Cross-tenant replication**: object replication to an account in another Microsoft Entra tenant is **disabled by default** for new accounts. Keep it that way unless you need it, because it's a path for data to leave your tenant.

## Encryption at rest

Azure Storage encryption is **always on**, with AES-256. You choose who manages the key:

- **Microsoft-managed keys**: the default, nothing to manage.
- **Customer-managed keys (CMK)**: a key in **Azure Key Vault** or **Managed HSM** that you control and can revoke. The storage account reaches it through a **managed identity** (user-assigned works before the account exists) with the **Key Vault Crypto Service Encryption User** role. The vault needs **soft delete and purge protection**. Leave the key version out and the account uses the newest version automatically when the key rotates.
- **Infrastructure encryption**: a second layer of encryption at the infrastructure level, for double encryption. You choose it **when you create the account**; it can't be turned on later.
- **Encryption scopes**: different keys for different containers or blobs in one account, useful when several customers' data share an account.

If you disable or delete the CMK, the data becomes unreadable until access is restored. That is the point of holding the key yourself, and also the risk.

## Immutable storage

**Immutable storage** keeps blobs in a **WORM** (write once, read many) state:

- **Time-based retention**: blobs can't be changed or deleted until the retention period ends.
- **Legal hold**: blobs are protected until the hold is removed, with no end date.
- Set policies at **container level**, or at **version level** for individual blob versions.
- A **locked** time-based policy can't be deleted, and its retention can be extended but not shortened. Test unlocked first.

## Network perimeter, briefly

Authorization and encryption are half the job. The other half is limiting where requests can come from: the storage firewall and virtual network rules, **private endpoints**, and **network security perimeter**, which groups PaaS resources such as storage accounts and key vaults inside one logical boundary. Each deserves its own walkthrough; check the current documentation for which services network security perimeter supports.

## Checking at scale

Azure Policy built-ins audit or deny the same settings, for example **Storage accounts should prevent shared key access**, **Storage account public access should be disallowed**, **Secure transfer to storage accounts should be enabled** and the minimum TLS version policy. Defender for Cloud's storage recommendations use them, so findings show up in your secure score.

## Worked example

Contoso hardens `stcontosodata`. It first checks the logs for Shared Key requests and moves the last app to a managed identity with **Storage Blob Data Reader**. Then:

```bash
az storage account update -n stcontosodata -g rg-data \
  --allow-shared-key-access false \
  --allow-blob-public-access false

az storage account update -n stcontosodata -g rg-data \
  --min-tls-version TLS1_2 --https-only true \
  --allow-cross-tenant-replication false
```

Finally it switches encryption to a customer-managed key in `kv-contoso-cmk` through a user-assigned identity, with no key version so rotation is automatic. A Deny policy on Shared Key access stops new accounts drifting back.

## Try it

1. Create a test account: `az storage account create -n <unique> -g <rg> -l eastus --sku Standard_LRS --min-tls-version TLS1_2 --allow-blob-public-access false`.
2. Give yourself **Storage Blob Data Contributor** on it, then run `az storage container create --account-name <unique> -n test --auth-mode login`.
3. Run `az storage account update -n <unique> -g <rg> --allow-shared-key-access false`, then try `az storage container list --account-name <unique> --auth-mode key` and read the error.
4. Run the same command with `--auth-mode login`; it works.
5. Clean up: `az storage account delete -n <unique> -g <rg> --yes`.

## Exam tips

- Prefer **Microsoft Entra ID with data roles**, then **user delegation SAS**; account keys and their SAS come last.
- **AllowSharedKeyAccess = false** also blocks account and service SAS.
- **AllowBlobPublicAccess = false** overrides container-level public access.
- **Infrastructure encryption** is chosen at creation; CMK needs a managed identity and a vault with purge protection.
- Locked immutability policies can be extended, never shortened.

## Key terms

- **Shared Key**: authorization with the storage account key.
- **User delegation SAS**: a SAS signed with Microsoft Entra credentials.
- **Customer-managed key**: an encryption key you hold in Key Vault or Managed HSM.
- **Immutable storage**: WORM protection through retention policies or legal holds.
