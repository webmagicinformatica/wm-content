# Securing App Service and Azure Functions: authentication, managed identities, access restrictions and private endpoints

A web app on Azure App Service sits behind Azure Front Door. Its connection string is in plain text in the app settings, FTP is still on, and anyone who finds the `azurewebsites.net` address can skip Front Door and hit the app directly. Each of those is a common finding in a security review. The fixes are all settings on the app: authentication, transport, identity and network.

## Authentication

**Built-in authentication** (often called **Easy Auth**) runs in front of your code. It signs users in with **Microsoft Entra ID** or another provider (Microsoft account, Google, Facebook, X, Apple, or any OpenID Connect provider), validates tokens and passes the user's identity to your app in headers.

- Set **Restrict access** to **Require authentication**, so unauthenticated requests get a redirect (for browsers) or a 401 (for APIs) and never reach your code.
- The **token store** keeps users' tokens so the app can call downstream APIs on their behalf.
- For APIs, configure the allowed audiences and, if needed, allowed client applications.

## Transport

| Setting | Recommended value |
|---|---|
| **HTTPS Only** | On: HTTP requests are redirected to HTTPS |
| **Minimum inbound TLS version** | 1.2 (the default) or 1.3; set it for the SCM site too |
| **End-to-end TLS encryption** | On, so traffic from the App Service front ends to the workers is encrypted (Basic tier and above) |
| **Client certificates** | Require them (mutual TLS) for APIs that only known clients call |
| **FTP state** | Disabled, or FTPS only if you really need it |
| **SCM and FTP basic auth publishing credentials** | Off, so deployment uses Microsoft Entra ID instead of a shared password |

## Identity and secrets

Give the app a **managed identity** (system-assigned or user-assigned). Then:

- Use **Key Vault references** in app settings, for example `@Microsoft.KeyVault(SecretUri=https://kv-contoso.vault.azure.net/secrets/DbPassword/)`. The app resolves the secret with its identity; the setting holds only the reference. The identity needs **Key Vault Secrets User** (Azure RBAC) on the vault.
- Better still, connect to Azure SQL, Storage and Service Bus with the identity directly and store no secret at all.

## Inbound network

- **Access restrictions** are allow or deny rules in priority order, matched on IP range, **service tag**, virtual network subnet (with a service endpoint), or **HTTP headers**. To accept traffic only from *your* Front Door, allow the service tag **AzureFrontDoor.Backend** and add a header filter for **X-Azure-FDID** with your Front Door profile's ID. The service tag alone lets in every customer's Front Door.
- The **SCM site** (Kudu, used for deployment) has its own rules; you can make it use the main site's rules or set separate ones.
- A **private endpoint** gives the app a private IP in your virtual network and turns off public access to it, if you also disable public network access.

## Outbound network

**Virtual network integration** lets the app reach private resources. Turn on **outbound internet traffic routing** (formerly *route all*) so all outbound traffic follows your network's routes and NSGs, for example through Azure Firewall.

## Azure Functions

Functions run on App Service infrastructure, so everything above applies, with a few extras.

- **Authorization levels** for HTTP triggers: `anonymous`, `function` or `admin`. `function` needs a **function key** (per function) or a **host key** (all functions in the app); `admin` needs the master key. Keys are shared secrets: easy to leak, hard to trace. Prefer **Microsoft Entra ID** with built-in authentication, or put **Azure API Management** in front and validate tokens there.
- **Identity-based connections** for triggers and bindings: instead of a connection string in `AzureWebJobsStorage`, set `AzureWebJobsStorage__accountName` and give the function app's managed identity the right Storage roles. The same pattern works for Service Bus, Event Hubs and Cosmos DB.

## Monitoring and policy

**Defender for App Service** raises alerts such as suspicious requests, dangling DNS and attempts to run commands. Send **diagnostic logs** (HTTP logs, audit logs, IP security audit logs) to Log Analytics. Built-in **Azure Policy** definitions include "App Service apps should only be accessible over HTTPS", "App Service apps should use the latest TLS version" and FTP and managed identity checks.

## Worked example

Contoso's `app-orders` sits behind Front Door:

```bash
az webapp update -g rg-web -n app-orders --https-only true
az webapp config set -g rg-web -n app-orders \
  --min-tls-version 1.2 --ftps-state Disabled

az webapp identity assign -g rg-web -n app-orders

az webapp config access-restriction add -g rg-web -n app-orders \
  --rule-name frontdoor --priority 100 --action Allow \
  --service-tag AzureFrontDoor.Backend \
  --http-header x-azure-fdid=00000000-0000-0000-0000-000000000000
```

Then the database password moves to Key Vault, the app setting becomes a Key Vault reference, basic auth publishing credentials are turned off, and **Require authentication** is set with Microsoft Entra ID. A request straight to `app-orders.azurewebsites.net` now gets a 403.

## Try it

1. Create a Free or Basic web app in a test resource group.
2. Turn on HTTPS Only, set minimum TLS 1.2 and disable FTP.
3. Add an access restriction that allows only your own IP, and test from another network.
4. Assign a system-assigned identity and add a Key Vault reference to a test secret.
5. Clean up: delete the resource group (and purge the test vault if you created one).

## Exam tips

- Users must sign in before code runs: **built-in authentication** with **Require authentication**.
- Only your Front Door: **service tag AzureFrontDoor.Backend plus the X-Azure-FDID header**.
- Secrets out of app settings: **managed identity + Key Vault references**.
- Functions: keys are shared secrets; prefer **Entra ID** and **identity-based connections**.

## Key terms

- **Easy Auth**: App Service built-in authentication.
- **SCM site**: the Kudu deployment endpoint of an app.
- **Key Vault reference**: an app setting that points to a Key Vault secret.
