# Resource locks and tags in practice: lock behaviour, tag inheritance and tagging at scale

An administrator puts a **ReadOnly** lock on a production resource group "to be safe". The next morning the app can't read its storage key, the operations team can't scale the App Service plan, and a VM won't restart. Locks and tags are simple ideas with a few behaviours that surprise people. This is about those behaviours.

## Lock types and inheritance

| Lock | Blocks |
|---|---|
| **CanNotDelete** (Delete in the portal) | Deleting the resource; reading and changing are allowed |
| **ReadOnly** | Deleting and every change: only reads are allowed |

- A lock on a subscription or resource group is **inherited** by every resource inside, including resources created later.
- When locks overlap, the **most restrictive** one wins.
- Locks apply to **everyone**, including Owners. To do the blocked operation, someone must remove the lock first, then put it back.
- Creating or deleting locks needs `Microsoft.Authorization/locks/*`, which **Owner** and **User Access Administrator** have, as do a few specialised built-in roles, or a custom role you create.

```bash
az lock create --name keep --lock-type CanNotDelete --resource-group rg-prod
az lock list --resource-group rg-prod --output table
az lock delete --name keep --resource-group rg-prod
```

## What a ReadOnly lock really breaks

Locks act on the **control plane**: requests to Azure Resource Manager. Many "read-looking" operations are actually **POST** requests, which ReadOnly blocks:

- **Listing storage account keys** (so tools that use the key fail).
- **Scaling** an App Service plan, or changing a web app's settings.
- **Starting, restarting or resizing** a VM, or attaching a disk.

Locks do **not** act on the **data plane**: a ReadOnly lock on a storage account doesn't stop apps from writing blobs with a SAS or Microsoft Entra authorization. For most production protection, **CanNotDelete** is the right choice.

A **CanNotDelete** lock on a resource group still lets you **add and change** resources in it; it only stops deletions, including deleting the group.

## Tags at scale

Tags are **name-value pairs** on subscriptions, resource groups and resources, used for cost reports, ownership, automation and policy. Key facts:

- Up to **50 tag pairs** per resource; not every resource type supports tags.
- **Tags are not inherited.** A resource doesn't get its resource group's tags by itself.
- The **Tag Contributor** role lets someone manage tags without being able to change the resource.
- Update tags without wiping the existing ones by using **merge**:

```bash
az tag update --resource-id <resource-id> --operation Merge --tags CostCenter=4410 Owner=web-team
```

`--operation Replace` replaces all tags; `Delete` removes the listed ones.

## Making tags consistent

- **Azure Policy**: **Require a tag** (Deny) stops untagged deployments; **Inherit a tag from the resource group if missing** (Modify) copies the group's tag to resources, with a remediation task for existing ones.
- **Cost Management tag inheritance**: a setting that applies resource group and subscription tags to **cost records** only. It doesn't change the resources, but cost reports group correctly.
- **Finding resources by tag**: `az resource list --tag CostCenter=4410`, or **Azure Resource Graph** for queries across subscriptions:

```kusto
resources
| where tags.CostCenter == "4410"
| project name, type, resourceGroup
```

## Worked example

The ReadOnly lock is replaced with **CanNotDelete** on the production resource groups: nothing can be deleted by accident, and daily operations work again. For tags, a policy requires **CostCenter** on resource groups, a Modify policy copies it to resources, and Cost Management tag inheritance is turned on, so last month's cost report is grouped correctly too.

## Try it

1. Create a storage account, then add a ReadOnly lock on it: `az lock create --name ro --lock-type ReadOnly --resource-group <rg> --resource-name <account> --resource-type Microsoft.Storage/storageAccounts`.
2. Run `az storage account keys list -n <account> -g <rg>` and read the error.
3. Delete the lock and run the same command again.
4. Clean up: delete the storage account.

## Exam tips

- **ReadOnly** blocks POST operations such as listing keys, scaling an App Service plan and restarting a VM.
- Locks are inherited and the most restrictive wins; they apply to Owners too.
- **Owner** and **User Access Administrator** can manage locks (as can a few specialised built-in roles and custom roles); Contributor can't.
- Tags are **not inherited**; use Azure Policy (Modify) to copy them.
- Use `--operation Merge` to add tags without removing existing ones.

## Key terms

- **CanNotDelete / ReadOnly**: the two lock levels.
- **Control plane / data plane**: managing a resource / using its data; locks affect only the control plane.
- **Tag Contributor**: a role that manages tags only.
- **Tag inheritance (Cost Management)**: applying parent tags to cost data, not to resources.
- **Azure Resource Graph**: a service for querying resources across subscriptions.
