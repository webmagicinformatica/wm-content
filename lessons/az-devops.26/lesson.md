# Azure Key Vault for applications and pipelines: secrets, keys, certificates and access

A database password sits in three places: an app setting, a pipeline variable and a developer's notes. When it has to change, nobody is sure where it is used. Azure Key Vault gives secrets, keys and certificates one home, with access control, versions, audit logs and protection against accidental deletion.

## What Key Vault stores

- **Secrets**: any sensitive string, such as a connection string, a password or an API token. Key Vault stores it and returns it to callers who are allowed to read it.
- **Keys**: cryptographic keys used for encryption, decryption, signing and verification. Software-protected keys are available in the Standard tier; HSM-protected keys, kept in hardware security modules, need the Premium tier. The private part of a key never leaves the vault: callers ask Key Vault to sign or decrypt.
- **Certificates**: X.509 certificates with a policy. Key Vault can create self-signed certificates, or request and **renew them automatically** from integrated certificate authorities.

For keys that must sit in a single-tenant HSM pool that only your organization uses, **Azure Key Vault Managed HSM** is a separate service, validated to FIPS 140-3 Level 3. It holds keys only.

## Controlling who can read what

There are two permission models. Choose one per vault.

| | Azure RBAC (recommended) | Access policies (legacy) |
|---|---|---|
| Where it is set | Role assignments on the vault, or on a single secret, key or certificate | A list of policies on the vault |
| Granularity | Per vault or per item | Per vault only |
| Fits with | The same RBAC model as the rest of Azure, Privileged Identity Management | Older deployments |

Common built-in roles:

- **Key Vault Secrets User**: read secret values. Give this to apps and pipelines that only need to read.
- **Key Vault Secrets Officer**: create, update and delete secrets.
- **Key Vault Crypto User**: use keys for cryptographic operations.
- **Key Vault Reader**: read metadata, such as names and properties, but **not** secret values.
- **Key Vault Administrator**: everything on the data plane.

Managing the vault itself (creating it, changing its network rules) is a control-plane action, covered by roles such as Contributor. A Contributor can't read secret values under the RBAC model unless they also have a data role.

## Network access

By default a vault accepts requests from any network, if the caller is authorized. Tighten it with:

- The **firewall**: allow only chosen virtual networks and public IP ranges.
- **Private endpoints**: give the vault a private IP address in your virtual network and turn public access off.
- **Trusted services**: an exception that lets trusted Microsoft services reach a vault behind the firewall.

Remember that a Microsoft-hosted agent or a GitHub-hosted runner comes from a public IP address, so it can't reach a vault that only allows a private endpoint. Use a self-hosted agent or runner inside the network.

## Protection and life cycle

- **Soft delete** is always on. A deleted vault or item can be recovered during the retention period, which you set when you create the vault.
- **Purge protection** stops anyone, even an administrator, from permanently deleting an item before the retention period ends. Once it is turned on, it can't be turned off. Turn it on for production vaults, especially those holding encryption keys.
- **Versions**: each update creates a new version, and callers can ask for the latest version or a specific one.
- **Rotation**: keys can have a rotation policy that creates new versions on a schedule. Set expiry dates on secrets, and use **Azure Event Grid** events such as "secret near expiry" to start an automated rotation or alert the owner.

## How apps read secrets

Apps should read secrets with a **managed identity** that has the Key Vault Secrets User role, never with a stored credential.

- **App Service and Azure Functions** support **Key Vault references** in app settings. The app sees a normal setting; the platform fetches the value with the app's managed identity.
- **Azure App Configuration** also supports Key Vault references; the application resolves them with its own identity.
- Pipelines read secrets at run time: the `AzureKeyVault@2` task in Azure Pipelines, or an Azure sign-in followed by an `az keyvault secret show` command in GitHub Actions.

## Worked example

Create an RBAC vault with purge protection, add a secret, let the web app's managed identity read it, and reference it from an app setting:

```bash
az keyvault create --name kv-octo-app --resource-group rg-octo-app --location westeurope --enable-rbac-authorization true --enable-purge-protection true

az keyvault secret set --vault-name kv-octo-app --name DbPassword --value "$DB_PASSWORD"

APP_PRINCIPAL=$(az webapp identity assign --name octo-app --resource-group rg-octo-app --query principalId --output tsv)
VAULT_ID=$(az keyvault show --name kv-octo-app --query id --output tsv)
az role assignment create --assignee-object-id "$APP_PRINCIPAL" --assignee-principal-type ServicePrincipal --role "Key Vault Secrets User" --scope "$VAULT_ID"

az webapp config appsettings set --name octo-app --resource-group rg-octo-app --settings "DbPassword=@Microsoft.KeyVault(VaultName=kv-octo-app;SecretName=DbPassword)"
```

You need a data role yourself, such as Key Vault Secrets Officer, to run the second command on an RBAC vault. The app now reads `DbPassword` like any setting, and the value lives only in the vault.

## Try it

1. Create a test resource group and a web app on a free plan, then run the commands above with your own names (set `DB_PASSWORD` to any test value first). Use your own vault name (vault names are globally unique) and leave out `--enable-purge-protection` so you can clean up fully.
2. Open the web app's **Environment variables** page and check that the reference shows a green status.
3. Update the secret, and look at its **Versions** list in the portal.
4. Clean up: delete the resource group, then purge the soft-deleted vault from **Key vaults > Manage deleted vaults**.

## Exam tips

- Use Azure RBAC for new vaults; Key Vault Secrets User is the least-privilege role for reading secrets.
- Key Vault Reader sees metadata only, not secret values.
- Purge protection can't be turned off once enabled; soft delete is always on.
- Apps read secrets with managed identities and Key Vault references, not stored credentials.
- Managed HSM is the choice for single-tenant, FIPS 140-3 Level 3 key storage.

## Key terms

- **Data plane**: operations on the vault's contents, such as reading a secret.
- **Control plane**: operations on the vault resource itself, such as changing network rules.
- **Key Vault reference**: an app setting that points to a secret instead of holding its value.
- **Purge**: permanent deletion of a soft-deleted item.
