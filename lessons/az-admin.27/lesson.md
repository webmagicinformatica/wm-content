# Azure Container Apps: environments, revisions, ingress and scale rules

A team runs an API in a container. Traffic is heavy at lunchtime, almost zero at night, and new versions ship every week. Azure Container Instances can't scale or roll out versions gradually, and running a Kubernetes cluster means patching and tuning it. **Azure Container Apps** sits between them: serverless containers built on **Kubernetes**, **KEDA** (event-driven autoscaling) and **Envoy** (the proxy that handles ingress), without a cluster for you to manage.

## The environment

Every app runs in a **Container Apps environment**: a secure boundary for a group of apps. Apps in the same environment share a **virtual network** and write logs to the same **Log Analytics workspace**, and they can call each other.

The environment provides **workload profiles**:

| Profile | How it works | Good for |
|---|---|---|
| **Consumption** | Serverless; you pay for what your apps use, and they can scale to zero | Most apps, spiky or idle traffic |
| **Dedicated** | Dedicated compute of a chosen size for your apps | Steady workloads, larger sizes, more predictable cost |

## Creating an app

An app needs an image, CPU and memory, and usually ingress. Pull the image from **Azure Container Registry** with a **managed identity** that holds AcrPull. CPU and memory per container come from a set of allowed combinations, for example **0.5 vCPU and 1 GiB**.

```bash
az containerapp create --resource-group rg-az104-labs --name web \
  --environment cae-contoso --image mcr.microsoft.com/k8se/quickstart:latest \
  --target-port 80 --ingress external --cpu 0.5 --memory 1.0Gi

az containerapp update --resource-group rg-az104-labs --name web \
  --min-replicas 0 --max-replicas 5 \
  --scale-rule-name http-rule --scale-rule-type http --scale-rule-http-concurrency 50
```

You can also pass the replica and scale rule options to `az containerapp create` in one go.

## Ingress

- **External** ingress accepts traffic from the internet; **internal** ingress accepts it only from inside the environment's network.
- The **target port** is the port your container listens on.
- Apps are served over **HTTPS** by default, at a generated address. You can add **custom domains** with certificates.

## Revisions

A **revision** is an immutable snapshot of an app version. Changing the image or the container settings creates a new revision.

- **Single revision mode** (the default): the new revision replaces the old one.
- **Multiple revision mode**: several revisions run at once, and you **split traffic** by percentage, for example 80% to the current version and 20% to the new one. If the new one misbehaves, set its weight back to 0.

## Scaling

Each app has a **minimum** and **maximum** number of replicas. With **min replicas 0**, the app **scales to zero** when idle and you don't pay for compute while it's idle on the Consumption profile. Scale rules decide when to add replicas:

| Rule type | Scales on |
|---|---|
| **HTTP** | Concurrent HTTP requests per replica |
| **TCP** | Concurrent TCP connections |
| **CPU / memory** | Resource use (can't scale to zero) |
| **KEDA event sources** | Events such as the length of an Azure Service Bus queue |

When an app scales from zero, the first request waits while a replica starts.

## Jobs

**Container Apps jobs** run containers to completion: started manually, on a **schedule**, or by **events** such as queue messages. Use them for batch work and background tasks.

## Choosing a container service

| Service | Choose it when |
|---|---|
| **Azure Container Instances** | One simple container or group, no scaling needed |
| **Azure Container Apps** | Microservices, APIs and jobs that scale, including to zero |
| **Azure App Service** | Web apps and APIs, from code or a container, with built-in web hosting features |
| **Azure Kubernetes Service** | You need full Kubernetes control |

## Worked example

The API runs in an environment named `cae-contoso` with a second app, a worker that reads a Service Bus queue. The API has external ingress on port 80, 0.5 vCPU and 1 GiB, min replicas 0, max 5 and an HTTP rule of 50 concurrent requests. At lunchtime it grows from 0 to 5 replicas, and at night it scales back to zero. For the weekly release, multiple revision mode sends 80% of traffic to the current revision and 20% to the new one before switching fully.

## Try it

1. Prepare: `az extension add --name containerapp --upgrade`, then `az provider register --namespace Microsoft.App` and `az provider register --namespace Microsoft.OperationalInsights`.
2. Create a resource group and an environment: `az group create --name rg-az104-labs --location eastus`, then `az containerapp env create --resource-group rg-az104-labs --name cae-contoso --location eastus`.
3. Create the app and set its scaling with the `az containerapp create` and `az containerapp update` commands above.
4. Get its address: `az containerapp show --resource-group rg-az104-labs --name web --query properties.configuration.ingress.fqdn -o tsv`, and open it.
5. List revisions: `az containerapp revision list --resource-group rg-az104-labs --name web -o table`.
6. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Min replicas 0 means scale to zero; CPU and memory rules can't scale to zero.
- Traffic splitting between revisions needs **multiple revision mode**.
- Apps in one environment share a virtual network and a Log Analytics workspace.
- Use KEDA-based rules to scale on events such as queue length; use **jobs** for run-to-completion work.

## Key terms

- **Environment**: the secure boundary that a group of container apps share.
- **Workload profile**: Consumption (serverless) or Dedicated compute in an environment.
- **Revision**: an immutable snapshot of an app version.
- **Replica**: a running copy of an app revision.
- **KEDA**: Kubernetes event-driven autoscaling, used for scale rules.
