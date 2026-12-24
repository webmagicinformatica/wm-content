# Deploying and configuring Azure Key Vault: Azure RBAC vs access policies, soft delete, purge protection and networking

A contractor with the Key Vault Contributor role on a production vault adds themselves an access policy, reads the database password, and later deletes the vault on their way out. Each step was allowed by how the vault was set up. A well-deployed vault blocks all three: data access is separate from management, deletions can be undone, and the vault answers only on a private network.

## Choosing what to deploy

| Option | Tenancy | Key protection | Typical use |
|---|---|---|---|
| **Key Vault Standard** | Multitenant | Software-protected keys | Secrets and certificates for most apps |
| **Key Vault Premium** | Multitenant | Adds HSM-protected keys | Keys that must live in a hardware security module |
| **Azure Key Vault Managed HSM** | **Single-tenant** | FIPS 140-3 Level 3 validated HSMs | High-value keys, full customer control, its own local RBAC and security domain |

Microsoft's guidance is **one vault per application, per environment, per region**. Separate vaults limit the blast radius of one leaked permission and keep access rules simple.

## Two planes, two kinds of permission

Every vault has two doors:

- The **management plane** goes through Azure Resource Manager: create, delete, change networking or settings. It is controlled with Azure roles such as **Key Vault Contributor**.
- The **data plane** is the vault's own endpoint, `https://<name>.vault.azure.net`: read a secret, sign with a key, import a certificate.

For the data plane, a vault uses one of two **permission models**:

- **Azure role-based access control (recommended)**: built-in roles assigned at management group, subscription, resource group, vault or even a single secret, key or certificate. Since API version **2026-02-01**, it is the default for new vaults.
- **Vault access policy (legacy)**: per-vault lists of permissions. Anyone with `Microsoft.KeyVault/vaults/write`, such as a Key Vault Contributor, can edit the policies and grant themselves data access.

Common data plane roles:

| Role | Can do |
|---|---|
| **Key Vault Administrator** | All data plane operations on keys, secrets and certificates |
| **Key Vault Secrets User** | Read secret contents |
| **Key Vault Crypto User** | Use keys for cryptographic operations |
| **Key Vault Certificates Officer** | Manage certificates |
| **Key Vault Reader** | Read metadata, not secret values |

Switching an existing vault from access policies to Azure RBAC needs both `Microsoft.Authorization/roleAssignments/write` (Owner or User Access Administrator) and `Microsoft.KeyVault/vaults/write`. Create the matching role assignments first, then switch the vault's **permission model** to Azure role-based access control in the portal (or run `az keyvault update --enable-rbac-authorization true`), then test.

## Recovery: soft delete and purge protection

- **Soft delete** is always on for new vaults and can't be turned off. A deleted vault or object is kept for a **retention period of 7 to 90 days** (90 by default), set at creation and not changeable later. You can **recover** it during that time. The vault name can't be reused until the period ends.
- **Purge protection** is optional and **can't be turned off once enabled**. While it is on, nobody, not even a subscription owner, can **purge** (permanently delete) a soft-deleted vault or object before the retention period ends.

Soft delete is the recycle bin; purge protection glues the bin's lid shut until the retention period ends. Services that use customer-managed keys, such as Azure Storage, require purge protection. Note that recovering a deleted vault does **not** restore its Azure role assignments; re-create them.

## Networking

Under **Networking > Firewalls and virtual networks**:

- **Allow public access from all networks**: the default; requests still need authentication and authorization.
- **Allow public access from specific virtual networks and IP addresses**: add **virtual network rules** (subnets with the `Microsoft.KeyVault` service endpoint) and **IP rules** (public IPv4 ranges only).
- **Disable public access**: only **private endpoints** can reach the data plane.
- **Allow trusted Microsoft services to bypass this firewall**: lets listed Azure services in, even when public access is disabled. Services that aren't on the list, such as Azure DevOps, need another path.

A **private endpoint** puts the vault on a private IP in your virtual network. Link the private DNS zone **privatelink.vaultcore.azure.net** so `<name>.vault.azure.net` resolves to that private IP. Firewall rules apply to the data plane only; management operations through Azure Resource Manager aren't affected.

## Logging, policy and locks

- **Diagnostic settings**: send the **AuditEvent** category to a Log Analytics workspace to record every data plane request.
- **Azure Policy** built-ins can audit or deny vaults without purge protection, without private link, or still using access policies.
- A **CanNotDelete** resource lock on vaults that hold critical keys stops accidental deletion through Azure Resource Manager.

## Worked example

Contoso deploys the production vault for its payments app:

```bash
az keyvault create --name kv-pay-prod-eus --resource-group rg-pay-prod \
  --location eastus --enable-rbac-authorization true \
  --retention-days 90 --enable-purge-protection true \
  --public-network-access Disabled

az role assignment create --role "Key Vault Secrets User" \
  --assignee <app-managed-identity-object-id> \
  --scope $(az keyvault show -n kv-pay-prod-eus --query id -o tsv)

az lock create --name kv-no-delete --lock-type CanNotDelete \
  --resource-group rg-pay-prod --resource-name kv-pay-prod-eus \
  --resource-type Microsoft.KeyVault/vaults
```

A private endpoint in the app's virtual network, linked to `privatelink.vaultcore.azure.net`, carries all traffic. AuditEvent logs go to the security workspace. The app's managed identity can read secrets and nothing else; the platform team manages the vault but has no data role.

## Try it

This creates a vault that costs very little, but check the current pricing page.

1. In Cloud Shell: `az group create -n rg-kv-test -l eastus`.
2. Create a vault **without** purge protection so you can clean up fully: `az keyvault create -n kv-test-<unique> -g rg-kv-test -l eastus --enable-rbac-authorization true --retention-days 7`.
3. Assign yourself **Key Vault Secrets Officer** on the vault, then add a secret: `az keyvault secret set --vault-name kv-test-<unique> -n demo --value hello`.
4. Delete the secret, list it with `az keyvault secret list-deleted --vault-name kv-test-<unique>`, and recover it with `az keyvault secret recover`.
5. Clean up: `az keyvault delete -n kv-test-<unique>`, `az keyvault purge -n kv-test-<unique>`, then `az group delete -n rg-kv-test --yes`.

## Exam tips

- New vaults should use **Azure RBAC**; access policies let vault contributors grant themselves data access.
- Retention is **7 to 90 days**, fixed at creation; purge protection **can't be disabled**.
- "Only reachable from the virtual network" points to a **private endpoint** plus **Disable public access**; remember the **privatelink.vaultcore.azure.net** zone.
- Customer-managed keys for storage, disks and SQL need **purge protection** on the vault.

## Key terms

- **Management plane**: Azure Resource Manager operations on the vault resource.
- **Data plane**: operations on secrets, keys and certificates.
- **Soft delete**: deleted items are recoverable for the retention period.
- **Purge protection**: blocks permanent deletion until retention ends.
- **Managed HSM**: a single-tenant, FIPS 140-3 Level 3 key service.
