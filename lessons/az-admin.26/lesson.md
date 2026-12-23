# Azure Container Instances: container groups, sizing and restart policies

Every night a team needs to run a script that resizes the day's product images. It takes ten minutes. Keeping a VM running all day for ten minutes of work wastes money, and a full Kubernetes cluster is far too much. **Azure Container Instances** (ACI) runs a container on demand, with no servers or orchestrator to manage, and bills **per second** for the CPU and memory you request.

## Container groups

The unit you deploy is a **container group**: one or more containers scheduled on the **same host**. Containers in a group share:

- a **lifecycle**: they start and stop together;
- a **network**: one IP address and port space, so they talk to each other over `localhost`;
- **storage**: volumes mounted into the containers that need them.

If you know Kubernetes, a container group is like a pod. A typical multi-container group is an app plus a **sidecar**, such as a log shipper. Multi-container groups are supported on **Linux**; a Windows group runs a single container. You deploy multi-container groups from a YAML file or an ARM template.

## Sizing

You request **CPU cores** and **memory in GB** for each container, for example 1 CPU and 1.5 GB. The group's resources are the **sum** of its containers' requests. Available maximums depend on the region and the OS, so check the current documentation. You can't resize a running group: to change CPU or memory, **delete and redeploy** it.

## Restart policies

| Policy | What happens when a container exits | Good for |
|---|---|---|
| **Always** (default) | It is always restarted | Web apps and services that should keep running |
| **OnFailure** | Restarted only if it exits with an error | Jobs that should retry on failure |
| **Never** | Never restarted | One-off batch jobs and tasks |

With **OnFailure** or **Never**, a finished job stops using CPU and memory, so you stop paying for compute.

## Networking

- **Public**: the group gets a public IP address, and you can add a **DNS name label**, which gives a name such as `<label>.<region>.azurecontainer.io`. Open the **ports** your app listens on.
- **Private**: deploy the group into a **subnet of a virtual network**, so only resources in or connected to that network reach it.

## Volumes and settings

- **Azure Files share**: persistent storage that outlives the container.
- **emptyDir**: a scratch folder shared by the containers in a group, deleted with the group.
- **secret**: files holding secret values, mounted into the container.
- **Environment variables** pass settings; **secure environment variables** hide their values from the group's properties.

## Limits: no autoscale

ACI has **no built-in autoscale**, load balancing across groups or revisions. Each group is a fixed set of containers. When you need to scale on demand or roll out new versions gradually, use **Azure Container Apps**. **Spot containers** run interruptible work at a lower price; check the current documentation for availability.

## Worked example

The nightly image job runs as a container group with one container, 1 CPU and 1.5 GB of memory, the restart policy **OnFailure**, an **Azure Files share** mounted for the images, and the storage settings passed as **secure environment variables**. It runs for ten minutes, exits with success, and stops billing for compute. If it fails, ACI restarts it.

## Try it

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Run a public web container:
   ```bash
   az container create --resource-group rg-az104-labs --name aci-hello \
     --image mcr.microsoft.com/azuredocs/aci-helloworld --os-type Linux \
     --cpu 1 --memory 1.5 --ports 80 \
     --ip-address Public --dns-name-label contoso-hello-$RANDOM
   ```
3. Get its address: `az container show --resource-group rg-az104-labs --name aci-hello --query ipAddress.fqdn -o tsv`, and open it in a browser.
4. Run a one-off job: `az container create --resource-group rg-az104-labs --name aci-job --image mcr.microsoft.com/azuredocs/aci-wordcount --os-type Linux --cpu 1 --memory 1.5 --restart-policy Never`.
5. Read its output: `az container logs --resource-group rg-az104-labs --name aci-job`.
6. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Containers in a group share a host, lifecycle, network and storage, like a pod.
- The default restart policy is **Always**; use **OnFailure** or **Never** for batch jobs.
- The group's CPU and memory are the sum of its containers' requests; resizing means redeploying.
- ACI has no autoscale; use Azure Container Apps for scaling and revisions.

## Key terms

- **Container group**: containers that run together on one host and share network and storage.
- **Restart policy**: what ACI does when a container exits.
- **DNS name label**: gives a public group a fully qualified domain name.
- **Sidecar**: a helper container next to the main app in the same group.
- **Secure environment variable**: a setting whose value isn't shown in the group's properties.
