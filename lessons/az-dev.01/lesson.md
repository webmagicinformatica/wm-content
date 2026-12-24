# Azure SDKs for Python: client libraries, DefaultAzureCredential and retries

Your Python service reads a secret, sends a message and writes a database item. It works on your laptop; now it has to run in Azure, and a reviewer asks where the keys are kept. The best answer is that there are none. The Azure SDK for Python and the `azure-identity` package let the same code sign in as you on your laptop and as a managed identity in Azure, with no secret in the code, the image or the settings.

## One library per service

The Azure SDK for Python is a family of client libraries, one package per service, installed with `pip`:

| Package | What it talks to |
|---|---|
| `azure-cosmos` | Azure Cosmos DB items and queries |
| `azure-servicebus` | Azure Service Bus queues and topics |
| `azure-keyvault-secrets` | Secrets in Azure Key Vault |
| `azure-identity` | Credentials for all of the above |

There are two kinds of library, and they are easy to mix up:

- **Management libraries** (`azure-mgmt-*`, for example `azure-mgmt-resource`) create and configure resources through Azure Resource Manager. They need a subscription ID and an Azure RBAC role such as Contributor.
- **Data-plane (client) libraries** work with the data inside a resource: secrets, messages, items. They need the resource's endpoint and a data-plane role.

Contributor on a key vault lets you manage the vault, but it does not let you read its secrets.

## The client pattern

Every data-plane library follows the same pattern: create a client with an **endpoint** and a **credential**, call its methods, and close it when you finish (or use it as a context manager). Create a client once and reuse it. Most libraries also ship an async client in an `aio` module, for example `azure.keyvault.secrets.aio`, which needs an async transport such as `aiohttp`.

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

credential = DefaultAzureCredential()

with SecretClient(
    vault_url="https://my-vault.vault.azure.net",
    credential=credential,
    retry_total=5,
) as client:
    secret = client.get_secret("db-password")
    print(secret.properties.version)
```

## DefaultAzureCredential: a key ring

`DefaultAzureCredential` is a key ring that tries each key in turn until one opens the door:

1. **Environment variables** that describe a service principal (`AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and a secret or certificate).
2. **Workload identity**, used by pods on Kubernetes.
3. **Managed identity**, when the code runs on an Azure resource that has one.
4. **Developer tools**: the Azure CLI, Azure PowerShell and the Azure Developer CLI, using the account you signed in with.

The exact list changes between versions, so check the current `azure-identity` documentation. In Azure the managed identity answers; on your laptop there is no managed identity, so the chain falls through to `az login`. The same code runs in both places.

If a resource has a **user-assigned** managed identity (or several), tell the credential which one to use: `DefaultAzureCredential(managed_identity_client_id="<client-id>")`, or use `ManagedIdentityCredential(client_id="<client-id>")` directly when you want only managed identity in production.

## Roles instead of keys

Keys and connection strings still exist, but treat them as the fallback. With Microsoft Entra credentials, access comes from a **data-plane role** assigned to the identity:

| To do this | Assign this role |
|---|---|
| Read secrets | Key Vault Secrets User |
| Send messages | Azure Service Bus Data Sender |
| Read and write Cosmos DB items | Cosmos DB Built-in Data Contributor |

A common surprise: you switch from a key to a credential and get **403 Forbidden**. The code is fine; the role assignment is missing, at the wrong scope, or has not taken effect yet.

## Retries, timeouts and errors

The SDKs retry transient failures for you, such as **429 Too Many Requests** and **503 Service Unavailable**, with **exponential back-off** (each wait is longer than the last). When the service sends a `Retry-After` header, the SDK waits at least that long. Tune it with client keyword arguments such as `retry_total`, `retry_backoff_factor`, `connection_timeout` and `read_timeout`; check the documentation for the defaults.

When a call fails for good, the SDK raises an exception from `azure.core.exceptions`:

```python
from azure.core.exceptions import ResourceNotFoundError, HttpResponseError

try:
    client.get_secret("missing")
except ResourceNotFoundError:
    print("No such secret")
except HttpResponseError as e:
    print("Failed with status", e.status_code)
```

To see requests and credential attempts, set the `azure` logger to DEBUG and add a handler; pass `logging_enable=True` to a client for full HTTP details.

## Third-party drivers

Some services use open-source drivers: **psycopg** for Azure Database for PostgreSQL and **redis-py** for Azure Managed Redis. Both can use Microsoft Entra ID: a token from the same credential becomes the PostgreSQL password, and redis-py has an Entra credential provider package.

## Try it

You need an Azure subscription and Azure Cloud Shell (Bash). A Standard key vault costs very little for a few operations; check the current pricing page.

1. Create a resource group and a vault that uses Azure RBAC (the vault name must be globally unique):
   ```bash
   az group create --name rg-sdk-demo --location eastus
   az keyvault create --name kv-sdk-demo-12345 --resource-group rg-sdk-demo --enable-rbac-authorization true
   ```
2. Give yourself a role that can manage secrets, then add one:
   ```bash
   VAULT_ID=$(az keyvault show --name kv-sdk-demo-12345 --query id -o tsv)
   ME=$(az ad signed-in-user show --query id -o tsv)
   az role assignment create --assignee $ME --role "Key Vault Secrets Officer" --scope $VAULT_ID
   az keyvault secret set --vault-name kv-sdk-demo-12345 --name db-password --value demo-only
   ```
   If the last command returns 403, wait a few minutes for the role to take effect and try again.
3. Install the libraries: `pip install azure-identity azure-keyvault-secrets`.
4. Save the client example above as `read_secret.py`, change the vault URL, and run it with `python3 read_secret.py`. It prints the secret's version.
5. Clean up: `az group delete --name rg-sdk-demo --yes`, then `az keyvault purge --name kv-sdk-demo-12345` so the soft-deleted vault is removed and its name is free.

## Exam tips

- "Same code on a developer machine and in Azure, no secrets" points to `DefaultAzureCredential` with a managed identity.
- A user-assigned identity needs its **client ID** passed to the credential; a system-assigned one does not.
- A 403 after switching from keys to Entra ID means a missing **data-plane role**, not a code bug. Contributor or Owner alone does not grant data access.
- In the exam, a 429 response is handled by the SDK's built-in retry with exponential back-off and `Retry-After`; tune it rather than writing your own loop.
- `azure-mgmt-*` creates resources; the data-plane libraries use them.

## Key terms

- **DefaultAzureCredential**: a credential that tries several sign-in methods in order.
- **Managed identity**: an identity in Microsoft Entra ID that Azure manages for a resource, with no secret to store.
- **Exponential back-off**: waiting longer after each failed attempt before retrying.
