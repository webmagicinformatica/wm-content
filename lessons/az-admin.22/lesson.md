# Moving virtual machines between resource groups, subscriptions and regions

Your company reorganises its teams. A web server that lived in a shared resource group now belongs to the finance team, whose resources sit in another subscription. A month later, the business also wants a copy of the service in a region closer to its customers. These are three different moves, and Azure uses different tools for each.

## Moving to another resource group or subscription

A move between resource groups or subscriptions changes where a resource is **managed and billed**. It doesn't change the region or the hardware.

- In the portal, open the resource group, select the VM and its related resources, and choose **Move > Move to another resource group** or **Move to another subscription**.
- With the Azure CLI, use `az resource move` with the resource IDs and the destination group (and subscription).

A VM depends on other resources, and they must move **together**:

| Resource | Why it goes with the VM |
|---|---|
| OS and data disks | The VM can't run without them |
| Network interface (NIC) | Attaches the VM to its network |
| Public IP address | Attached to the NIC |
| Network security group | Attached to the NIC or subnet |
| Virtual network | Must move with the VM for a **subscription** move, with everything in it; optional for a resource group move in the same subscription |

If you move a virtual network, every resource that depends on it must move in the same operation.

What to expect:

- Azure **validates** the move first and lists any problem.
- The source and destination resource groups are **locked** during the move: you can't add, change or delete resources in them until it finishes.
- The VM **keeps running** in most cases.
- Every moved resource gets a **new resource ID**, because the ID contains the subscription and resource group. Update scripts, templates, dashboards and alerts that use the old IDs.
- Role assignments made directly on a moved resource don't move with it; check access afterwards.

## Limits

- Both subscriptions must be in the **same Microsoft Entra tenant**.
- The **resource providers** the resources use (such as Microsoft.Compute and Microsoft.Network) must be registered in the destination subscription, and it needs enough quota.
- Some VMs need **extra steps**, for example VMs protected by Azure Backup or created from Azure Marketplace images with a plan. Check the current documentation on move support before you start.

## Moving to another region

A resource group or subscription move never changes the region. To run a VM in another region, Azure **creates new resources** there. You have three options:

| Option | How it works | Best for |
|---|---|---|
| **Azure Resource Mover** | A guided move of VMs and their dependencies in stages | Planned region moves |
| **Azure Site Recovery** | Replicates the VM to the target region, then you fail over | Moves that need minimal downtime; also disaster recovery |
| Redeploy from a template | Export or write a template, deploy it in the new region, copy the data | Simple or stateless servers |

**Azure Resource Mover** works in four stages after you add the resources and resolve their dependencies:

1. **Prepare**: creates what the move needs in the target region.
2. **Initiate move**: creates the target VM and its resources.
3. **Commit**: completes the move (or **Discard** to cancel and keep the source).
4. **Delete source**: removes the original resources when you're happy.

## What doesn't move in place

- A VM can't be moved to an **availability zone** by a simple move. Use Azure Resource Mover or recreate the VM from its disks.
- A virtual network can't move to another region. A region move creates a new virtual network in the target region.

## Worked example

The web server first moves to the finance subscription: you select the VM, its two disks, its NIC, its public IP, its network security group and its virtual network (the web server is the only thing in it), and move them together to `rg-finance-web`. Validation passes, the VM keeps running, and you update the monitoring alerts to the new resource IDs. Later, Azure Resource Mover takes the same server to a second region: you add the VM, let Resource Mover add its dependencies, then prepare, initiate move, test, commit and delete the source.

## Try it

1. Create two resource groups: `az group create --name rg-az104-labs --location eastus` and `az group create --name rg-az104-labs-target --location eastus`.
2. Create a small VM: `az vm create --resource-group rg-az104-labs --name vm-move01 --image Ubuntu2404 --size Standard_B1s --admin-username azureuser --generate-ssh-keys`.
3. List the resources to move: `az resource list --resource-group rg-az104-labs --query "[].id" -o tsv`.
4. Move them all: `az resource move --destination-group rg-az104-labs-target --ids $(az resource list --resource-group rg-az104-labs --query "[].id" -o tsv)`.
5. Check the new IDs: `az vm show --resource-group rg-az104-labs-target --name vm-move01 --query id`.
6. Clean up: `az group delete --name rg-az104-labs-target --yes --no-wait` and `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- A VM's subscription move takes its virtual network and everything in that network with it. VMs in an availability set can't be moved one at a time.
- Moving between resource groups or subscriptions doesn't change the region, and resource IDs change.
- Subscriptions must share the same Microsoft Entra tenant; register the providers in the destination.
- Move a VM with its disks, NIC and public IP together.
- Region moves: **Azure Resource Mover** (prepare, initiate move, commit, delete source) or **Azure Site Recovery**.

## Key terms

- **Resource ID**: the full path of a resource, including subscription and resource group.
- **Dependent resource**: a resource another one needs, such as a VM's NIC.
- **Azure Resource Mover**: a service that moves resources between regions in stages.
- **Commit**: the Resource Mover step that completes a move.
- **Azure Site Recovery**: replication and failover of VMs to another region.
