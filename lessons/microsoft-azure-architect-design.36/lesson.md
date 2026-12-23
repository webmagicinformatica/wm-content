# Choosing compute from workload requirements: the Azure compute decision tree

A team brings you three workloads in one meeting: an old accounting application that needs a specific Windows version, a set of new microservices, and a script that resizes images every time a file is uploaded. Each one could run on a virtual machine. Only one of them should. Choosing compute is about matching the workload to the least amount of infrastructure that still meets its requirements.

## The questions that decide

Before you name a service, ask:

- **Control:** does the workload need access to the operating system, special drivers or a specific OS version?
- **Migration or new build:** is this a lift-and-shift with no code changes, or new code you can shape for the cloud?
- **Packaging:** is the code delivered as a container image, as code, or as an installed application?
- **Trigger and run pattern:** is it always on, event-driven, or a job that runs to completion?
- **Scale:** steady, spiky, or able to scale to zero when idle?
- **Operations:** how much patching, scaling and cluster management can the team take on?
- **Cost model:** pay for reserved capacity, or pay only while code runs?

## The options

| Service | Best for |
|---|---|
| **Azure Virtual Machines** | Full OS control, lift-and-shift, software that needs the OS |
| **Virtual Machine Scale Sets** | Many identical VMs that scale automatically |
| **Azure App Service** | Web apps and APIs with managed hosting, slots and autoscale |
| **Azure Functions** | Event-driven code, short tasks, pay per execution |
| **Azure Container Apps** | Microservices and containers without managing Kubernetes |
| **Azure Kubernetes Service (AKS)** | Full Kubernetes API, operators and custom resources |
| **Azure Container Instances** | Single containers on demand, no orchestration |
| **Azure Batch** | Large parallel and HPC jobs on pools of VMs |
| **Azure Logic Apps** | Low-code workflows that connect services |

The Azure Architecture Center publishes a **compute decision tree** that walks through these questions as a flowchart. Use it as a starting point, then check limits and features in each service's documentation.

## The shared-responsibility trade-off

Moving from virtual machines to App Service, Container Apps or Functions hands more work to Microsoft: patching, scaling, load balancing, and often high availability. You gain speed and lose some control. The exam usually rewards the **most managed option that still meets every requirement**. "Least administrative effort" is a strong clue to move up the stack.

## Components every compute design needs

Choosing the service is only part of the design. Each compute solution also needs:

- **Identity:** a managed identity to reach other services without secrets.
- **Networking:** VNet integration for outbound calls to private resources, private endpoints for inbound private access.
- **Scaling rules:** autoscale on CPU, queue length, HTTP traffic or a schedule.
- **Monitoring:** Application Insights and Azure Monitor.
- **Deployment:** a pipeline, infrastructure as code and a safe rollout method.

## Cost tools

- **Azure reservations** and **savings plans for compute** lower the price of steady workloads in return for a one- or three-year commitment.
- **Spot VMs** use spare capacity at a discount but can be evicted, so they suit interruptible work.
- **Autoscale and scale to zero** stop you paying for idle capacity.

## Worked example

Back to the three workloads:

1. The accounting application needs a specific Windows version and an installed agent. It needs the OS, so it goes on **Azure Virtual Machines**, in a scale set or across availability zones if it needs high availability.
2. The microservices are packaged as containers, scale with traffic and the team doesn't want to run Kubernetes. **Azure Container Apps** fits.
3. The image resizer runs when a blob is uploaded and finishes in seconds. **Azure Functions** with a blob or Event Grid trigger fits, and costs nothing while idle.

## Try it

1. Open the Azure Architecture Center and search for "Choose an Azure compute service".
2. Follow the decision tree for one workload you know, answering each question.
3. Write down the service it ends at and one requirement that would change the answer.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "No infrastructure to manage" with HTTP or timer triggers points to Azure Functions.
- "Microservices without managing Kubernetes" points to Azure Container Apps; "needs Kubernetes custom resources" points to AKS.
- "Needs OS access" or "no code changes for a legacy app" points to virtual machines.
- When several options work, prefer the most managed one that meets every stated requirement.

## Key terms

- **Compute decision tree:** a flowchart in the Azure Architecture Center that maps workload questions to compute services.
- **Shared responsibility:** the split of operational work between you and Microsoft for each service.
- **Scale to zero:** running no instances, and paying nothing for compute, while there is no work.
- **Spot VM:** a VM on spare capacity at a discount that Azure can evict.
