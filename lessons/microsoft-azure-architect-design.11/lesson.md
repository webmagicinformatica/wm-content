# Authorizing access to Azure resources: Azure RBAC, custom roles and conditions

A developer is Contributor on a subscription and still gets "403 Forbidden" when reading a blob. A contractor who only needed to restart one VM can delete the whole resource group. Both are authorization design problems, and both come from not knowing how Azure role-based access control (Azure RBAC) really works.

## A role assignment has three parts

Every Azure RBAC permission comes from a **role assignment**:

1. **Security principal (who):** a user, a group, a service principal or a managed identity.
2. **Role definition (what):** a set of allowed actions, such as Reader or Virtual Machine Contributor.
3. **Scope (where):** a management group, a subscription, a resource group or a single resource.

Permissions are **additive**: a principal's effective access is the union of all its assignments. Assignments **inherit downwards**: Reader on a subscription gives Reader on every resource group and resource inside it.

## Control plane and data plane

Role definitions contain two kinds of permissions:

- **Actions / NotActions** for the **control plane**: managing the resource itself (create a storage account, change its settings, read its keys).
- **DataActions / NotDataActions** for the **data plane**: working with the data inside (read a blob, send a Service Bus message, read a Key Vault secret).

That's why **Contributor can manage a storage account but can't read blobs with Microsoft Entra authentication**: Contributor has no DataActions. You add a data role such as **Storage Blob Data Reader**. Many services have data roles: Key Vault Secrets User, Azure Service Bus Data Receiver, Cosmos DB built-in data roles and others.

## Built-in roles first

| Role | What it allows |
|---|---|
| **Owner** | Everything, including assigning roles |
| **Contributor** | Manage everything, but not assign roles |
| **Reader** | View everything |
| **User Access Administrator** | Manage access (role assignments) only |
| **Role Based Access Control Administrator** | Manage role assignments, optionally limited by conditions |
| Service roles | For example Virtual Machine Contributor, Network Contributor, SQL DB Contributor |

Create a **custom role** only when no built-in role fits: you list the exact actions and the assignable scopes. Custom roles must then be maintained as services add operations.

## Design principles

- **Assign to groups, not individuals.** Membership changes; the assignment stays.
- **Least privilege at the narrowest scope** that works.
- **Privileged roles through PIM**, eligible rather than permanent.
- **Separate duties:** the team that deploys an app shouldn't necessarily manage its network.

## Conditions and ABAC

**Azure attribute-based access control (ABAC)** adds **conditions** to role assignments. For example, a Storage Blob Data Reader assignment that only applies to blobs with the index tag `Project = Alpine`. Conditions are also used to **constrain delegation**: give a team lead Role Based Access Control Administrator, but only allow them to assign specific roles to specific types of principal.

## Azure roles versus Microsoft Entra roles

- **Azure roles** (Azure RBAC) control **Azure resources**.
- **Microsoft Entra roles** (such as Global Administrator, User Administrator) control **the directory**: users, groups, app registrations.

A Global Administrator has no access to Azure resources by default (they can elevate to User Access Administrator at root scope, which should be rare and audited).

## Deny assignments

**Deny assignments** block actions even when a role assignment allows them. You don't create them directly; they come from **Azure managed applications** and **deployment stacks** with deny settings.

## Worked example

A team must create and manage virtual machines, but only in `rg-app-prod`, and must not change networking or assign roles. Give their group **Virtual Machine Contributor** at the `rg-app-prod` scope, plus permission to join the subnet (for example a custom role with `Microsoft.Network/virtualNetworks/subnets/join/action` on the network resource group), and **Reader** on the subscription so they can see other resources. The network team's group holds **Network Contributor** on the network resource group. A support engineer who must read logs from storage gets **Storage Blob Data Reader** on that one storage account.

## Try it

1. In the Azure portal, open a resource group, then **Access control (IAM) > Roles**, and open **Virtual Machine Contributor** to see its actions.
2. Use **Check access** to see a user's effective roles.
3. With the CLI, list the roles that have data actions for blobs:
```bash
az role definition list --query "[?contains(to_string(permissions[].dataActions), 'blobs')].roleName" -o tsv
```
Nothing to clean up.

## Exam tips

- Every assignment is principal + role + scope; effective access is the union, inherited down.
- "Can manage the account but gets 403 reading data" means a missing data-plane role.
- Prefer built-in roles; custom roles only for a real gap.
- Azure roles and Microsoft Entra roles are separate systems.

## Key terms

- **Role assignment:** a principal, a role definition and a scope.
- **Data plane:** operations on the data inside a resource.
- **Custom role:** a role definition you create with chosen actions.
- **ABAC condition:** an attribute-based rule that narrows a role assignment.
- **Deny assignment:** a block on actions that overrides role assignments.
