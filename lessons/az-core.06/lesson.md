# Compute on Azure compared: virtual machines, containers and functions

Three teams want to run code on Azure. One has an old accounting app that needs a specific Windows Server setup. One has a web API packaged as a container image. One wants a small piece of code to resize every photo uploaded to storage. Each team should pick a different kind of compute: **virtual machines**, **containers** or **functions**.

## Virtual machines

An Azure **virtual machine (VM)** is a server in the cloud, with a full operating system that you choose and control: Windows or Linux, with your own software, settings and updates.

- **Model:** infrastructure as a service (IaaS).
- **Best for:** lift-and-shift migrations, custom or legacy software, anything that needs full control of the operating system.
- **You manage:** the operating system, patches, installed software and scaling.
- **You pay:** for every second the VM runs, whether it is busy or idle.

## Containers

A **container** packages an application with everything it needs to run (code, runtime, libraries and settings) into one portable image. Containers share the host's operating system kernel instead of each running a full OS, so they are small and start in seconds. The same image runs the same way on a laptop, a test server or Azure.

Azure offers several ways to run containers:

| Service | What it is for |
|---|---|
| **Azure Container Instances** | Run a container quickly with no servers or orchestration to manage |
| **Azure Container Apps** | Serverless containers for web apps, APIs and microservices, with built-in scaling, including to zero |
| **Azure Kubernetes Service (AKS)** | Managed Kubernetes for orchestrating many containers, with full Kubernetes control |

## Functions

**Azure Functions** runs small pieces of code in response to **events**: an HTTP request, a timer, a new message in a queue, a file landing in storage. It is **serverless**: Azure provides and scales the servers.

- Scales automatically from zero to many instances and back.
- On the consumption-style plans you pay only when code runs.
- Functions are usually **stateless**; Durable Functions add state for long workflows.

## Comparing the three

| | Virtual machines | Containers | Functions |
|---|---|---|---|
| Control | Full OS | App and dependencies | Just your code |
| Start time | Minutes | Seconds | Milliseconds to seconds |
| Management | Most | Some | Least |
| Billing | While running | While running (or per use on Container Apps) | Per execution (consumption plans) |
| Typical use | Legacy apps, full control | Microservices, portable apps | Event-driven tasks |

As you move from VMs to containers to functions, you give up control and get less to manage.

## A worked example

- The **accounting app** needs Windows Server with special drivers: a **virtual machine**.
- The **web API** is already a container image and should scale with traffic: **Azure Container Apps** (or AKS if the team wants full Kubernetes).
- The **photo resizer** runs only when a file arrives: **Azure Functions** with a Blob Storage trigger.

## Try it

1. In the Azure portal, select **Create a resource** and open the **Compute** category.
2. Find Virtual machine, Container Apps, Container Instances, Kubernetes Service and Function App.
3. Read each one's short description. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Full control of the operating system" or "lift and shift" points to **virtual machines**.
- "Package once and run anywhere" or "microservices" points to **containers**.
- "Run code when an event happens, pay only when it runs" points to **Azure Functions**.
- Containers **share the host OS kernel**; VMs each run their own OS.

## Key terms

- **Virtual machine**: a software computer with its own operating system.
- **Container**: a portable package of an app and its dependencies that shares the host kernel.
- **Orchestration**: managing many containers: placement, scaling and recovery (Kubernetes).
- **Serverless function**: event-triggered code that the platform runs and scales for you.
