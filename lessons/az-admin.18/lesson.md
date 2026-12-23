# Bicep files: syntax, parameters, modules and modifying a file

The operations team's ARM templates work, but they're long, full of brackets, quotes and `concat()` calls, and every review takes ages. **Bicep** describes exactly the same resources in a fraction of the lines.

Think of it this way: **ARM JSON is the assembly language of Azure deployments; Bicep is the readable language that compiles down to it.**

## What Bicep is

- A **domain-specific language** from Microsoft for deploying Azure resources.
- Every Bicep file **compiles to an ARM template**, so it can do everything ARM can, on day one for new resource types.
- **No state file**: Azure itself is the source of truth, just like with ARM templates.

## Side by side

```bicep
@minLength(3)
@maxLength(24)
param storageName string
param location string = resourceGroup().location
@allowed(['Standard_LRS', 'Standard_ZRS'])
param sku string = 'Standard_LRS'

resource st 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: { name: sku }
  kind: 'StorageV2'
}

output blobEndpoint string = st.properties.primaryEndpoints.blob
```

The same account in ARM JSON needs a `parameters` object, `[parameters('...')]` expressions and a `reference()` call for the output.

## Syntax

- **`param`** declares a parameter; **decorators** add rules: `@allowed`, `@minLength`, `@maxLength`, `@secure()` for secrets, `@description`.
- **`var`** declares a variable.
- **`resource <symbolic name> '<type>@<apiVersion>' = { ... }`** declares a resource. The symbolic name (`st`) is used inside the file, not in Azure.
- **`output`** returns a value.
- **String interpolation**: `'st${uniqueString(resourceGroup().id)}'` instead of `concat()`.
- **Implicit dependencies**: when a web app uses `plan.id`, Bicep adds the dependency for you. `dependsOn` is rarely needed.

## Existing resources, conditions and loops

- `resource vnet 'Microsoft.Network/virtualNetworks@2024-05-01' existing = { name: 'vnet-hub' }` refers to something that already exists, so you can read its properties without redeploying it.
- **Condition**: `resource diag '...' = if (enableDiagnostics) { ... }`.
- **Loop**: `resource sts '...' = [for name in names: { name: name ... }]`.

## Modules

A **module** reuses another Bicep file and passes it parameters:

```bicep
module web './webapp.bicep' = {
  name: 'webDeploy'
  params: { appName: 'contoso-web', location: location }
}
output url string = web.outputs.defaultHostName
```

Modules keep files small and let teams share tested building blocks.

## Parameter files

A **`.bicepparam`** file starts with `using './main.bicep'` and sets values with `param name = value`. The tooling checks the values against the Bicep file's parameters. JSON parameter files still work too.

## Tooling

- The **Bicep CLI** is built into the Azure CLI: `az bicep build --file main.bicep` produces the ARM JSON; `az bicep decompile` goes the other way.
- `az deployment group create --template-file main.bicep` deploys a Bicep file directly; Azure PowerShell works the same way.
- The **Visual Studio Code** Bicep extension gives IntelliSense, validation and resource type completion.

## Modifying a Bicep file

- **Add a parameter**: `param tier string = 'Hot'`, then use it: `accessTier: tier`.
- **Change a property**: edit the value, for example `sku: { name: 'Standard_ZRS' }`.
- **Add a resource that references another**: use the other's symbolic name, such as `serverFarmId: plan.id`, and the dependency comes for free.

## Worked example

The team rewrites its client environment as `main.bicep` plus a `webapp.bicep` module. The plan and web app live in the module; `main.bicep` adds the storage account and calls the module. Each client has a `.bicepparam` file. The template that was 140 lines of JSON is now about 50 lines of Bicep, and reviews take minutes.

## Try it

1. In Cloud Shell, create `main.bicep` with the storage account above (`code main.bicep` opens an editor).
2. Run `az bicep build --file main.bicep` and open the `main.json` it creates. Compare the length and spot the `parameters()` expressions Bicep wrote for you.
3. Deploy with `az deployment group create -g <rg> --template-file main.bicep --parameters storageName=<unique name>`.
4. Add `param sku string = 'Standard_LRS'` with an `@allowed` decorator, use it in the resource, and deploy again with `sku=Standard_ZRS` to see validation reject or accept the value.
5. Clean up: delete the resource group.

## Common mistakes

- **Writing `dependsOn` everywhere.** Symbolic name references already create the dependency; extra entries only add clutter.
- **Forgetting `@secure()` on passwords.** Without it, the value can appear in deployment history.
- **Confusing the symbolic name with the Azure name.** `st` is only used inside the file; the `name` property is what appears in Azure.
- **Redeploying a shared resource to read it.** Use `existing` instead, so the file can't change something another team owns.

## Bicep or ARM JSON?

Both deploy through Resource Manager and give the same result. New work is usually written in Bicep because it's shorter and easier to review. You still need to **read** ARM JSON, because exported templates, many quickstart samples and older pipelines use it, and the exam shows both.

## Exam tips

- Bicep **compiles to ARM JSON**; anything ARM can deploy, Bicep can.
- Symbolic names create **implicit dependencies**.
- `@secure()` marks a secret parameter.
- `existing` refers to a resource without deploying it.
- Know how to read a module call and its `params`.

## Key terms

- **Bicep**: a language that compiles to ARM templates.
- **Decorator**: an `@` rule on a parameter, such as `@allowed`.
- **Symbolic name**: the name you use for a resource inside the file.
- **Module**: another Bicep file deployed from this one.
- **.bicepparam**: a Bicep parameter file.
