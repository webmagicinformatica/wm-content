# ARM templates: structure, parameters, variables, resources and outputs

An operations team builds the same web environment for every new client: a storage account, an App Service plan and a web app. Done by hand in the portal, each copy turns out a little different, and nobody can say exactly what was clicked. An **Azure Resource Manager (ARM) template** writes the environment down once, as code, so every deployment comes out the same.

## What an ARM template is

- A **JSON** file that describes resources **declaratively**: you say what should exist, not the steps to build it.
- **Resource Manager** reads it and creates or updates the resources. Deploying the same template again is **idempotent**: resources that already match are left as they are.
- Templates live in source control, so changes are reviewed like any other code.

## The sections

```json
{
  "$schema": "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#",
  "contentVersion": "1.0.0.0",
  "parameters": {
    "storageSku": {"type": "string", "defaultValue": "Standard_LRS",
                   "allowedValues": ["Standard_LRS", "Standard_ZRS"]}
  },
  "variables": {
    "storageName": "[concat('st', uniqueString(resourceGroup().id))]"
  },
  "resources": [{
    "type": "Microsoft.Storage/storageAccounts",
    "apiVersion": "2023-05-01",
    "name": "[variables('storageName')]",
    "location": "[resourceGroup().location]",
    "sku": {"name": "[parameters('storageSku')]"},
    "kind": "StorageV2"
  }],
  "outputs": {
    "blobEndpoint": {"type": "string",
      "value": "[reference(variables('storageName')).primaryEndpoints.blob]"}
  }
}
```

| Section | Purpose |
|---|---|
| **$schema** | Which template language version; tells tools how to validate the file |
| **contentVersion** | Your own version number for the template |
| **parameters** | Values supplied at deployment: `type`, `defaultValue`, `allowedValues`, `minLength`/`maxLength`, and `securestring` for secrets |
| **variables** | Values worked out inside the template, to avoid repeating yourself |
| **functions** | Optional user-defined functions |
| **resources** | What to deploy: `type`, `apiVersion`, `name`, `location`, `properties`, and `dependsOn` |
| **outputs** | Values returned after deployment, such as an endpoint or a resource ID |

## Expressions

Anything in **square brackets** is evaluated at deployment:

- `parameters('name')` and `variables('name')` read values.
- `resourceGroup().location` uses the target group's region.
- `concat()` joins strings; `uniqueString(resourceGroup().id)` makes a stable, unique suffix, handy for globally unique names.
- `resourceId('Microsoft.Web/serverfarms', 'plan1')` builds a resource ID.
- `reference()` reads runtime properties of a deployed resource.

## Parameter files and secrets

- A **parameter file** (often `azuredeploy.parameters.json`) holds the values for one environment, so the same template serves dev, test and production.
- Never put passwords in a parameter file. Use a **Key Vault reference**: the parameter points to a secret in a key vault, and Resource Manager reads it at deployment (the vault must allow template deployment access).

## Modifying a template

- **Add a parameter**: declare it under `parameters`, then use `[parameters('x')]` where the value was hard-coded.
- **Change a SKU**: edit the default or pass a new value; Resource Manager updates the resource in place where the change allows it.
- **Add a resource that needs another**: add it to `resources` and list the other one in **`dependsOn`**, for example a web app that depends on its App Service plan, so Resource Manager creates them in the right order.

## Bigger templates

- **Linked and nested templates** split a large deployment into parts.
- **Copy loops** (`copy` with a count) deploy several instances of a resource.

## Worked example

The team adds a parameter `appName`, a `Microsoft.Web/serverfarms` resource for the plan, and a `Microsoft.Web/sites` resource whose `dependsOn` lists the plan's `resourceId`. Each client gets its own parameter file. One deployment command per client now builds an identical environment.

## Try it

1. In the portal, search for **Deploy a custom template** and choose **Build your own template in the editor**.
2. Choose **Quickstart template**, pick **storage-account-create**, then **Edit template**, and read each section against the table above.
3. Add a new parameter, for example `accessTier` with `allowedValues` of `Hot` and `Cool`, use it in the resource's `properties`, save, and see the portal show it as a drop-down.
4. Choose **Review + create** to see validation run, then cancel if you don't want the account. If you do deploy it, delete the resource group afterwards.

## Common mistakes

- **Hard-coding names and regions.** Use parameters and `resourceGroup().location`, or the template only works once.
- **Secrets in parameter files.** Anyone who can read the repository can read them; use Key Vault references.
- **Missing `dependsOn`.** Resource Manager deploys resources in parallel where it can, so a missing dependency causes errors that come and go between runs.
- **Old `apiVersion` values.** Newer properties aren't available on older API versions; check the version when a property seems to be ignored.

## Exam tips

- Know the sections and what each holds; **outputs** return values, **variables** are internal.
- **`dependsOn`** controls deployment order.
- Secrets: `securestring` parameters with **Key Vault references**.
- `uniqueString()` helps make **globally unique** names.
- Templates are **idempotent**: redeploying doesn't duplicate resources.

## Key terms

- **ARM template**: a JSON file that declares Azure resources.
- **Parameter file**: values for one deployment of a template.
- **Expression**: a function call in square brackets, evaluated at deployment.
- **dependsOn**: the list of resources that must be deployed first.
- **Idempotent**: running it again gives the same result.
