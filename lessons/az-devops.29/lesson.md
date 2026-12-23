# Configuration management for application infrastructure: Azure App Configuration, Key Vault references and Azure Machine Configuration

A production outage turns out to have a simple cause: a timeout value was changed by hand on one server months ago, and the new servers built last night don't have it. Nobody can say what the "right" configuration is, because it only ever lived on the machines. Configuration management means the right configuration is written down, versioned and applied automatically, at every layer.

## Three layers of configuration

It helps to split configuration into three layers, each with its own tools:

| Layer | What it covers | Typical tools on Azure |
|---|---|---|
| Infrastructure | Resources: networks, app services, databases, VMs | Bicep, ARM templates, Terraform |
| Inside the machines | Operating system settings, packages, services, files | Azure Machine Configuration, Ansible, Chef, cloud-init |
| Application | App settings, feature flags, secrets | Azure App Configuration, Azure Key Vault |

Every layer belongs in **source control**, changes through a **pull request**, and reaches environments through a **pipeline**.

## Infrastructure: Bicep, ARM or Terraform

All three are **declarative** (you describe the end state, not the steps) and **idempotent** (deploying the same code twice gives the same result).

- **Bicep** is the Azure-native language that compiles to ARM templates. Azure itself is the source of truth, so there is no state file to manage. It is the natural choice for Azure-only estates.
- **ARM templates** are the JSON format underneath. Bicep is easier to read and write for new work.
- **Terraform** works across many clouds and services through providers. It keeps a **state file**, which must be stored remotely (for example in an Azure Storage account), locked during runs and protected, because it can contain sensitive values.

**Drift** is the difference between the code and what is really deployed. Detect it with `az deployment group what-if` for Bicep or `terraform plan` for Terraform, and fix it by redeploying from source, not by editing resources by hand.

## Inside the machines: Azure Machine Configuration

**Azure Machine Configuration**, formerly Azure Policy Guest Configuration, audits and applies settings inside Azure virtual machines and Azure Arc-enabled servers.

- Configurations are packages built from PowerShell Desired State Configuration (DSC) resources.
- You assign them through **Azure Policy**, so compliance shows up next to your other policy results.
- An assignment can only audit, or it can apply the settings and correct drift automatically.
- Machines need the machine configuration extension and a managed identity.

**Azure Automation State Configuration** is being retired, and Machine Configuration is its successor. Check the current documentation for the retirement date and the migration guidance.

Alternatives exist when you already use them: **Ansible** (agentless, over SSH or WinRM), **Chef**, or **cloud-init** for settings applied once, when a Linux VM first starts. For containers and App Service, there is often nothing to configure inside the machine: the image or the platform covers it.

## Application configuration: App Configuration and Key Vault references

- **Azure App Configuration** stores settings and feature flags centrally. Every instance reads the same values, and changes don't need a redeployment.
- **Labels** hold different values for the same key, for example `Checkout:PageSize` with the label `Development` and the label `Production`. The app loads the label for its environment.
- **Key Vault references** keep secrets out of App Configuration: the store holds a pointer to a secret in Azure Key Vault, and the app resolves it with its own managed identity. App Service and Azure Functions app settings support Key Vault references too.

## A strategy that holds together

1. Everything in **source control**: Bicep or Terraform files, machine configuration packages, and the key-values for App Configuration (for example as a JSON file imported by the pipeline).
2. Every change through a **pull request**, with a reviewer.
3. **Tests** before deployment: Bicep linting, what-if or plan output posted to the pull request, and Azure Policy checks.
4. **Deployment by pipeline** only, with service connections that use workload identity federation.
5. **Drift detection** on a schedule, and drift fixed by redeploying.

## Worked example

A pipeline for the app `octo-app` checks infrastructure drift, then sets a production setting and a secret reference:

```bash
az deployment group what-if --resource-group rg-octo-app --template-file main.bicep

az appconfig kv set --name octo-app-config --key Checkout:PageSize --value 20 --label Production --yes

az appconfig kv set-keyvault --name octo-app-config --key Db:Password --label Production --secret-identifier https://kv-octo-app.vault.azure.net/secrets/DbPassword --yes
```

The what-if output lists what would be created, changed or deleted; an unexpected change means someone edited the resource by hand. The second command writes a plain setting with the `Production` label. The third writes a Key Vault reference, so the password itself stays in the vault.

## Try it

1. Create an App Configuration store on the Free tier and a key vault in a test resource group, with a secret named `DbPassword`.
2. Run the two `az appconfig` commands above with your own names.
3. In the portal, open **Configuration explorer** and filter by the `Production` label.
4. If you have a Bicep file for the resource group, run the what-if command and read the output.
5. Clean up: delete the resource group, then purge the soft-deleted key vault from **Key vaults > Manage deleted vaults**. If your App Configuration store appears under its deleted stores list, purge it there too.

## Exam tips

- Bicep for Azure-only infrastructure with no state file; Terraform for multi-cloud, with remote state.
- Azure Machine Configuration configures settings inside machines and is assigned through Azure Policy; it succeeds Azure Automation State Configuration.
- Azure App Configuration with labels holds per-environment settings; Key Vault references keep secrets in Key Vault.
- Detect drift with what-if or plan, and fix it by redeploying from source.

## Key terms

- **Idempotent**: applying the same configuration again gives the same result.
- **Drift**: the difference between the declared configuration and the real one.
- **Label**: an App Configuration tag that gives one key different values, often per environment.
- **Desired State Configuration (DSC)**: a PowerShell framework for declaring settings inside a machine.
