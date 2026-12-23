# Service principals and managed identities: system-assigned and user-assigned

A web app needs to read files from a storage account. The quick fix is to paste a storage key or a client secret into the app settings. Six months later the secret expires on a Friday night, or it leaks in a log. Microsoft Entra ID gives apps and automation their own identities, and the right choice of identity removes most of those secrets.

## Service principals

When you register an application in Microsoft Entra ID, you get an **application object** (the app registration) and a **service principal**, the identity of that app inside a tenant. Azure role assignments are granted to the service principal.

A service principal proves who it is with one of three credentials:

- **Client secret**: a password. Simple, but it must be stored somewhere and rotated before it expires.
- **Certificate**: stronger than a secret, but you still manage the private key and its renewal.
- **Federated credential**: no stored credential at all. The service principal trusts tokens from an external identity provider, such as GitHub Actions or Azure Pipelines. This is **workload identity federation**, using OpenID Connect.

## Managed identities

A **managed identity** is a service principal that Azure creates and manages for an Azure resource. Azure handles the credentials and rotates them. Your code asks the platform for a token, for example through the Azure Identity library's `DefaultAzureCredential`, and never sees a secret.

There are two kinds:

| | System-assigned | User-assigned |
|---|---|---|
| Created | By turning it on for one resource | As a standalone Azure resource |
| Life cycle | Deleted with the resource | Lives until you delete it |
| Shared | No, one resource only | Yes, by many resources |
| Good for | One app that needs its own access | Several resources that need the same access, or resources that are rebuilt often |

A user-assigned identity also lets you grant access **before** the resources exist, which helps when infrastructure as code creates them, and it can hold federated credentials, so a GitHub Actions workflow can sign in as it.

## Choosing an identity

Work through it in this order:

1. **Does the workload run in Azure?** Use a managed identity. If several resources share the access, or the resource is replaced often (for example scale set instances), choose user-assigned; otherwise system-assigned is simplest.
2. **Does it run outside Azure, in GitHub Actions or Azure Pipelines?** Use workload identity federation: a federated credential on an app registration or a user-assigned managed identity. In GitHub Actions, `azure/login@v2` with `id-token: write` permission. In Azure Pipelines, an Azure Resource Manager service connection that uses workload identity federation.
3. **Neither works?** Use a certificate, and a client secret only when nothing else is possible. Keep it in Azure Key Vault and set a rotation reminder.

Self-hosted agents and runners on Azure virtual machines can use the VM's managed identity: an Azure Resource Manager service connection can authenticate with it, so no secret is stored in Azure DevOps.

## Least privilege with Azure RBAC

An identity is only as safe as its permissions. Grant the smallest role at the narrowest scope:

- Prefer a resource or resource group scope to a whole subscription.
- Prefer data roles, such as **Storage Blob Data Reader**, to broad roles such as Contributor or Owner.
- Give each workload its own identity, so one compromise doesn't open everything.

## Worked example

The app `octo-app` and a background job both read blobs from the storage account `octoappstore`. They share one user-assigned identity:

```bash
az identity create --name id-octo-app --resource-group rg-octo-app

PRINCIPAL_ID=$(az identity show --name id-octo-app --resource-group rg-octo-app --query principalId --output tsv)
STORAGE_ID=$(az storage account show --name octoappstore --resource-group rg-octo-app --query id --output tsv)
az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal --role "Storage Blob Data Reader" --scope "$STORAGE_ID"

IDENTITY_ID=$(az identity show --name id-octo-app --resource-group rg-octo-app --query id --output tsv)
az webapp identity assign --name octo-app --resource-group rg-octo-app --identities "$IDENTITY_ID"
```

The first command creates the identity. The second block grants it read access to blobs in one storage account only. The last block attaches it to the web app; you would attach the same identity to the background job. To turn on a system-assigned identity instead, run `az webapp identity assign` without `--identities`.

## Try it

1. Create a resource group `rg-octo-app`, a storage account and an App Service web app on a free or basic plan.
2. Run the commands above, using your own resource names.
3. In the portal, open the web app's **Identity** page and check the **User assigned** tab.
4. Open the storage account's **Access control (IAM) > Role assignments** and find `id-octo-app`.
5. Clean up: delete the `rg-octo-app` resource group. The user-assigned identity is inside it, so it goes too.

## Exam tips

- Runs in Azure: managed identity. Runs in GitHub Actions or Azure Pipelines: workload identity federation. Secrets last.
- System-assigned is deleted with its resource; user-assigned survives and can be shared.
- When many resources need the same access, or resources are recreated often, choose user-assigned.
- A managed identity is a kind of service principal; you grant it Azure RBAC roles like any other.
- Self-hosted agents on Azure VMs can use the VM's managed identity for service connections.

## Key terms

- **Service principal**: the identity of an application in a Microsoft Entra tenant.
- **Managed identity**: a service principal whose credentials Azure manages for an Azure resource.
- **Federated credential**: a trust that lets an external identity provider's token sign in as an identity, with no secret.
- **Scope**: the level at which a role is granted, such as a subscription, resource group or single resource.
