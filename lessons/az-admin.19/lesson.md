# Deploying and exporting templates: scopes, modes, what-if, export and decompile to Bicep

An admin redeploys a resource group's template to change one setting. The deployment runs in **complete mode**, and two storage accounts that someone added by hand, which aren't in the template, disappear. Knowing the deployment **scope**, the **mode**, and how to **preview** a change would have prevented it.

## Deployment scopes

A deployment targets one scope, and the template must be written for it:

| Scope | Typical content | Azure CLI | PowerShell |
|---|---|---|---|
| **Resource group** | Most resources | `az deployment group create -g <rg>` | `New-AzResourceGroupDeployment` |
| **Subscription** | Resource groups, policy and role assignments | `az deployment sub create -l <region>` | `New-AzSubscriptionDeployment` |
| **Management group** | Policy definitions and assignments for many subscriptions | `az deployment mg create --management-group-id <id> -l <region>` | `New-AzManagementGroupDeployment` |
| **Tenant** | Management groups themselves | `az deployment tenant create -l <region>` | `New-AzTenantDeployment` |

In Bicep, `targetScope = 'subscription'` at the top of a file sets its scope; the default is resource group. Subscription and higher deployments need a **location** to store the deployment data.

```bash
az deployment group create -g rg-web \
  --template-file main.bicep --parameters main.bicepparam
```

## Deployment modes

- **Incremental** (the default): resources in the template are created or updated; resources in the group that **aren't** in the template are **left alone**.
- **Complete**: resources in the resource group that **aren't** in the template are **deleted**. Use it only when the template is meant to describe the whole group.
- Modes apply to **resource group** deployments.

## Preview with what-if

`az deployment group what-if` (or `--confirm-with-what-if` on create) shows what would change, without changing anything:

- **+ Create**
- **~ Modify**, with the properties that change
- **- Delete**, only in complete mode
- **= NoChange**, **Ignore**, and **Deploy** or **NoEffect** for resources whose changes can't be predicted in detail

Run it before every production deployment and read every delete line.

## Deployment history

- Each resource group has a **Deployments** page listing every deployment, its status, inputs, outputs and the template used.
- You can **redeploy** a past deployment from there, or download its template.
- The history keeps up to 800 deployments per scope; older entries are cleaned up automatically.
- **Deployment stacks** manage a set of resources as one unit and can block changes or deletion of those resources (deny settings), which helps protect what a template created.

## Export template

- On a **resource group** or a **resource**, **Export template** generates an ARM template of what exists now, with **parameters** created for names.
- Not every resource type can be exported; the page lists what was skipped.
- Exported templates often include read-only or default properties, so tidy them before reuse.
- From the **Deployments** page you can download the exact template a past deployment used, which is usually cleaner.

## Decompile to Bicep

- `az bicep decompile --file template.json` writes `template.bicep`. It's **best effort**: read the warnings and review the result.
- In Visual Studio Code, the Bicep extension can **paste JSON as Bicep**.
- The portal's Export template page can also show the export as Bicep.

## Worked example

The admin exports the resource group as a template, decompiles it to `main.bicep`, and cleans up the generated names into parameters. Before the next change they run **what-if**: it shows one **Modify** on the web app and nothing else, because the deployment uses **incremental** mode. The hand-made storage accounts stay. Later, the team adds them to the Bicep file so the template describes everything in the group.

## Try it

1. In Cloud Shell, save any small Bicep file (for example a storage account) as `main.bicep`.
2. Run `az deployment group what-if -g <your lab resource group> --template-file main.bicep` and read the change types.
3. Deploy it with `--name try-1`, then open the resource group's **Deployments** page and the deployment's **Template**.
4. On the resource group, open **Automation > Export template** and compare the export with your file.
5. Clean up: delete what you deployed.

## Common mistakes

- Running **complete** mode against a group with resources that aren't in the template.
- Deploying a subscription-scope file with `az deployment group create`.
- Treating an exported template as finished code without reviewing it.
- Skipping **what-if** because "it's only one setting".

## Exam tips

- **Incremental** is the default and keeps other resources; **complete** deletes resources not in the template.
- Creating resource groups needs a **subscription**-scope deployment.
- **what-if** previews changes; read delete lines carefully.
- **Export template** works on a resource group or resource; some types can't be exported.
- `az bicep decompile` turns JSON into Bicep.

## Key terms

- **Deployment scope**: where a deployment is created: resource group, subscription, management group or tenant.
- **Incremental mode**: adds and updates, never deletes.
- **Complete mode**: makes the group match the template exactly.
- **what-if**: a preview of a deployment's changes.
- **Decompile**: convert ARM JSON into Bicep.
