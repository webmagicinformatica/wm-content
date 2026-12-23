# Azure role-based access control: roles, scopes and role assignments

A team of six works in one Azure subscription. The lead needs full control. Two developers need to create and change resources, but not hand out access. An auditor needs to look at everything and change nothing. And a support engineer should only restart virtual machines. Giving everyone Owner would be quick and dangerous. **Azure role-based access control (Azure RBAC)** gives each person just the access they need.

## What Azure RBAC is

**Azure RBAC** is the authorisation system for Azure resources. It controls **who** can do **what** on **which** resources. It follows the principle of **least privilege**: grant only the access a person or app needs to do its job, and nothing more.

## A role assignment

You grant access by creating a **role assignment**, which has three parts:

| Part | Question | Examples |
|---|---|---|
| **Security principal** | Who? | A user, a group, a service principal (an app), a managed identity |
| **Role definition** | What can they do? | Owner, Contributor, Reader, Virtual Machine Contributor |
| **Scope** | Where? | A management group, subscription, resource group or single resource |

Assigning roles to **groups** rather than individual users makes access easier to manage: add or remove people from the group, and their access follows.

## Built-in roles

Azure has hundreds of built-in roles. The four fundamental ones:

| Role | Can do |
|---|---|
| **Owner** | Full access to all resources, **including assigning roles** to others |
| **Contributor** | Create and manage all resources, but **can't grant access** to others |
| **Reader** | **View** resources, but not change them |
| **User Access Administrator** | Manage access (role assignments) for others |

There are also **service-specific roles**, such as **Virtual Machine Contributor** (manage VMs but not the network or storage they connect to) or **Storage Blob Data Reader** (read blob data). You can create **custom roles** when no built-in role fits.

## Scopes and inheritance

Scopes form the familiar hierarchy: **management group > subscription > resource group > resource**. A role assigned at a scope is **inherited** by every scope below it. Reader on a subscription means Reader on every resource group and resource in it.

- Assign at the **narrowest scope** that works.
- RBAC is **additive**: if a user has Reader from one assignment and Contributor from another at the same scope, they effectively have Contributor.
- **Deny assignments** block actions even when a role allows them; they override role assignments (for example, those created by managed applications or deployment stacks).

## Azure RBAC versus Microsoft Entra roles

**Azure RBAC roles** control access to **Azure resources** (VMs, storage, networks). **Microsoft Entra roles**, such as **Global Administrator** or **User Administrator**, control the **directory**: users, groups, licences and tenant settings. They are separate systems.

## A worked example

1. The **lead** gets **Owner** on the team's resource group.
2. The **developers' group** gets **Contributor** on the same resource group.
3. The **auditor** gets **Reader** on the subscription.
4. The **support engineer** gets **Virtual Machine Contributor** on the resource group, so they can restart VMs.
5. When a developer leaves, they are removed from the group, and their access ends.

## Try it

1. In the Azure portal, open a resource group and select **Access control (IAM)**.
2. Select **Check access** and check your own account: you'll see your roles and where they come from.
3. Open **Roles** and look at the definitions of Owner, Contributor and Reader. Nothing was changed.

## Exam tips

- A role assignment = **security principal + role definition + scope**.
- **Owner** can assign roles; **Contributor** can't; **Reader** only views.
- Assignments are **inherited** down the hierarchy; RBAC is **additive**.
- Azure RBAC is for **Azure resources**; **Microsoft Entra roles** are for the directory.

## Key terms

- **Least privilege**: granting only the access needed.
- **Security principal**: an identity that can be given access.
- **Role definition**: a collection of allowed actions.
- **Scope**: the set of resources an assignment applies to.
