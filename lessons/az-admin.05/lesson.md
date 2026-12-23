# Interpreting access: Check access, effective permissions, deny assignments and Entra roles vs Azure roles

A user reports: "I can see the virtual machine, but I can't restart it." Another user can delete resources that nobody remembers giving them. To answer questions like these you need to read access the way Azure reads it. Three rules and two tools do most of the work.

## Rule 1: Azure RBAC is additive

A user's **effective permissions** at a scope are the **union** of every role assignment that applies:

- assignments to the user and to **every group** the user belongs to,
- at the scope itself and **every scope above it** (resource group, subscription, management groups).

So Reader on the subscription plus Contributor on one resource group means Contributor in that group and Reader everywhere else. A narrower assignment never takes away a broader one.

## Rule 2: NotActions trim a role; they don't deny

A role definition can list `NotActions`, for example a role that allows `*` except `Microsoft.Authorization/*/Write`. That only means **this role** doesn't grant those operations. If another role assignment grants them, the user has them. NotActions are subtraction inside one role, not a block.

## Rule 3: Deny assignments block

A **deny assignment** blocks listed actions for listed principals at a scope, **even if a role assignment grants them**. Deny assignments are evaluated before role assignments. You don't create them directly: Azure creates them, for example for **deployment stacks** with deny settings and for **managed applications**, to protect resources from changes.

| Mechanism | Effect |
|---|---|
| Role assignment | Grants actions (added together) |
| NotActions in a role | Removes actions from that role only |
| Deny assignment | Blocks actions, whatever the roles say |

## Tool 1: Check access

In any scope, open **Access control (IAM) > Check access**. Choose a user, group, service principal or managed identity and you see their **role assignments and deny assignments** that apply here, including **inherited** ones and those that come through groups. The **Role assignments** tab lists every assignment at this scope, with a **Scope** column that says "This resource" or the parent it is inherited from. **View my access** shows your own.

## Tool 2: the Azure CLI

```bash
# Everything assigned to one user, at any scope, including group and inherited assignments
az role assignment list --assignee asha@contoso.com --all --include-inherited --include-groups --output table

# Everything assigned at one scope
az role assignment list --scope /subscriptions/<sub-id>/resourceGroups/rg-web --include-inherited --output table

# What a role actually allows
az role definition list --name "Virtual Machine Contributor" --query "[].permissions"
```

## Microsoft Entra roles vs Azure roles

Two separate systems are often confused:

| Microsoft Entra roles | Azure roles |
|---|---|
| Manage the directory: users, groups, apps, licences | Manage Azure resources: VMs, storage, networks |
| Global Administrator, User Administrator, Groups Administrator | Owner, Contributor, Reader |
| Scope: tenant or administrative unit | Scope: management group, subscription, resource group, resource |

A **Global Administrator** has no access to Azure resources by default. They can **elevate access** (Microsoft Entra ID > Properties > Access management for Azure resources) to get **User Access Administrator at root scope**, then grant themselves roles. Use it only when needed, and turn it off afterwards.

The old **classic subscription administrator** roles (Co-Administrator, Service Administrator) are retired; use Azure RBAC.

## Worked example

Asha can see a VM but not restart it. **Check access** on the VM shows Reader, inherited from the subscription, through the group **All engineers**. There is no other assignment. Restarting needs `Microsoft.Compute/virtualMachines/restart/action`, which **Virtual Machine Contributor** includes. You assign that role to Asha's team group at the VM's resource group, and she can restart it a few minutes later.

The user who could delete everything: **Check access** on their account shows **Owner**, inherited from a management group they were added to long ago. Removing that one assignment fixes it.

## Try it

1. Open a resource group in your subscription and choose **Access control (IAM) > Check access > View my access**.
2. Run `az role assignment list --assignee <your UPN> --all --include-inherited --output table` and compare.
3. Open the **Role assignments** tab and read the **Scope** column.
4. Nothing to clean up: these steps only read.

## Exam tips

- Effective access is the **sum** of all assignments, from groups and from parent scopes.
- A **NotAction** can be granted back by another role; only a **deny assignment** blocks.
- Directory tasks (reset passwords, create users) need **Microsoft Entra roles**; resource tasks need **Azure roles**.
- A Global Administrator must **elevate access** before managing Azure role assignments everywhere.
- Use **Check access** to see why someone has, or lacks, access.

## Key terms

- **Effective permissions**: what a principal can actually do after all assignments are combined.
- **Deny assignment**: a rule that blocks actions regardless of role assignments.
- **NotActions**: actions excluded from one role definition.
- **Check access**: the IAM view of a principal's assignments at a scope.
- **Elevate access**: a Global Administrator taking User Access Administrator at root scope.
