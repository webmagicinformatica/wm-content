# Security controls as infrastructure as code: secure Bicep defaults, deployment stacks and IaC scanning

An engineer fixes a production storage account at 2 a.m. by turning public network access back on "just for an hour". Three months later it's still on, nobody remembers why, and the next audit finds it. When security settings live only in the portal, they drift. When they live in code, they are **repeatable** (every environment gets the same settings), **reviewable** (changes go through pull requests) and **testable** (scanners check them before deployment).

## Secure defaults in Bicep modules

Put the secure settings into modules so every team gets them without thinking:

```bicep
@description('Storage account name')
param storageName string
param location string = resourceGroup().location

resource st 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: { name: 'Standard_ZRS' }
  kind: 'StorageV2'
  properties: {
    supportsHttpsTrafficOnly: true
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    publicNetworkAccess: 'Disabled'
  }
}
```

Typical secure defaults across services:

- **HTTPS only** and **TLS 1.2 minimum**.
- **Public network access disabled**, with private endpoints in the module.
- **Diagnostic settings** that send logs to the central Log Analytics workspace.
- **Managed identities** instead of keys and connection strings.

**Azure Verified Modules (AVM)** are Microsoft-maintained Bicep and Terraform modules, published in the public Bicep registry, that follow these practices. Start from them rather than writing every module yourself, and review their defaults against your own standard.

Use **parameters** for what differs between environments (names, SKUs, regions), not for security switches you never want turned off.

### No secrets in parameter files

- Mark sensitive parameters with **`@secure()`** so their values aren't logged or shown in deployment history.
- Don't put secret values in parameter files. Reference them from **Key Vault** instead (the `getSecret()` function in a `.bicepparam` file, or a Key Vault reference in a JSON parameter file). The vault needs **Azure Resource Manager for template deployment** access enabled.
- Better still, avoid the secret: give the resource a managed identity.

## Deploying security controls themselves

Bicep can deploy the controls, not only the resources, at the right scope with `targetScope`:

- **Role assignments** (`Microsoft.Authorization/roleAssignments`), for example a group's role on a resource group.
- **Policy assignments** and policy definitions at subscription or **management group** scope.
- **Resource locks** (`Microsoft.Authorization/locks`) on critical resources.
- **Diagnostic settings** (`Microsoft.Insights/diagnosticSettings`).

## Deployment stacks: stop drift and deletion

A **deployment stack** manages a set of resources as one unit. Two settings matter for security:

- **actionOnUnmanage**: what happens to a resource you remove from the template: `detachAll` (default: stop managing it), `deleteResources`, or `deleteAll` (also deletes managed resource groups).
- **deny settings**: a deny assignment on the managed resources. `denyDelete` blocks deletes; `denyWriteAndDelete` blocks changes and deletes. **Excluded principals** (up to five; use groups) and excluded actions let the pipeline or a break-glass group still work. A ReadOnly resource lock can't do this: it blocks everyone, the pipeline included.

```bash
az stack sub create --name stack-app-baseline --location eastus \
  --template-file main.bicep --deployment-resource-group rg-app-prod \
  --action-on-unmanage detachAll \
  --deny-settings-mode denyWriteAndDelete \
  --deny-settings-excluded-principals <pipeline-group-object-id>
```

Deny settings apply to the **control plane** only (they don't stop blob or secret operations), and only to resources the template defines. Place the stack at a **parent scope** (here, the subscription for resources in a resource group) so the people who work in the resource group can't edit the stack itself. Changing deny settings needs the **Azure Deployment Stack Owner** role; **Azure Deployment Stack Contributor** can manage stacks but not their deny settings.

## Preview, then guard

- Run **what-if** before deploying (`az deployment group what-if`, or the stack's own what-if preview) and read the changes in the pull request.
- **Azure Policy** is the guardrail that catches what IaC misses: resources created by hand, other teams' templates, or a module with a bad default. IaC sets the right value; Policy denies or audits the wrong one.

## Scanning templates

**Defender for Cloud DevOps security** connects your GitHub, Azure DevOps or GitLab environments. The **Microsoft Security DevOps** GitHub action or Azure DevOps extension runs IaC scanners in the pipeline:

- **Template Analyzer** (ARM and Bicep, includes PSRule rules);
- **Checkov** and **Terrascan** (Terraform, ARM, Kubernetes and more).

Set `categories: 'IaC'` to run only IaC tools. Findings appear in Defender for Cloud under **DevOps security**, and **pull request annotations** (a Defender CSPM capability) show them on the lines that changed, so the reviewer sees the problem before merging.

## Pipelines with least privilege

- Authenticate the pipeline with **workload identity federation** (OpenID Connect), so there's no client secret to leak.
- Give its identity only what it deploys: Contributor on the target resource group, plus **Role Based Access Control Administrator** with a condition if it creates role assignments, rather than Owner.

## Worked example

Contoso's app team opens a pull request that changes `main.bicep`. Microsoft Security DevOps runs Template Analyzer and Checkov; an annotation flags a new Key Vault with public network access enabled. The developer switches the module's parameter, the scan passes, and what-if shows only the expected changes. GitHub Actions signs in with workload identity federation and runs `az stack sub create` with `denyWriteAndDelete`, excluding the pipeline's group. When an engineer later tries to re-enable public access in the portal at 2 a.m., the deny assignment refuses the change.

## Try it

1. Save the storage Bicep above as `main.bicep` with a unique `storageName`.
2. Create a resource group, then run `az stack group create --name stack-demo --resource-group <rg> --template-file main.bicep --parameters storageName=<unique-name> --action-on-unmanage deleteAll --deny-settings-mode denyDelete`.
3. In the portal, try to delete the storage account and read the error.
4. Clean up: `az stack group delete --name stack-demo --resource-group <rg> --action-on-unmanage deleteAll --yes`, then delete the resource group.

## Exam tips

- Deny settings: **denyDelete** or **denyWriteAndDelete**, with excluded principals for the pipeline.
- **actionOnUnmanage** decides whether removed resources are detached or deleted.
- Use **@secure()** and Key Vault references; never secrets in parameter files.
- Microsoft Security DevOps runs **Template Analyzer** and **Checkov**; Azure Policy still guards what IaC misses.

## Key terms

- **Deployment stack**: a resource that manages a template's resources as a unit.
- **Deny settings**: a deny assignment a stack places on its managed resources.
- **Azure Verified Modules**: Microsoft-maintained IaC modules.
- **Workload identity federation**: token-based sign-in for pipelines without secrets.
