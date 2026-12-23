# Hosting applications on Azure: Azure App Service, containers and virtual machines

A small team has written a web shop in Python. They want it online by next week, with HTTPS, a custom domain and the ability to handle a busy weekend. They don't want to patch servers. Azure offers three broad ways to host it: **Azure App Service**, **containers** or **virtual machines**. The right one depends on how much control the app needs.

## Azure App Service

**Azure App Service** is a fully managed platform as a service (PaaS) for hosting **web apps, REST APIs and mobile back ends**. You bring the code, App Service runs it.

- **Languages:** .NET, Java, Node.js, Python and PHP, on Windows or Linux. You can also run your own container on App Service.
- **Managed for you:** the operating system, the web server, patching and load balancing.
- **Built in:** autoscale, deployment slots (for example a staging slot you swap into production), custom domains and TLS certificates, and deployment from GitHub, Azure DevOps or a container registry.
- **Billing:** you pay for an **App Service plan**, which sets the size and number of the machines your apps run on. Several apps can share one plan.

App Service handles these kinds of apps:

| Type | What it is for |
|---|---|
| **Web apps** | Websites and web applications |
| **API apps** | REST APIs, with tools for API definitions |
| **WebJobs** | Background tasks that run next to a web app |
| **Mobile back ends** | Data and authentication for mobile apps |

## Containers

If your app is packaged as a **container image**, you can run it on:

- **Azure Container Instances:** the simplest way to run a container, with no servers or orchestration.
- **Azure Container Apps:** serverless containers with built-in scaling (including to zero), for web apps, APIs and microservices.
- **Azure Kubernetes Service (AKS):** managed Kubernetes, when you need full orchestration of many containers.
- **App Service:** a single container as a web app.

Containers suit apps made of many small services, apps that must run the same everywhere, and teams that already build images.

## Virtual machines

**Azure Virtual Machines** host anything, because you control the whole operating system. Use them when the app needs software or settings that a managed platform doesn't support, such as a legacy app with special drivers, or when you are lifting and shifting an existing server unchanged. You then manage patching, scaling and availability yourself.

## How to choose

1. Does the app need **full control of the operating system**? Use a **virtual machine**.
2. Is it already a **container**, or made of many services? Use **containers** (Container Apps or AKS).
3. Otherwise, start with **Azure App Service**: the least to manage for a standard web app or API.

## A worked example

The Python web shop is a standard web app. The team creates an App Service plan and a web app, connects their GitHub repository for automatic deployment, adds their domain with a free managed certificate, and sets an autoscale rule. They add a **staging** deployment slot, test new versions there, then swap it into production with no downtime. They never sign in to a server.

## Try it

1. In the Azure portal, select **Create a resource > Web App** and look at the **Basics** tab: publish (Code or Container), runtime stack, operating system and pricing plan.
2. Look at the plans listed under **Pricing plan**, including the free option.
3. Cancel without creating. Nothing was created.

## Exam tips

- "Host a website or API without managing servers" points to **Azure App Service**.
- App Service supports **web apps, API apps, WebJobs and mobile back ends**, on **Windows or Linux**.
- "Full control of the OS" points to **virtual machines**; "containerised microservices" to **containers**.
- You pay for the **App Service plan**, not per app.

## Key terms

- **Azure App Service**: a managed platform for hosting web apps and APIs.
- **App Service plan**: the compute resources (size and instance count) apps run on.
- **Deployment slot**: a live copy of an app, such as staging, that you can swap with production.
- **WebJobs**: background tasks that run in the context of an App Service app.
