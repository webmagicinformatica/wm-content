# Application configuration: Azure App Configuration, feature flags and Key Vault references

Twenty microservices each keep their settings in their own files. To change the payment provider's timeout, someone edits twenty files and redeploys twenty services, and one of them always gets missed. The product team also wants to show a new checkout page to 10% of users first, without a release. Both needs point to the same design: take configuration out of the code and manage it in one place.

## What goes where

- **Code:** behaviour that changes only with a release.
- **Configuration:** values that change between environments or over time: endpoints, timeouts, limits, feature switches. These go in **Azure App Configuration**.
- **Secrets:** passwords, connection strings with keys, certificates. These go in **Azure Key Vault**, never in App Configuration values or app settings in plain text.

## Azure App Configuration

A managed store for application settings:

- **Key-values** with hierarchical names (`Payments:TimeoutSeconds`).
- **Labels** to hold different values for the same key, for example per environment (`dev`, `prod`) or version.
- **History** and **point-in-time restore** of settings; **snapshots** freeze a set of values for a release.
- **Geo-replicas** in other regions for resilience and lower latency.
- **Private endpoints** and **Microsoft Entra ID** access with the **App Configuration Data Reader** role through a managed identity.
- Import and export from files, and integration with deployment pipelines.

## Feature flags

App Configuration stores **feature flags** that apps read through the Microsoft feature management libraries.

- A flag is on or off, optionally with **filters**: **percentage** (a share of users), **targeting** (named users or groups, with a rollout percentage), and **time window** (on between two dates).
- **Variants** let one flag serve different values, for A/B tests.
- Turning a feature off is a setting change, so a bad feature can be switched off in seconds without a rollback.

## Key Vault references

A **Key Vault reference** is a setting whose value points to a secret in Key Vault. The app (through the App Configuration provider) or the platform (for App Service and Azure Functions app settings) resolves the reference with its managed identity. Developers see the setting name, not the secret.

## Dynamic refresh

Apps can reload configuration without a restart:

- **Sentinel key:** the app watches one key; when you change it after updating others, every app refreshes its cached settings.
- **Push refresh:** App Configuration sends change events through **Azure Event Grid**, and apps refresh on the event.
- Set a sensible refresh interval to avoid calling the store on every request.

## Worked example

1. All twenty microservices read shared settings from one **App Configuration** store with labels `dev`, `test` and `prod`.
2. The payment timeout is one key; changing it and the sentinel key updates every service within the refresh interval.
3. The payment provider's API key stays in **Key Vault**; App Configuration holds a **Key Vault reference** to it.
4. The new checkout page is behind a feature flag with a **targeting filter** at 10% of users, rising to 50% and then 100%.
5. Each service uses a **managed identity** with App Configuration Data Reader and Key Vault Secrets User.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-cfg -l <region>`, then `az appconfig create -n <unique> -g rg-az305-cfg -l <region> --sku Free`.
2. Add a setting: `az appconfig kv set -n <unique> --key Payments:TimeoutSeconds --value 30 --label prod --yes`.
3. Add a feature flag: `az appconfig feature set -n <unique> --feature NewCheckout --yes`.
4. List them: `az appconfig kv list -n <unique> -o table`.
5. Clean up: `az group delete -n rg-az305-cfg --yes`.

## Exam tips

- "Settings shared by many services, changed without redeploying" points to Azure App Configuration.
- "Turn a feature on for 10% of users without a release" points to feature flags with a percentage or targeting filter.
- "Secrets must not be stored in app settings" points to Key Vault references.
- "Different values per environment in one store" points to labels.

## Key terms

- **Key-value:** one setting in App Configuration.
- **Label:** a tag that distinguishes values of the same key.
- **Feature flag:** a switch that turns a feature on or off at run time.
- **Key Vault reference:** a setting that points to a secret in Key Vault.
- **Sentinel key:** a key whose change tells apps to reload their settings.
