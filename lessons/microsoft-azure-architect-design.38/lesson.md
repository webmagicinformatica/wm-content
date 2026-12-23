# Container solutions: AKS, Azure Container Apps, Azure Container Instances and Azure Container Registry

A start-up has packaged its product as twelve container images. One engineer says "Kubernetes", another says "just run them somewhere simple". Both can be right. Azure has several ways to run containers, and the choice depends on how much control the team needs and how much operations it can carry.

## The options at a glance

| Service | What you manage | Best for |
|---|---|---|
| **Azure Container Instances** | One container or container group | Simple tasks, bursts, build agents, short jobs |
| **Azure Container Apps** | Apps, revisions and scale rules | Microservices, APIs, event-driven processing, jobs |
| **Azure Kubernetes Service (AKS)** | A Kubernetes cluster (control plane managed) | Full Kubernetes API, operators, custom resources, complex platforms |
| **Azure App Service** (containers) | A web app | A single web app or API packaged as a container |

## Azure Container Instances

**Azure Container Instances** starts a container, or a group of containers that share a host and network, on demand. You pay per second for the CPU and memory you ask for. There is no orchestration: no autoscaling, no rolling upgrades, no service discovery between groups. It suits a task that runs and stops, a burst of work, or a simple sidecar setup.

## Azure Container Apps

**Azure Container Apps** runs containers on managed Kubernetes that you never see. You get:

- **KEDA-based autoscaling** on HTTP traffic, CPU, queue length and many event sources, including **scale to zero**.
- **Revisions** and **traffic splitting** for blue-green and canary releases.
- **Dapr** integration for service invocation, state and pub/sub.
- **Jobs** for scheduled, event-driven or manual tasks that run to completion.
- **Workload profiles**: the serverless consumption profile, or **dedicated** profiles with reserved hardware, including GPUs.
- VNet integration, managed identities and built-in ingress with TLS.

It is the usual answer when the requirement is "microservices or event-driven containers with the least operations".

## Azure Kubernetes Service

**AKS** gives you the full Kubernetes API with a managed control plane. You manage node pools, upgrades, networking and add-ons, or choose **AKS Automatic**, an opinionated mode where Azure configures and manages much of the cluster (node provisioning, scaling, security defaults) for you. **AKS Standard** gives full control.

Key design pieces:

- **Node pools** for different VM sizes, GPUs, or Windows and Linux.
- **Cluster autoscaler** and the horizontal pod autoscaler.
- **Workload identity** so pods use Microsoft Entra identities without secrets.
- Availability zones for node pools.

Choose AKS when you need Kubernetes itself: custom resources, operators, Helm charts from vendors, service meshes or a shared platform for many teams.

## Azure Container Registry

Every option pulls images from a registry. **Azure Container Registry** stores private images and Helm charts. The **Premium** tier adds **geo-replication** (one registry, replicas near each region), private endpoints and higher throughput. **ACR Tasks** build images in Azure. Pull with a managed identity and the AcrPull role, not with admin credentials.

## Worked example

The start-up's twelve images are HTTP APIs and queue workers. Traffic drops to almost nothing at night. The team has two engineers and no Kubernetes experience.

- **Azure Container Apps** in one environment: APIs with HTTP scaling, workers scaling on queue length, both able to scale to zero.
- **Azure Container Registry** (Standard, or Premium if they add regions) with managed identity pulls.
- A nightly clean-up task as a **Container Apps job**.

If they later need a vendor's Kubernetes operator, they can move to AKS; the container images don't change.

## Try it

1. In Cloud Shell, run `az containerapp up --name hello --resource-group rg-az305-aca --location <region> --image mcr.microsoft.com/k8se/quickstart:latest --ingress external --target-port 80`.
2. Open the URL it prints and see the sample page.
3. Clean up: `az group delete --name rg-az305-aca --yes`.

## Exam tips

- "Needs Kubernetes custom resources, operators or the Kubernetes API" points to AKS.
- "Event-driven microservices, scale to zero, least operations" points to Azure Container Apps.
- "Run a container for a short task with no orchestration" points to Azure Container Instances.
- "Images close to clusters in several regions" points to Azure Container Registry Premium with geo-replication.

## Key terms

- **Container group:** containers in Container Instances that share a host, network and lifecycle.
- **Revision:** an immutable version of a container app; traffic can be split between revisions.
- **KEDA:** Kubernetes event-driven autoscaling, used by Container Apps.
- **Node pool:** a group of AKS nodes with the same VM size and configuration.
- **Geo-replication:** one registry with replicas in several regions.
