# VM availability: availability sets, availability zones and SLAs

A shop's website runs on two virtual machines behind a load balancer. One night a power supply fails in a rack, and on another night Azure patches the hosts. If both VMs sat on the same rack or were patched together, the site would go down twice. **Availability sets** and **availability zones** tell Azure to keep your VMs apart, so one event can't take them all.

## Two kinds of event

- **Planned maintenance**: Azure updates the hosts that run your VMs. Most updates don't affect VMs, but some need a reboot.
- **Unplanned failures**: hardware, power or network faults in a rack, or a problem affecting a whole datacentre.

Protection only works with **two or more VMs** running the same role, usually behind a load balancer.

## Availability sets

An availability set spreads its VMs across two kinds of domain inside one datacentre:

| Domain | What it is | Limit |
|---|---|---|
| **Fault domain** | A group of hardware sharing power, cooling and a network switch, like a rack | Up to 3 (depends on the region) |
| **Update domain** | A group of VMs that Azure reboots together during planned maintenance | Up to 20 (5 by default) |

With three VMs in a set, each lands in a different fault domain and a different update domain. A rack failure takes one VM, and during maintenance only one update domain restarts at a time.

A VM can only join an availability set **when it is created**.

## Availability zones

An **availability zone** is a physically separate datacentre, or group of datacentres, in a region, with its own power, cooling and networking. Regions that support zones have three.

- A **zonal VM** is pinned to zone 1, 2 or 3 when you create it.
- Spread VMs across zones to survive the loss of a whole datacentre.
- Use **zone-redundant** resources in front of them, such as **Standard** public IPs and the **Standard Load Balancer**. The Basic SKUs of both were retired on 30 September 2025.
- Zone numbers are logical and are mapped per subscription, so zone 1 in one subscription may not be the same datacentre as zone 1 in another.

## Comparing the SLAs

| Deployment | What it survives | SLA |
|---|---|---|
| Single VM | Nothing beyond the host's own resilience | Has its own SLA, highest when all its disks are Premium SSD or better |
| Two or more VMs in an availability set | A rack failure, planned maintenance | Higher |
| Two or more VMs across availability zones | The loss of a datacentre | Highest of the three |

The exact percentages can change, so **check the current SLA page** for Virtual Machines rather than memorising numbers. The order is what matters: zones above sets, sets above a single VM.

## Placement is decided at creation

You **can't add an existing VM** to an availability set, and you can't move it into a zone in place. To change placement, delete the VM but **keep its disks**, then create a new VM from those disks in the set or zone. A VM can be in an availability set or in a zone, not both.

Two related tools:

- A **proximity placement group** keeps VMs physically close for the lowest network latency.
- A **capacity reservation** reserves compute capacity for a VM size in a region or zone, so you can deploy even when demand is high.

## Worked example

The shop moves to a region with zones. You create three web VMs with `--zone 1`, `--zone 2` and `--zone 3`, put a zone-redundant Standard Load Balancer with a Standard public IP in front, and add a health probe. When one zone has an outage, the load balancer sends traffic to the other two.

## Try it

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Create an availability set: `az vm availability-set create --resource-group rg-az104-labs --name avset-web --platform-fault-domain-count 2 --platform-update-domain-count 5`.
3. Create a VM in it: `az vm create --resource-group rg-az104-labs --name vm-web01 --image Ubuntu2404 --size Standard_B1s --availability-set avset-web --admin-username azureuser --generate-ssh-keys`.
4. Create a zonal VM: the same command with `--name vm-web02 --zone 2` and without `--availability-set`.
5. Check placement: `az vm show --resource-group rg-az104-labs --name vm-web02 --query zones`.
6. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Fault domains protect against hardware failures; update domains protect against planned maintenance.
- An availability set has up to 3 fault domains and up to 20 update domains.
- Zones protect against the loss of a datacentre and give the highest VM SLA.
- You can't add an existing VM to an availability set; recreate it from its disks.

## Key terms

- **Fault domain**: hardware that shares power and network, like a rack.
- **Update domain**: VMs that are rebooted together during planned maintenance.
- **Availability zone**: a physically separate datacentre location within a region.
- **Zonal VM**: a VM pinned to one availability zone.
- **Zone-redundant**: a resource that runs across all zones of a region.
