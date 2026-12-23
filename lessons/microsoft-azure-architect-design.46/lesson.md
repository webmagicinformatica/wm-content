# Automated deployment: Bicep, deployment stacks, template specs and pipelines

A platform team builds the same set of resources for every new product: a resource group, a storage account, a Key Vault, an App Service plan and a few role assignments. They do it by hand in the portal, so every environment is slightly different, a resource someone deleted in the portal comes back months later in a cost report, and nobody can say who changed the firewall rule last week. Automated deployment fixes all three.

## Infrastructure as code

- **Bicep** is Azure's native, declarative language. It compiles to ARM JSON templates, supports modules and has first-day support for new Azure features.
- **Terraform** is a multi-cloud alternative with its own state file; teams that already use it across clouds often keep it.
- **What-if** (`az deployment group what-if`) previews the changes a template would make before you apply it.
- **Azure Verified Modules** are Microsoft-maintained Bicep and Terraform modules that follow Well-Architected guidance.

## Deployment stacks

A **deployment stack** is an Azure resource that manages a group of resources deployed from one template as a unit.

- **Action on unmanage:** when you remove a resource from the template and update the stack, the stack can **detach** it or **delete** it, so the environment matches the file.
- **Deny settings:** `denyDelete` or `denyWriteAndDelete` place deny assignments on the managed resources, so people (except excluded principals) can't change or delete them outside the stack.
- Stacks can be created at resource group, subscription or management group scope.

## Sharing approved templates

- **Template specs** store templates in Azure as versioned resources; access is controlled with Azure RBAC, so teams deploy only approved designs.
- **Bicep registries** in Azure Container Registry share modules.
- **Azure Deployment Environments** lets developers create approved environments themselves from a catalogue of templates, with project-level policies and cost controls.

## Pipelines

- **GitHub Actions** or **Azure Pipelines** run validation, what-if and deployment on every change.
- Authenticate with **workload identity federation** (OpenID Connect): the pipeline exchanges its own token for a Microsoft Entra token, so there is no secret to store or rotate.
- Use **environments** with approvals and checks before production.
- Roll out applications safely: **App Service deployment slots** (deploy to staging, warm up, swap), **Container Apps revisions** with traffic splitting, or blue-green and canary releases on AKS.
- The **Azure Developer CLI** (`azd`) provisions infrastructure and deploys an app template with one command, useful for getting started.

## Worked example

The platform team:

1. Writes the standard product environment as a **Bicep** file using **Azure Verified Modules**.
2. Publishes it as a **template spec**; product teams have read access to the spec only.
3. Deploys each environment as a **deployment stack** with `--action-on-unmanage deleteResources` and `--deny-settings-mode denyWriteAndDelete`, so the portal can't drift it and removed resources are deleted.
4. A **GitHub Actions** workflow signs in with **workload identity federation**, runs `what-if` on pull requests and updates the stack after approval in the `production` environment.
5. Developers who need a short-lived test environment create one from **Azure Deployment Environments**.

## Try it

1. In Cloud Shell create `main.bicep`:

```bicep
param location string = resourceGroup().location
resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'st${uniqueString(resourceGroup().id)}'
  location: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
}
```

2. Run `az group create -n rg-az305-stack -l <region>`, then `az stack group create -n demo -g rg-az305-stack --template-file main.bicep --action-on-unmanage deleteAll --deny-settings-mode denyDelete`.
3. Try to delete the storage account in the portal and read the error.
4. Clean up: `az stack group delete -n demo -g rg-az305-stack --action-on-unmanage deleteAll --yes`, then `az group delete -n rg-az305-stack --yes`.

## Exam tips

- "Prevent manual changes to deployed resources" points to a deployment stack with deny settings.
- "Share approved templates with access control" points to template specs.
- "Developers create approved environments themselves" points to Azure Deployment Environments.
- "No secrets for pipeline authentication to Azure" points to workload identity federation.

## Key terms

- **Bicep:** Azure's declarative infrastructure-as-code language.
- **What-if:** a preview of the changes a deployment would make.
- **Deployment stack:** a resource that manages a template's resources as one unit.
- **Deny settings:** deny assignments a stack places on its managed resources.
- **Template spec:** a versioned template stored in Azure.
