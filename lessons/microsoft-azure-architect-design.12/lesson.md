# Managed identities and workload identity federation: apps without secrets

A connection string with a password sits in an app's configuration file. It's copied into a pipeline variable, then into a developer's laptop, then into a support ticket. One day it leaks. The safest secret is the one that doesn't exist, and on Azure, most apps don't need one.

## Why service principal secrets are a problem

An application that calls Azure needs an identity. A **service principal** is the identity of an app registration in Microsoft Entra ID. It can authenticate with a **client secret** or a **certificate**, but both have to be stored, rotated before they expire, and protected from leaking. Expired secrets cause outages; leaked ones cause breaches.

## Managed identities

A **managed identity** is an identity that Azure creates and manages for a resource. Azure handles the credentials and rotates them; your code never sees them. There are two types:

| | System-assigned | User-assigned |
|---|---|---|
| Created | As part of one resource | As a standalone Azure resource |
| Lifecycle | Deleted with the resource | Independent; survives resource deletion |
| Sharing | One resource only | Can be attached to many resources |
| Typical use | One app with its own permissions | Many instances or apps that need the same access; identities that must exist before the resource |

Many services support managed identities, including **Azure App Service**, **Azure Functions**, **Azure Virtual Machines** and scale sets, **Azure Container Apps**, **Azure Kubernetes Service**, **Azure Data Factory**, **Azure Logic Apps** and **Azure API Management**.

## How code uses it

Inside the resource, code asks a local endpoint for a token, and Azure SDKs do this for you through **DefaultAzureCredential** (or **ManagedIdentityCredential**):

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

client = SecretClient("https://kv-shop-prod.vault.azure.net", DefaultAzureCredential())
password = client.get_secret("db-password").value
```

The same code runs on a developer's machine using their Azure CLI sign-in, and in Azure using the managed identity.

Then grant the identity a role at the narrowest scope: **Key Vault Secrets User** on one vault, **Storage Blob Data Contributor** on one storage account. Many services also accept Microsoft Entra tokens directly, so the database password disappears too: Azure SQL Database, Azure Database for PostgreSQL, Azure Cosmos DB, Azure Service Bus and Azure Event Hubs support Entra authentication.

## Workload identity federation

Some workloads run **outside** Azure or where a managed identity can't be attached: a GitHub Actions workflow, a Kubernetes pod, a job in another cloud. **Workload identity federation** lets a Microsoft Entra app (or a user-assigned managed identity) **trust tokens from an external identity provider**. The external workload presents its own token (for example GitHub's OIDC token), Microsoft Entra ID checks the issuer and subject you configured, and returns an access token. No secret is stored anywhere.

Common uses:

- **GitHub Actions** deploying to Azure with `azure/login` and OIDC.
- **AKS workload identity:** a Kubernetes service account federated with a user-assigned managed identity.
- Workloads in other clouds or on-premises Kubernetes.

## Worked example

A web app on App Service reads a database password from Key Vault, writes files to Blob Storage and is deployed by GitHub Actions.

- The app gets a **system-assigned managed identity** with **Key Vault Secrets User** on its vault and **Storage Blob Data Contributor** on its storage account. Better still, the database moves to Microsoft Entra authentication and the password goes away.
- A nightly job runs in ten Container Apps replicas that need the same access, so they share one **user-assigned managed identity**.
- The GitHub workflow uses **workload identity federation** with a federated credential for the `main` branch and **Contributor** on the app's resource group only.

## Try it

1. Create a user-assigned identity: `az identity create -g rg-az305-id -n id-az305-demo` (create the resource group first with `az group create -n rg-az305-id -l westeurope`).
2. Show its client ID and principal ID: `az identity show -g rg-az305-id -n id-az305-demo --query "{client:clientId, principal:principalId}"`.
3. In the portal, open the identity's **Federated credentials** tab and look at the GitHub Actions scenario (don't save one unless you have a repository).
4. Clean up: `az group delete -n rg-az305-id --yes`.

## Exam tips

- "No credentials in code or configuration" points to a managed identity.
- "Several resources share the same permissions" or "identity must survive redeployment" points to user-assigned.
- "Pipeline outside Azure must deploy without stored secrets" points to workload identity federation.
- Grant the identity a role at the narrowest scope; prefer Entra authentication to database passwords.

## Key terms

- **Service principal:** the identity of an application in Microsoft Entra ID.
- **Managed identity:** an identity Azure manages for a resource, with no secret to handle.
- **DefaultAzureCredential:** the SDK credential that picks the right sign-in method for the environment.
- **Workload identity federation:** trusting an external token instead of storing a secret.
