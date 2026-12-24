# Virtual machines on three clouds: Amazon EC2, Azure Virtual Machines and Compute Engine

A team needs a server for a web application. On every big cloud the answer starts the same way: a **virtual machine** (VM), a software computer running on the provider's hardware. The menus look different, but the building blocks are the same everywhere. Once you know them, you can create a VM on any cloud.

## The three services

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Service | Amazon EC2 | Azure Virtual Machines | Compute Engine |
| A VM is called | An instance | A virtual machine | An instance |
| Size | Instance type | VM size | Machine type |
| Template | AMI (Amazon Machine Image) | Image | Image |
| Network disk | Amazon EBS volume | Azure managed disk | Persistent Disk or Hyperdisk |
| Scaling group | Amazon EC2 Auto Scaling group | Virtual Machine Scale Set | Managed instance group |
| Browser access without open ports | EC2 Instance Connect, Session Manager | Azure Bastion | IAP (Identity-Aware Proxy) |

## Sizes

A VM size sets how many virtual processors (vCPUs) and how much memory you get. Sizes are grouped into **families** tuned for a kind of work:

- **General purpose**: a balance of processor and memory, for most web apps.
- **Compute optimised**: more processor, for heavy calculation.
- **Memory optimised**: more memory, for large databases and caches.
- **Storage optimised**: fast local storage, for data-heavy work.
- **Accelerated**: with GPUs for machine learning and graphics. Google Cloud also offers TPUs, its own chips for machine learning.

Small **burstable** sizes, such as `t3.micro` on AWS, `B1s` on Azure and `e2-micro` on Google Cloud, give a low baseline of processor power that can burst for short periods. They suit light work such as a test server.

Choosing a size is like renting a car: a small hatchback for town, a van for moving house, a sports car for speed. The bigger one costs more per hour.

## Images

An **image** is the template a VM starts from: an operating system such as a Linux distribution or Windows Server, sometimes with software already installed. You can use public images from the provider or vendors, or create your own image from a VM you have set up. On AWS images are called AMIs.

## Disks

A VM's main disks are attached over the network, so they survive when the VM is stopped and can be moved or snapshotted:

- **Amazon EBS** volumes on AWS
- **Azure managed disks**
- **Persistent Disk** and **Hyperdisk** on Google Cloud

Some sizes also have fast **local disks** physically attached to the host (instance store on AWS, the temporary disk on Azure, Local SSD on Google Cloud). Data on them is temporary: it can be lost when the VM is stopped or moved to another host. Use them only for caches and scratch data.

## Networking

Every VM sits in a subnet of a virtual network and gets a private IP address. You can add a public IP address, and firewall rules decide which traffic is allowed in.

## Groups that scale and heal

Instead of one VM, you can create a group of identical VMs from a template:

- **Amazon EC2 Auto Scaling groups**
- **Azure Virtual Machine Scale Sets**
- **Managed instance groups** on Google Cloud

The group adds VMs when load rises, removes them when it falls, and replaces any VM that fails a health check. A **load balancer** in front spreads requests across the group.

## Connecting

- **SSH** for Linux and **RDP** for Windows, which need a port open to your address.
- **Browser-based access without open ports**: EC2 Instance Connect and AWS Systems Manager Session Manager, Azure Bastion, and IAP on Google Cloud. These are safer, because you don't expose SSH or RDP to the internet.

## Paying

You pay for a VM while it runs, billed in small time increments; check each provider's pricing page for the details. Disks are charged separately, even when the VM is stopped. All three offer discounts for committing to use over one or three years, and much cheaper **spot** capacity that can be taken back at short notice. Those options deserve a closer look of their own.

## A worked example

A small company runs a web app on AWS, Azure or Google Cloud in the same way:

1. Pick a general-purpose size and a Linux image.
2. Attach a network disk for the operating system.
3. Place the VM in a private subnet with no public IP address.
4. Turn it into a template, and create a group of three VMs across zones.
5. Put a load balancer in front, and connect for admin work through the browser-based access service.

## Try it

1. In a practice account, open the VM creation page on any of the three clouds.
2. Look through the size list and find a burstable size and a memory-optimised size.
3. Look at the image list and the disk options.
4. Cancel before you click create, so nothing is created and there is nothing to clean up.

## Common mistakes

- Storing important data on a temporary local disk.
- Opening SSH or RDP to the whole internet.
- Stopping a VM and forgetting that its disks still cost money.
- Picking a large size "just in case" instead of starting small and resizing.

## Key terms

- **Instance or VM**: one virtual machine.
- **Instance type, VM size or machine type**: the processor and memory a VM gets.
- **Image**: the operating system template a VM starts from.
- **Burstable size**: a small VM that can briefly use more processor than its baseline.
- **Persistent disk**: a network-attached disk that survives when the VM stops.
- **Scaling group**: a set of identical VMs that grows, shrinks and replaces failed members.
- **Spot capacity**: spare capacity at a discount that the provider can take back.
