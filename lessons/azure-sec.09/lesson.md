# Custom roles: Azure custom roles and Microsoft Entra custom roles

The operations team needs to start and restart virtual machines. **Virtual Machine Contributor** lets them do that, but it also lets them delete VMs and change their disks and network interfaces. The help desk needs to reset app credentials for one business unit, and **Application Administrator** covers every app in the tenant. When a built-in role is too broad, you write a custom role with exactly the permissions needed.

There are two kinds, and they live in different systems:

- **Azure custom roles** grant permissions on **Azure resources** (Azure RBAC).
- **Microsoft Entra custom roles** grant permissions on **directory objects** such as app registrations.

## Azure custom roles

Start from a built-in role that is close, **clone** it, and remove what isn't needed. A role definition is JSON:

```json
{
  "Name": "VM Operator (Contoso)",
  "Description": "Start, restart and deallocate VMs; read their configuration.",
  "Actions": [
    "Microsoft.Compute/virtualMachines/read",
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Compute/virtualMachines/deallocate/action",
    "Microsoft.Resources/subscriptions/resourceGroups/read"
  ],
  "NotActions": [],
  "DataActions": [],
  "NotDataActions": [],
  "AssignableScopes": ["/subscriptions/00000000-0000-0000-0000-000000000000"]
}
```

- **Actions**: control-plane operations allowed (managing resources through Azure Resource Manager). Wildcards work (`Microsoft.Compute/*/read`), but listing actions explicitly is safer, because a wildcard also grants future operations.
- **NotActions**: operations subtracted from `Actions`. **NotActions is not a deny.** If another role assignment grants the excluded action, the user still has it. Only deny assignments block access.
- **DataActions** and **NotDataActions**: data-plane operations, such as reading blob contents (`Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read`) or getting Key Vault secrets.
- **AssignableScopes**: where the role can be assigned: subscriptions, resource groups, or **one** management group. You can't use the root scope (`/`) or wildcards. A role with `DataActions` can't be **assigned** at management group scope, though it can be assigned to subscriptions under it.

### Create and update

```bash
az role definition create --role-definition vm-operator.json
az role definition update --role-definition vm-operator.json   # the file must include the role's Id
az role definition list --custom-role-only true -o table
```

In PowerShell, use `New-AzRoleDefinition -InputFile` and `Set-AzRoleDefinition`. In the portal, go to **Access control (IAM) > Add > Add custom role**, where you can **Clone a role** and search permissions by keyword.

- **Who can create one**: anyone with `Microsoft.Authorization/roleDefinitions/write` on every assignable scope, typically **Owner** or **User Access Administrator**.
- **Limit**: 5,000 custom roles per tenant.
- **Delete**: remove all assignments that use the role first, including PIM-eligible ones.

## Microsoft Entra custom roles

Entra custom roles are built from **Microsoft Entra permissions**, such as `microsoft.directory/applications/credentials/update` or `microsoft.directory/applications/owners/update`. You pick permissions in the Microsoft Entra admin center under **Roles & admins > New custom role**, or create them with Microsoft Graph.

- **Licence**: Microsoft Entra ID **P1**.
- **Scopes for assignment**: the whole **tenant**, an **administrative unit**, or a **single application** (one app registration).
- Only some permissions are supported in custom roles; check the current list before planning.

### Administrative units

An **administrative unit** (AU) is a container of users, groups or devices. Assign a role scoped to an AU and the admin manages only that subset: for example, a help desk in India resetting passwords only for users in the India AU. Membership can be assigned or dynamic.

A **restricted management administrative unit** goes further: objects in it can be changed only by admins scoped to that AU. Even a tenant-wide User Administrator can't modify them. Use it for executives' accounts or sensitive security groups.

## Entra roles vs Azure roles

| | Microsoft Entra roles | Azure roles |
| --- | --- | --- |
| Protects | Directory objects: users, groups, apps | Azure resources and their data |
| Scopes | Tenant, administrative unit, single app | Management group, subscription, resource group, resource |
| Custom role built from | `microsoft.directory/...` permissions | Resource provider operations |
| Example | Application Administrator | Contributor |

The two systems are separate. A **Global Administrator** has no Azure resource access by default, but can **elevate access**: turning on **Access management for Azure resources** in the tenant's properties gives them **User Access Administrator** at the root scope (`/`). Use it only to recover access, and **turn it off** afterwards.

## Conditions on role assignments

Azure role assignments can carry **conditions** (attribute-based access control, ABAC):

- **Storage data conditions**: for example, **Storage Blob Data Reader** only for blobs in containers named `reports`, or only for blobs with a tag `project=alpha`.
- **Delegating role assignment management with conditions**: give a team lead **Role Based Access Control Administrator** on their resource group, with a condition that they may only assign, say, **Virtual Machine Contributor** and **Reader**, and only to service principals or groups. They can manage access without being able to grant themselves Owner.

## Worked example

Contoso creates **VM Operator (Contoso)** from the JSON above, assignable at its production subscription, and assigns it to the `ops-vm-operators` group at the `rg-web-prod` scope. Operators can start and restart VMs, and can't delete them.

For the help desk, Contoso creates an Entra custom role **App Credential Resetter** with `microsoft.directory/applications/credentials/update` and `microsoft.directory/applications/basic/read`. It assigns the role to the help desk group, scoped to the single app registration for the payroll app, instead of granting Application Administrator.

## Try it

1. In Cloud Shell, save the JSON above as `vm-operator.json` and replace the subscription ID with yours (`az account show --query id -o tsv`).
2. Run `az role definition create --role-definition vm-operator.json`.
3. Assign it to a test group on a resource group: `az role assignment create --assignee <group-object-id> --role "VM Operator (Contoso)" --resource-group <rg>`.
4. Open the resource group's **Access control (IAM) > Check access** for a member and confirm the role appears.
5. Clean up: `az role assignment delete --assignee <group-object-id> --role "VM Operator (Contoso)" --resource-group <rg>`, then `az role definition delete --name "VM Operator (Contoso)"`.

## Exam tips

- **NotActions** subtracts permissions from one role; it never blocks a grant from another role.
- `AssignableScopes` can hold only **one management group**, and roles with `DataActions` can't be assigned at management group scope.
- Entra custom roles need **P1** and can be scoped to the tenant, an **administrative unit** or a **single application**.
- Elevated access gives a Global Administrator **User Access Administrator at root**; turn it off after use.
- To let someone assign only certain roles, use **Role Based Access Control Administrator** with a **condition**.

## Key terms

- **Role definition**: the list of permissions a role grants.
- **AssignableScopes**: where a custom role can be assigned.
- **Administrative unit**: a container that limits the scope of Entra roles.
- **ABAC condition**: an attribute-based rule that narrows a role assignment.
