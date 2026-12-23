# Keyless and secure: managed identity, Azure RBAC roles and Key Vault for Foundry

A developer pastes an API key into a script to get a demo working. The script ends up in a repository, the repository is shared, and now anyone who reads it can call your models and run up your bill. Keys are long-lived, easy to copy and hard to trace to a person. In Microsoft Foundry you can avoid them almost entirely by using **Microsoft Entra ID** tokens, **managed identities** and **Azure role-based access control (RBAC)**.

## Keyless credentials

With keyless access, code asks Microsoft Entra ID for a short-lived **token** and sends that instead of a key. In Python, `DefaultAzureCredential` from the `azure-identity` package does this for you. It tries several sources in order and uses the first that works:

- on a developer machine, your **Azure CLI** sign-in (`az login`) or your editor's sign-in;
- in Azure, the app's **managed identity**;
- in a pipeline, a workload identity or service principal.

The same code runs everywhere, with no secret in it:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
client = project.get_openai_client()
```

The Foundry **project endpoint** accepts Microsoft Entra ID only, so this is the normal way to call it. A token is only half the story, though: the identity behind it also needs a **role** that allows the call.

## Turn off keys

Once every app uses Microsoft Entra ID, disable key authentication on the Foundry resource by setting the `disableLocalAuth` property to `true`. After that, keys stop working even if one has leaked:

```bash
az resource update --ids <foundry-resource-id> --set properties.disableLocalAuth=true
```

Check first that no app, script or connection still uses a key, or it will start failing with 401 errors.

## Foundry roles

| Role | What it allows |
|---|---|
| **Foundry User** | Use models, agents and projects: build and call, but not manage the resource |
| **Foundry Project Manager** | Manage projects and assign the Foundry User role to others |
| **Foundry Account Owner** | Manage the Foundry resource, such as deployments and settings |
| **Foundry Owner** | Full control, including access management |
| **Cognitive Services User** | Data calls to Foundry Tools, such as Azure Speech or Azure Language |

These roles were formerly named Azure AI User, Azure AI Project Manager and so on, so older material may use those names. Most developers and apps need only **Foundry User**.

## Roles on related services

A Foundry solution usually touches other services, and each has its own data roles:

- **Search Index Data Reader** on Foundry IQ (Azure AI Search) to query an index; **Search Index Data Contributor** to load documents into it.
- **Storage Blob Data Reader** on a storage account to read files, for example source documents for an indexer.

Control-plane roles such as Owner or Contributor let you manage a resource, but they don't automatically let you read its data. That is a common reason for a 403 error.

## Managed identities

A **managed identity** is an identity in Microsoft Entra ID that Azure creates and rotates for you. There is no password to store.

- **System-assigned**: tied to one resource, such as one container app. It is deleted with the resource.
- **User-assigned**: a standalone resource you attach to one or more apps. It survives when an app is rebuilt, and several apps can share one set of role assignments.

Foundry projects have their own managed identity too. Agents and Foundry IQ use it to reach other services, such as a storage account or a search index, so grant that identity the data roles it needs.

## Key Vault for the secrets you can't avoid

Some things still need a secret, for example a third-party weather API that only accepts a key. Store it in **Azure Key Vault**, give the app's managed identity permission to read secrets, and read it at run time:

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

vault = SecretClient(vault_url="https://example-vault.vault.azure.net", credential=DefaultAzureCredential())
weather_key = vault.get_secret("weather-api-key").value
```

Never put a secret in code, in a prompt, in agent instructions or in a plain-text environment file. A model can repeat anything it sees.

## Role policies

- Assign roles at the **narrowest scope** that works: the project or resource, not the whole subscription.
- Assign roles to **groups**, not individuals, so joiners and leavers are handled in one place.
- Use **Azure Policy** to enforce settings across subscriptions, for example to deny Foundry resources that still allow key authentication.

## A worked example

A support app runs in Azure Container Apps and uses an agent with a search index:

1. The container app gets a **user-assigned managed identity**.
2. That identity gets **Foundry User** on the Foundry resource.
3. The project's managed identity gets **Search Index Data Reader** on the search service.
4. A partner API key lives in **Key Vault**, readable by the app's identity.
5. `disableLocalAuth` is set to `true`, and an Azure Policy keeps it that way.

## Try it

1. In the Azure portal, open your Foundry resource and choose **Access control (IAM)**. Find your own role assignment.
2. Run a short script with `DefaultAzureCredential` from Azure Cloud Shell or a machine signed in with `az login`, and confirm it works with no key.
3. Under **Keys and Endpoint**, notice the keys you no longer need.
4. Nothing new was created, so there is nothing to clean up.

## Exam tips

- "No secrets in code" points to **managed identity** with `DefaultAzureCredential`.
- "Let a developer use models and agents but not manage the resource" points to **Foundry User**.
- "Block key-based access" points to **disableLocalAuth**, enforced with **Azure Policy**.
- A 403 on a search index usually means a missing **Search Index Data** role, not a missing Foundry role.
- A third-party key belongs in **Azure Key Vault**, read by a managed identity.

## Key terms

- **Managed identity**: an Entra ID identity for an Azure resource, with no password to manage.
- **DefaultAzureCredential**: a credential that tries common sign-in sources in order.
- **disableLocalAuth**: the resource setting that turns off key authentication.
- **Scope**: where a role assignment applies, from management group down to a single resource.
- **Azure Key Vault**: a managed store for secrets, keys and certificates.
