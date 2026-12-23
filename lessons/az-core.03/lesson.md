# Availability zones and Azure datacenters

Imagine a cooling failure in one building full of servers. Every virtual machine in that building stops. If your whole application ran there, your users see an error page. If it ran in three buildings a few kilometres apart, they probably notice nothing. That second design is what **availability zones** give you.

## Azure datacenters

Everything in Azure runs in **datacenters**: large facilities with racks of servers, storage and networking equipment, each with its own power, cooling and network connections. Microsoft builds and runs them, handles physical security and replaces failed hardware.

You never pick a datacenter directly, and you can't visit one. Instead, you pick a **region**, and inside zone-enabled regions you can pick an **availability zone**. Datacenters are the building blocks underneath both.

## What an availability zone is

An **availability zone** is a physically separate location within an Azure region, made up of one or more datacenters with **independent power, cooling and networking**. The zones in a region are close enough to be connected by a high-speed, low-latency private network, and far enough apart that a local problem, such as a fire, a flood or a power failure, is unlikely to affect more than one zone.

- A region that supports zones has **at least three** availability zones.
- Not every region supports availability zones, and not every service in a zone-enabled region does. Check the documentation for your region and service.
- Azure doesn't charge for data moving between availability zones in the same region; data moving between regions is charged.

## Zonal and zone-redundant services

Azure services use zones in two ways:

| Type | What happens | Examples |
|---|---|---|
| **Zonal** | You pin a resource to one zone that you choose. | A virtual machine in zone 1, a managed disk, a public IP address in one zone |
| **Zone-redundant** | Azure replicates or spreads the resource across zones for you. | Zone-redundant storage (ZRS), Azure SQL Database with zone redundancy |

Some services are **non-regional**: they are always available whatever happens in a single region, for example Microsoft Entra ID.

With zonal resources, resilience is your design job: you place one VM in each of three zones and put a load balancer in front of them. With zone-redundant services, Azure does the spreading for you.

## Zones versus regions

Availability zones protect you from the failure of a **datacenter or a zone**. They don't protect you from a whole **region** going down. For that you need a second region, often the region's pair, with your data replicated and a plan to fail over.

| Problem | Protection |
|---|---|
| One server or rack fails | Several instances (for example a scale set) |
| One datacenter or zone fails | Availability zones |
| A whole region fails | A second region (region pairs, geo-replication) |

## A worked example

A team runs a booking website on virtual machines in one region.

1. They create three VMs, one in **zone 1**, one in **zone 2** and one in **zone 3**.
2. A zone-redundant **Azure Load Balancer** sends traffic to all three.
3. The database is **Azure SQL Database** with zone redundancy turned on, so its copies are spread across zones.
4. A power failure takes zone 2 offline. The load balancer stops sending traffic to the VM there; the other two VMs and the database keep serving users.

If the whole region failed, this design would not be enough, and the team would add a second region.

## Try it

1. In the Azure portal, start creating a virtual machine (don't create it).
2. Under **Availability options**, choose **Availability zone** and see which zones your region offers. If the option is missing, your region doesn't support zones.
3. Cancel. Nothing was created.

## Exam tips

- An availability zone is one or more **datacenters** with independent power, cooling and networking.
- A zone-enabled region has **at least three** zones.
- **Zonal** = pinned to one zone; **zone-redundant** = spread across zones by Azure.
- "Survive a datacenter failure" points to **availability zones**; "survive a region failure" points to **another region**.

## Key terms

- **Datacenter**: a facility with servers, storage, networking, power and cooling.
- **Availability zone**: a physically separate group of datacenters within a region.
- **Zonal service**: a resource you place in one specific zone.
- **Zone-redundant service**: a resource Azure replicates across zones automatically.
