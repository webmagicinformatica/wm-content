# Infrastructure as code on Azure: Azure Resource Manager, ARM templates and Bicep

A team builds a test environment by clicking through the portal: a virtual network, two VMs, a storage account. It works. A month later, they need an identical environment for a new customer, and nobody remembers every setting. With **infrastructure as code**, the environment is described in a file, and building another copy is one command.

## Infrastructure as code

**Infrastructure as code (IaC)** means describing your infrastructure in **files** instead of building it by hand. Those files are:

- Kept in **source control** (such as Git), so every change is tracked.
- **Reviewed** like application code before they're used.
- **Deployed the same way every time**, so test, staging and production match.

### Declarative versus imperative

- **Imperative** code lists the **steps**: create this, then that, then configure this (a script).
- **Declarative** code describes **what you want**: "a VNet with two subnets and a storage account". The platform works out the steps. **ARM templates** and **Bicep** are declarative.

## Azure Resource Manager

**Azure Resource Manager (ARM)** is the **deployment and management service** for Azure. **Every** request to create, change or delete a resource goes through it, whether it comes from the **portal**, the **Azure CLI**, **Azure PowerShell**, an **SDK** or the **REST API**.

Because everything passes through one layer, Resource Manager can apply the same controls to every request:

- **Authentication** and **Azure RBAC** (who can do it).
- **Azure Policy** (is it allowed).
- **Resource locks** (is it protected).
- **Tags** and **resource groups** for organisation.

## ARM templates

An **ARM template** is a **JSON** file that declares the resources to deploy, with parameters and variables. Benefits:

| Benefit | What it means |
|---|---|
| **Declarative** | Say what you want, not how |
| **Repeatable** | Deploy many times with the same result (**idempotent**) |
| **Orchestration** | Resource Manager works out the **order** and deploys independent resources **in parallel** |
| **Modular** | Split into smaller templates and link them |
| **Validation** | Templates are checked **before** deployment starts |
| **Tracked** | Each deployment is recorded in the resource group's history |
| **What-if** | Preview changes before applying them |

## Bicep

**Bicep** is a **simpler language** for the same Azure deployments. It's shorter and easier to read than JSON, with better tooling in editors such as Visual Studio Code. Bicep files **compile to ARM template JSON**, so anything an ARM template can do, Bicep can do too.

```bicep
resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'stdemo${uniqueString(resourceGroup().id)}'
  location: resourceGroup().location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
}
```

## Template specs and deployment stacks

Two Resource Manager features build on templates:

- **Template specs** store a template **as an Azure resource**, with versions and RBAC, so teams can share approved templates (for example "a compliant storage account") and deploy them from the portal or the command line.
- **Deployment stacks** manage a group of resources **as one unit**: they can **deny changes** to the managed resources and **clean up** resources that are removed from the template.

Together with Azure Policy, these replace **Azure Blueprints**, which is being retired.

## Other IaC tools

Many teams use **Terraform**, a popular third-party IaC tool that also deploys to Azure (and other clouds) through Resource Manager.

## A worked example

1. The team writes a **Bicep** file for the VNet, two VMs and a storage account, with parameters for name and region.
2. They store it in **Git**, and colleagues review the change.
3. They run **what-if**, then deploy to a new resource group for the new customer.
4. **Resource Manager** creates the VNet and storage account **in parallel**, then the VMs.
5. Running the same file again changes nothing, because the environment already matches.

## Exam tips

- **Azure Resource Manager** is the **management layer** for all Azure requests.
- **ARM templates** = **JSON**, declarative, repeatable; **Bicep** = simpler syntax that **compiles to ARM JSON**.
- **Infrastructure as code** = infrastructure in files, in source control, deployed consistently.

## Key terms

- **Declarative**: describing the end state rather than the steps.
- **Idempotent**: running it again gives the same result.
