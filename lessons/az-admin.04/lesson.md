# Azure built-in roles and role assignments at every scope

A developer asks for "access to Azure". That request could mean read-only access to one web app, or the power to delete every resource in the company's subscriptions. Azure role-based access control (Azure RBAC) makes you answer three precise questions instead: **who**, **what** and **where**.

## The three parts of a role assignment

| Part | Question | Examples |
|---|---|---|
| **Security principal** | Who? | A user, a group, a service principal, a managed identity |
| **Role definition** | What can they do? | Reader, Contributor, Virtual Machine Contributor |
| **Scope** | Where? | A management group, a subscription, a resource group, one resource |

A simple picture: the role is a job description, the scope is the building it applies to, and the assignment is the badge that links a person to both.

## The fundamental built-in roles

| Role | Can do |
|---|---|
| **Owner** | Everything, including assigning roles to others |
| **Contributor** | Create and manage all resources, but **not** grant access to others |
| **Reader** | View resources, change nothing |
| **User Access Administrator** | Manage access (role assignments) only, not the resources themselves |
| **Role Based Access Control Administrator** | Manage role assignments, optionally limited by **conditions** to certain roles or principals |

The last one is the safer way to delegate access management: a condition can say "may assign only Reader and Virtual Machine Contributor".

## Service-specific and data-plane roles

There are hundreds of built-in roles for single services, such as **Virtual Machine Contributor**, **Network Contributor**, **Storage Account Contributor** and **Website Contributor**. Each role definition has:

- **Actions** and **NotActions**: control-plane operations through Azure Resource Manager, such as creating a VM.
- **DataActions** and **NotDataActions**: operations on the data itself, such as reading a blob.

This is why **Contributor** on a storage account doesn't let you read blobs with your Microsoft Entra identity: reading blob data needs a data role such as **Storage Blob Data Reader** or **Storage Blob Data Contributor**.

## Scopes and inheritance

Scopes form a ladder: **management group > subscription > resource group > resource**. An assignment at one level is **inherited** by everything below it. Reader on a subscription means Reader on every resource group and resource in it. Choose the **smallest scope that works**.

## Assigning a role

In the portal: open the scope (for example the resource group), choose **Access control (IAM) > Add > Add role assignment**, pick the role, then the members, then review and assign.

With the Azure CLI:

```bash
az role assignment create \
  --assignee-object-id <group-object-id> --assignee-principal-type Group \
  --role "Virtual Machine Contributor" \
  --scope /subscriptions/<sub-id>/resourceGroups/rg-web
```

`az role assignment list --scope <scope> --output table` shows what is assigned there. Changes can take a few minutes to apply.

## Custom roles

When no built-in role fits, create a **custom role**: a JSON definition with `Actions`, `NotActions`, `DataActions` and `AssignableScopes`, created with `az role definition create`. Start from a built-in role that is close, and keep custom roles few, because each one is something to maintain.

## Good practice

- Assign roles to **groups**, not individual users, so access follows membership.
- Use the narrowest scope and the least powerful role.
- Keep Owner and User Access Administrator assignments rare and reviewed.
- There is a limit on the number of role assignments per subscription, another reason to prefer groups; check the current limit in the documentation.

## Worked example

The web team must manage virtual machines in `rg-web` but must not change networking or grant access to anyone. You create a group **Web VM admins** and assign it **Virtual Machine Contributor** at the `rg-web` scope. The network team's group gets **Network Contributor** on the networking resource group. Nobody on either team gets Owner.

## Try it

1. Create a resource group and a security group in your own subscription.
2. Assign the group **Reader** on the resource group (portal or `az role assignment create`).
3. List the assignments with `az role assignment list --resource-group <name> --output table`.
4. Clean up: `az role assignment delete` for the assignment, then delete the group and the resource group.

## Exam tips

- "Manage resources but not access" is **Contributor**; "manage access but not resources" is **User Access Administrator**.
- Reading blob data with Microsoft Entra authorization needs a **Storage Blob Data** role, not Contributor.
- Assignments inherit downwards; pick the lowest scope that meets the requirement.
- To delegate role assignment safely, use **Role Based Access Control Administrator** with conditions.
- Use a custom role only when no built-in role fits.

## Key terms

- **Security principal**: the identity that gets access.
- **Role definition**: a collection of allowed actions and data actions.
- **Scope**: where the assignment applies.
- **Control plane / data plane**: managing a resource / working with the data inside it.
- **Custom role**: a role definition you create.
