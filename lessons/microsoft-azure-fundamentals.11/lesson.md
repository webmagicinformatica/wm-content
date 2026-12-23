# What a virtual machine needs: size, image, disks, network interface, virtual network and public IP

You create one virtual machine in the Azure portal, open its resource group, and find five or six resources you didn't ask for by name: a disk, a network interface, a virtual network, a network security group and a public IP address. None of them is a mistake. A VM is really a small set of resources working together, and knowing each one helps you understand both the cost and the clean-up.

## The virtual machine itself

Two choices define the VM:

- **Size:** how many virtual CPUs (vCPUs) and how much memory it has, and features such as fast networking or GPUs. Sizes come in families, for example the **B-series** (burstable, low cost, good for light or test workloads) and the **D-series** (general purpose). You can resize a VM later; it restarts when you do.
- **Image:** the operating system and software the VM starts from, such as Windows Server, Ubuntu Server or another Linux distribution from the Azure Marketplace, or your own custom image.

## Disks

Every VM uses **managed disks**: Azure stores and manages them for you as separate resources.

| Disk | What it is |
|---|---|
| **OS disk** | Holds the operating system; every VM has one |
| **Data disks** | Optional extra disks for applications and data |
| **Temporary disk** | Local, short-term storage on the host; data can be lost when the VM moves or is deallocated |

Disk types range from **Standard HDD** (lowest cost) and **Standard SSD** to **Premium SSD** and **Ultra Disk** (highest performance). Disks keep costing money even when the VM is stopped, until you delete them.

## Networking

- **Virtual network (VNet) and subnet:** every VM is placed in a subnet of a virtual network, which gives it a **private IP address** and lets it talk to other resources.
- **Network interface (NIC):** connects the VM to the subnet. A VM has at least one NIC.
- **Public IP address (optional):** lets the VM be reached from the internet. Public IPs are Standard SKU (the Basic SKU was retired).
- **Network security group (NSG, optional but recommended):** allow and deny rules for traffic to the NIC or subnet, for example allow SSH only from your own address.

## Signing in

For Linux, Azure recommends an **SSH key pair**; for Windows, a username and password over Remote Desktop. To avoid a public IP entirely, **Azure Bastion** lets you connect through the Azure portal over TLS.

## How it all shows up

When you create one VM in the portal with the defaults, the resource group can contain:

1. the **virtual machine**,
2. its **OS disk**,
3. a **network interface**,
4. a **virtual network** (if you didn't choose an existing one),
5. a **network security group**,
6. a **public IP address** (if you asked for one).

In the portal's create and delete panes you can choose to **delete the disks, NIC and public IP with the VM**. If you don't, deleting the VM leaves them behind, and some keep costing money. Deleting the whole resource group removes everything.

## A worked example

A learner creates `vm-test` with Ubuntu, a small size such as `Standard_B2ats_v2`, a Standard SSD OS disk, a new virtual network, no public inbound ports and **Delete public IP and NIC when VM is deleted** ticked. Later they stop the VM to save money: the compute charge stops, but the disk still costs a little. When they are finished, they delete the VM with its disk, then the virtual network and NSG, or simply delete the resource group.

## Try it

1. In the Azure portal, start creating a virtual machine and walk through the **Basics**, **Disks** and **Networking** tabs without creating it.
2. Note which resources each tab would create.
3. Cancel. Nothing was created.

## Exam tips

- A VM needs a **size**, an **image**, an **OS disk**, a **network interface** and a **virtual network/subnet**; a **public IP** and an **NSG** are optional.
- **Stopped (deallocated)** VMs don't pay for compute, but their **disks still cost**.
- Deleting a VM doesn't always delete its disks, NIC and public IP.

## Key terms

- **VM size**: the vCPUs, memory and features of a VM.
- **Image**: the template a VM's operating system starts from.
- **Managed disk**: a block storage volume that Azure manages for a VM.
- **Network interface (NIC)**: the link between a VM and a subnet.
