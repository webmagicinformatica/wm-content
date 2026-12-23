# Creating Azure virtual machines: images, sizes and resizing

A team asks you for a Linux web server by this afternoon and a Windows server for a reporting tool next week. Both are **Azure Virtual Machines**: servers you rent by the second, with full control of the operating system. Creating one takes a few minutes, but the choices you make in the create wizard decide its cost, its security and how easily you can change it later.

## What you choose when you create a VM

The **Create a virtual machine** wizard in the portal has several tabs. The same choices exist in the Azure CLI and PowerShell.

| Tab | What you choose |
|---|---|
| Basics | Subscription and resource group, name, region, availability options, **security type**, image, size, administrator account, inbound ports |
| Disks | OS disk type, encryption options, data disks |
| Networking | Virtual network and subnet, public IP, network security group, load balancing |
| Management | Identity, auto-shutdown, backup, update settings |
| Monitoring | Boot diagnostics, alerts |
| Advanced | Extensions, **custom data** (cloud-init), placement options |

A few of these need a closer look:

- **Security type**: **Standard**, **Trusted launch** (Secure Boot and a virtual TPM, the default for supported images and sizes) or **Confidential** (hardware-based protection of data in use, on specific sizes).
- **Image**: an Azure Marketplace image (Ubuntu, Windows Server and many others) or your own image from an **Azure Compute Gallery**.
- **Administrator account**: for Linux, use an **SSH public key** rather than a password; for Windows, a user name and a strong password.
- **Inbound ports**: opening SSH (22) or RDP (3389) to the internet is risky. Prefer **Azure Bastion** or a restricted network security group rule.
- **Outbound access**: subnets in virtual networks created with newer API versions (after 31 March 2026) are **private by default**, with no default outbound internet access. Give the VM a NAT gateway, a public IP or another explicit outbound path if it needs one.
- **Custom data**: a cloud-init script (Linux) or file that runs at first boot, for example to install a web server.

## Sizes and families

The size sets the vCPUs, memory, temporary storage and features. Sizes are grouped into families:

| Family | Optimised for |
|---|---|
| B | Burstable: low baseline CPU that can burst, for light or variable workloads |
| D | General purpose: balanced CPU and memory |
| E | Memory optimised: databases, caches |
| F | Compute optimised: high CPU to memory ratio |
| L | Storage optimised: high disk throughput and local storage |
| N | GPU: graphics, AI and machine learning |

Each subscription has **vCPU quotas per family and per region**. If a deployment fails with a quota error, check usage with `az vm list-usage --location eastus -o table` and request an increase. Not every size is offered in every region, so check what is available before you choose.

## Resizing

To resize, pick a new size in the portal (**Size** blade) or run `az vm resize`. Points to remember:

- The VM **restarts** during a resize, so plan a maintenance window.
- If the new size isn't available on the hardware cluster that hosts the VM, **deallocate** it first; then every size in the region is available.
- Sizes don't all support the same features: number of data disks, Premium storage, accelerated networking, security type. Check before you move.

## States and billing

| State | What it means | Compute billed? |
|---|---|---|
| Running | The VM is on | Yes |
| **Stopped** | Shut down from inside the OS; the hardware is still allocated | **Yes** |
| **Stopped (deallocated)** | Stopped from the portal or `az vm deallocate`; hardware released | **No** |

Disks are billed in every state. **Auto-shutdown** (Management tab) stops and deallocates the VM at a set time each day. When a VM is deallocated, a public IP with **dynamic** allocation can change; Standard public IPs are always static.

## Extensions and connecting

**VM extensions** are small agents that run tasks after deployment, such as the **Custom Script** extension (run a script) and the **Azure Monitor Agent** (send logs and metrics). To connect, use **SSH** for Linux, **RDP** for Windows, **Azure Bastion** to connect through the browser without a public IP, or **Run Command** to run a script inside the VM from the portal or CLI.

## Worked example

A Linux web server: Ubuntu image, size `Standard_B2s` because the load is light, Trusted launch, an SSH key, no open inbound ports except HTTP behind a network security group, and cloud-init custom data that installs nginx. A month later the site is busier, so you resize to a D-series size during a quiet hour. The VM restarts and comes back with more CPU and memory.

## Try it

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Create a VM: `az vm create --resource-group rg-az104-labs --name vm-web01 --image Ubuntu2404 --size Standard_B2s --admin-username azureuser --generate-ssh-keys`.
3. List the sizes it can move to: `az vm list-vm-resize-options --resource-group rg-az104-labs --name vm-web01 -o table`.
4. Resize it: `az vm resize --resource-group rg-az104-labs --name vm-web01 --size Standard_D2s_v5` (use a size from step 3).
5. Run a command inside it: `az vm run-command invoke --resource-group rg-az104-labs --name vm-web01 --command-id RunShellScript --scripts "uptime"`.
6. Deallocate it with `az vm deallocate --resource-group rg-az104-labs --name vm-web01` and check the state in the portal.
7. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Only **Stopped (deallocated)** stops compute billing; shutting down inside the OS does not.
- A resize restarts the VM; if the size isn't listed, deallocate first.
- A quota error on deployment means the vCPU quota for that family and region is used up.
- Match the family to the workload: E for memory, F for compute, N for GPU, B for light, variable loads.

## Key terms

- **Size**: the vCPUs, memory and features of a VM, such as `Standard_D2s_v5`.
- **Trusted launch**: a security type with Secure Boot and a virtual TPM.
- **Custom data**: a script or file, often cloud-init, passed to the VM at first boot.
- **Deallocate**: stop a VM and release its hardware, which stops compute billing.
- **VM extension**: an agent that configures or monitors a VM after deployment.
