# Resource locks: CanNotDelete and ReadOnly

It's late on a Friday. An administrator cleans up old test resources and selects a resource group to delete. It's the wrong one: it holds the production database. They're an Owner, so Azure lets them. Unless the group has a **resource lock**. Then the delete simply fails, and the weekend is saved.

## What resource locks are

A **resource lock** prevents resources from being **accidentally deleted or changed**. Locks apply to **everyone**, including users with the **Owner** role. They're a safety catch, not a permission system.

## The two lock types

| Lock | Portal name | Read | Modify | Delete |
|---|---|---|---|---|
| **CanNotDelete** | **Delete** | Yes | Yes | **No** |
| **ReadOnly** | **Read-only** | Yes | **No** | **No** |

- **CanNotDelete**: authorised users can read and **change** the resource, but **can't delete** it. This is the common choice for production resources.
- **ReadOnly**: users can read, but **can't change or delete**. It's like giving everyone the Reader role for that resource.

### ReadOnly can surprise you

ReadOnly blocks every operation that's a **write** to Azure Resource Manager, and some actions that look like reads are really writes. For example, **listing a storage account's access keys** is a POST request, so a ReadOnly lock blocks it, and apps that need those keys can fail. Test ReadOnly locks before putting them on busy resources.

## Scope and inheritance

You can apply a lock at the **subscription**, **resource group** or **resource** level. Locks are **inherited**: a lock on a resource group protects every resource in it, including resources added later. When several locks apply, the **most restrictive** one wins.

## Removing a lock

To delete a locked resource, you must **remove the lock first**, then delete the resource. This deliberate two-step process is the point: it stops accidents. Creating and removing locks needs permission on **Microsoft.Authorization/locks**, which the built-in **Owner** and **User Access Administrator** roles have.

## Locks, RBAC and Policy

| Tool | Controls |
|---|---|
| **Azure RBAC** | **Who** can act on resources |
| **Azure Policy** | **What** configuration is allowed |
| **Resource locks** | Protection from **accidental delete or change**, for everyone |

## Where locks fit in a deployment

Locks can be created in the portal, with Azure CLI or PowerShell, or in **ARM and Bicep templates**, so production environments are locked from the moment they're deployed. Because the lock is itself a resource, deployment tools need permission to manage it, and some automation (for example a pipeline that deletes and recreates resources) must remove the lock first or run against unlocked environments.

## Locks protect the resource, not the data inside

A lock protects the Azure **resource** (the management plane). A CanNotDelete lock on a storage account stops the account being deleted, but it **doesn't stop someone deleting blobs** inside it. Use features such as **soft delete** and backups to protect data.

## A worked example

1. The team adds a **CanNotDelete** lock to the production resource group.
2. The Friday clean-up tries to delete the group. Azure refuses and names the lock.
3. A **ReadOnly** lock goes on a network resource that must never change.
4. When the database really must be retired, an Owner removes the lock and then deletes it.

## Try it

1. In the Azure portal, open a practice resource group and select **Locks**.
2. Add a lock of type **Delete**.
3. Try to delete the resource group: it fails. Remove the lock afterwards so you can clean up.

## Exam tips

- **CanNotDelete**: change yes, delete no. **ReadOnly**: no change, no delete.
- Locks apply to **everyone**, even Owners, and are **inherited**.
- Remove the lock **before** you can delete.

## Key terms

- **Resource lock**: a setting that blocks delete or change operations.
- **Management plane**: operations on Azure resources themselves, through Azure Resource Manager.
