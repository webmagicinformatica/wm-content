# Virtual machine solutions: sizes, scale sets, Spot, dedicated hosts and Azure Virtual Desktop

A finance team runs a reporting server that sits idle most of the month and is flat out for three days at month end. Another team needs fifty identical web servers that grow at lunchtime. A third needs a thousand remote desktops for call-centre staff. All three are "virtual machine" workloads, and all three need different designs.

## Choose the VM family

Azure groups VM sizes into families by what they are good at:

| Family | Use it for |
|---|---|
| **B, D** (general purpose) | Balanced CPU and memory: web servers, small databases, dev and test. B-series is burstable for low average load |
| **F** (compute optimised) | High CPU to memory ratio: batch, gaming servers, application servers |
| **E, M** (memory optimised) | Large memory: relational databases, caches, in-memory analytics, SAP |
| **L** (storage optimised) | High local disk throughput: big data, NoSQL databases |
| **N** (GPU) | Graphics, AI training and inference, visualisation |
| **H** (HPC) | Tightly coupled high-performance computing with fast interconnects |

Size for measured load, not for the old server's specification: an assessment that uses performance data usually finds a smaller size.

## Choose the disks

- **Premium SSD v2** and **Ultra Disk** for demanding databases that need high IOPS and low latency, with performance set separately from size.
- **Premium SSD** for production workloads.
- **Standard SSD** for light use, and **Standard HDD** for backups and rarely used data.
- **Ephemeral OS disks** keep the OS on local storage: fast and free, but lost when the VM is reimaged, so use them for stateless scale sets.

## Scale and images

- **Virtual Machine Scale Sets** run many VMs from one definition and add or remove them with **autoscale** rules. **Flexible orchestration** is the recommended mode: it spreads VMs across availability zones and fault domains and lets you mix sizes.
- **Azure Compute Gallery** stores versioned images and replicates them to the regions where you deploy.
- **Azure VM Image Builder** builds those images from a template, so every VM starts from the same hardened, patched baseline.

## Pricing options

- **Pay-as-you-go:** no commitment, highest price.
- **Azure reservations:** a one- or three-year commitment to a size and region for steady workloads.
- **Savings plans for compute:** a one- or three-year hourly spend commitment that applies across sizes and regions.
- **Azure Hybrid Benefit:** use existing Windows Server and SQL Server licences with Software Assurance.
- **Spot VMs:** spare capacity at a discount that Azure can evict at short notice. Good for batch, rendering and test; never for anything that can't be interrupted.

Check the current pricing pages for the discounts, which change.

## Isolation and confidentiality

- **Azure Dedicated Host** gives you a physical server for your VMs alone, for compliance that demands physical isolation and for some licensing models.
- **Confidential VMs** protect data in use with hardware-based trusted execution environments.

## Azure Virtual Desktop

**Azure Virtual Desktop** delivers Windows desktops and apps from Azure. You create **host pools** of session hosts (multi-session Windows lets several users share one VM), store user profiles with **FSLogix** on **Azure Files** or Azure NetApp Files, and use **autoscale** to start and stop hosts with demand.

## Manage them

- **Azure Update Manager** for patching across Azure and Azure Arc-enabled servers.
- **Machine configuration** (Azure Policy) to audit and set settings inside the OS.
- **Azure Bastion** for RDP and SSH without public IP addresses on the VMs.

## Worked example

- The month-end reporting server: an **E-series** VM for memory, **Premium SSD v2** for its database disk, stopped outside reporting days or sized with a savings plan.
- The fifty web servers: a **scale set with Flexible orchestration** across three zones, an image from **Azure Compute Gallery**, autoscale on CPU, behind a Standard Load Balancer.
- The call centre: **Azure Virtual Desktop** with pooled multi-session hosts, FSLogix profiles on Azure Files and autoscale for shift patterns.

## Try it

1. In Cloud Shell, list sizes available in your region: `az vm list-sizes --location <region> --output table`.
2. List Spot pricing options in the portal: **Virtual machines > Create**, tick **Run with Azure Spot discount** on the **Basics** tab, then open **See all sizes**.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Interruptible, lowest cost" points to Spot VMs; "steady for three years" to reservations or savings plans.
- "Physical isolation" or "dedicated hardware for compliance" points to Azure Dedicated Host.
- "Same image in several regions, versioned" points to Azure Compute Gallery.
- "Remote desktops for many users with shared VMs" points to Azure Virtual Desktop with multi-session host pools.

## Key terms

- **VM family:** a group of sizes tuned for one kind of workload.
- **Flexible orchestration:** the scale set mode that spreads VMs across zones and fault domains.
- **Azure Compute Gallery:** a service for versioned, replicated VM images.
- **Host pool:** a group of session hosts in Azure Virtual Desktop.
