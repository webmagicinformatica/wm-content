# Batch processing compute: Azure Batch, Container Apps jobs and HPC options

An animation studio must render ten thousand frames before morning. An engineering firm runs a fluid simulation that needs hundreds of cores talking to each other at low latency. A retailer runs a container every night that rebuilds its product recommendations. All three are batch work: jobs that start, run to completion and stop. They need compute that appears for the job and disappears afterwards.

## Batch versus always-on

Batch workloads differ from web apps:

- they have a start and an end, and nobody waits on a page for them;
- they can often be split into many independent **tasks**;
- they are usually cost-sensitive and can tolerate retries;
- some, like simulations, are **tightly coupled**: tasks must exchange data constantly.

## Azure Batch

**Azure Batch** runs large-scale parallel and HPC jobs on **pools** of VMs that it creates and manages.

- **Pools:** choose the VM size, image and node count; include **Spot** nodes to cut cost (they replaced the retired low-priority VMs).
- **Jobs and tasks:** a job holds tasks; Batch schedules tasks onto nodes, retries failures and supports **task dependencies**.
- **Autoscale formulas:** grow the pool when tasks are waiting and shrink it to zero when the queue is empty.
- **Containers:** tasks can run in container images.
- Data usually comes from and goes back to Azure Storage.

There is no extra charge for Batch itself; you pay for the VMs, storage and networking it uses. Check the current pricing page.

## Azure Container Apps jobs

**Container Apps jobs** run a container to completion on a schedule (cron), when an event arrives (for example a queue message, scaled by KEDA) or manually. They suit regular tasks that fit in a container and don't need a VM pool: nightly rebuilds, report generation, queue-driven processing.

## Other options

- **AKS** with Kubernetes Jobs and KEDA, when the team already runs a cluster.
- **Durable Functions** for code-level fan-out and fan-in of many small activities.
- **Azure Data Factory** or Fabric pipelines when the batch job is data movement and transformation.

## HPC on Azure

- **H-series VMs** with **InfiniBand** networking for tightly coupled MPI workloads.
- **Azure CycleCloud** to deploy and manage HPC clusters with familiar schedulers such as Slurm.
- **Azure Managed Lustre** for fast parallel scratch storage close to the compute.
- **Azure NetApp Files** for high-performance shared file storage.

## Keeping the cost down

- Use **Spot** VMs for interruptible tasks; design tasks so they can be retried.
- **Scale to zero** between runs.
- Right-size the VM for the task; measure, then adjust.

## Worked example

- **Ten thousand frames by morning:** Azure Batch with a pool of mostly Spot VMs, one task per frame, an autoscale formula that grows the pool while tasks are queued and shrinks it to zero after. Frames read from and write to Blob Storage.
- **Fluid simulation:** H-series VMs with InfiniBand, managed with Azure CycleCloud and Slurm, scratch data on Azure Managed Lustre. Spot is a poor fit because the tightly coupled job loses progress when a node goes.
- **Nightly recommendations rebuild:** a Container Apps job on a cron schedule. No pool to manage.

## Try it

1. In Cloud Shell, create a resource group and an Azure Container Apps environment: `az group create -n rg-az305-batch -l <region>` and `az containerapp env create -n env-az305 -g rg-az305-batch -l <region>`.
2. Create a scheduled job: `az containerapp job create -n nightly -g rg-az305-batch --environment env-az305 --trigger-type Schedule --cron-expression "0 2 * * *" --image mcr.microsoft.com/k8se/quickstart-jobs:latest --cpu 0.25 --memory 0.5Gi`.
3. Start it once by hand: `az containerapp job start -n nightly -g rg-az305-batch`, then list executions with `az containerapp job execution list -n nightly -g rg-az305-batch -o table`.
4. Clean up: `az group delete -n rg-az305-batch --yes`.

## Exam tips

- "Render thousands of frames at the lowest cost" points to Azure Batch with Spot VMs.
- "Nightly container task with no infrastructure" points to a Container Apps job.
- "Tightly coupled MPI with low-latency networking" points to H-series VMs with InfiniBand.
- Batch has no charge of its own: you pay for the compute it uses.

## Key terms

- **Pool:** the set of VMs Azure Batch runs tasks on.
- **Task:** one unit of work in a Batch job.
- **Autoscale formula:** a Batch rule that sets the pool size from metrics such as waiting tasks.
- **Tightly coupled:** a workload whose tasks exchange data constantly and need low-latency networking.
- **Container Apps job:** a container that runs to completion on a schedule, an event or by hand.
