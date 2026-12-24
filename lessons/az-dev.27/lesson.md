# Configuring and deploying function apps: hosting plans, settings and identity-based connections

Your Python function app works on your laptop. Now it has to run in Azure: it must scale to zero at night, reach a Service Bus namespace that only allows private network access, and connect without any secret in its settings. Those needs decide the hosting plan, the settings and the deployment method.

## Hosting plans

| Plan | Scale and cold start | Networking | Notes |
|---|---|---|---|
| **Flex Consumption** | Scales to zero and out fast; **per-function scaling**; optional **always-ready** instances remove cold starts | Virtual network integration | Linux only; the recommended serverless plan; no deployment slots |
| **Premium** (Elastic Premium) | Pre-warmed instances, no cold start; never scales to zero | Virtual network integration | Longer run times; deployment slots |
| **Dedicated** (App Service plan) | Runs on instances you already pay for | As App Service | Predictable cost; deployment slots |
| **Azure Container Apps** | Functions in a container, scaled with the Container Apps environment | Container Apps networking | When you standardise on containers |

The older **Linux Consumption** plan retires on **30 September 2028** and gets no new features or language versions, so new Python apps should use Flex Consumption. Execution time limits differ by plan; check the current documentation before running long jobs, or use Durable Functions or a queue.

## The settings a function app needs

- **AzureWebJobsStorage**: the storage account the host uses for triggers, leases and keys. Prefer an identity: set `AzureWebJobsStorage__accountName` and give the app's identity the storage data roles the documentation lists, instead of a connection string.
- **Runtime version**: on most plans `FUNCTIONS_EXTENSION_VERSION=~4` and `FUNCTIONS_WORKER_RUNTIME=python` are app settings. Flex Consumption stores the runtime and language version as properties of the app, set when you create it.
- **Python version**: pick a version the plan supports.
- **APPLICATIONINSIGHTS_CONNECTION_STRING**: sends logs and traces to Application Insights.

## Identity-based connections

A trigger's `connection="ServiceBus"` looks for settings with that prefix. Give it an address and a role instead of a connection string:

```bash
az functionapp identity assign -g rg-func -n func-orders-01

az role assignment create --assignee <principal-id> \
  --role "Azure Service Bus Data Receiver" --scope <service-bus-namespace-id>

az functionapp config appsettings set -g rg-func -n func-orders-01 \
  --settings ServiceBus__fullyQualifiedNamespace=sb-demo.servicebus.windows.net
```

Other services use their own suffix, such as `__accountEndpoint` for Cosmos DB and `__serviceUri` for Blob Storage. A user-assigned identity also needs `__credential=managedidentity` and `__clientId` settings.

For a secret you can't avoid, use a **Key Vault reference** as the setting value: `@Microsoft.KeyVault(SecretUri=https://kv-demo.vault.azure.net/secrets/ApiKey/)`. The app's identity needs **Key Vault Secrets User**.

## Creating a Flex Consumption app

```bash
az functionapp create -g rg-func -n func-orders-01 \
  --storage-account stfuncorders01 \
  --flexconsumption-location eastus \
  --runtime python --runtime-version 3.12
```

Check which Python versions are currently supported before you choose one.

## Deploying

Every method ships **one deployment package** containing the whole app.

- **Core Tools**: `func azure functionapp publish func-orders-01`. For Python, the package is built remotely so dependencies match Linux.
- **Zip deploy**: `az functionapp deployment source config-zip -g rg-func -n func-orders-01 --src app.zip`.
- **Azure Developer CLI**: `azd up` provisions infrastructure from templates and deploys.
- **GitHub Actions**: the `Azure/functions-action` action, signing in with OpenID Connect.

**Deployment slots** (stage, then swap) are available on Premium and Dedicated, but **not on Flex Consumption**. On Flex, use a separate staging app or a rolling update, as the documentation describes.

## Scale settings on Flex Consumption

- **Maximum instance count** caps scale-out, which also caps cost and protects downstream services.
- **Instance memory** size: larger instances get more CPU and memory.
- **Concurrency**: how many HTTP requests one instance handles at once.
- **Always-ready instances** keep a number of instances warm for selected functions or groups.

```bash
az functionapp scale config set -g rg-func -n func-orders-01 --maximum-instance-count 20
```

## Monitoring

With `APPLICATIONINSIGHTS_CONNECTION_STRING` set, invocations, logs and dependencies flow to **Application Insights**. Use Live Metrics or log streaming in the portal to watch a new deployment.

## Try it

1. Create a resource group, a storage account and a Flex Consumption app with the command above.
2. Assign a system-assigned identity and the Service Bus Data Receiver role on a test namespace.
3. Set `ServiceBus__fullyQualifiedNamespace`, then run `func azure functionapp publish` from a project with a queue trigger.
4. Send a test message and find the invocation in Application Insights.
5. Clean up: delete the resource group.

## Exam tips

- New serverless Python apps: Flex Consumption (Linux only, per-function scaling, virtual network integration). Linux Consumption retires on 30 September 2028.
- No cold start on a non-Flex plan: Premium with pre-warmed instances.
- Identity-based connection: `<CONNECTION>__fullyQualifiedNamespace` plus a role for the managed identity.
- Need slots: Premium or Dedicated, not Flex Consumption.

## Key terms

- **Always-ready instance**: an instance kept warm to avoid cold starts.
- **AzureWebJobsStorage**: the host's own storage account.
- **Key Vault reference**: an app setting value resolved from Key Vault.
