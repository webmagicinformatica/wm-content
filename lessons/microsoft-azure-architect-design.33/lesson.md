# High availability for compute: availability zones, scale sets and zone-redundant platforms

Hardware fails every day somewhere in Azure: a host, a rack, occasionally a whole datacentre. High availability means users don't notice. The design questions are how much failure the workload must survive, a server, a datacentre or a region, and what that costs.

## Availability zones

Most Azure regions have **three availability zones**: physically separate datacentres, or groups of datacentres, with independent power, cooling and networking, connected by fast, low-latency links.

- **Zonal** resources are pinned to one zone you choose, such as a VM in zone 1. You get redundancy by deploying copies in several zones yourself.
- **Zone-redundant** resources are spread across zones automatically by the platform, such as zone-redundant storage, a Standard Load Balancer frontend or a zone-redundant App Service plan.

Zones protect against a **datacentre** failure. They don't protect against a **region-wide** outage; for that you need a second region.

## Virtual machines

| Deployment | VM SLA |
|---|---|
| Single VM with Premium SSD or Ultra disks | **99.9%** |
| Two or more VMs in an **availability set** | **99.95%** |
| Two or more VMs across **two or more zones** | **99.99%** |

**Availability sets** are the older option: they spread VMs across **fault domains** (racks with separate power and network) and **update domains** within one datacentre. Prefer zones for new designs in regions that have them.

## Virtual Machine Scale Sets

**Virtual Machine Scale Sets** with **Flexible orchestration** are the recommended way to run groups of VMs:

- Spread instances across **zones** and **fault domains** automatically.
- **Autoscale** on metrics or schedules.
- Mix VM sizes and Spot instances, and use automatic OS upgrades and instance repair.

Put a **zone-redundant Standard Load Balancer** (or Application Gateway v2) in front, with **health probes**, so traffic avoids unhealthy instances. Basic Load Balancer is retired.

## Platform services

Most PaaS compute supports **zone redundancy**, often as a setting at creation:

- **App Service** plans (Premium v3 and v4, Isolated v2), with at least two instances.
- **Azure Functions** on **Premium** or **Flex Consumption**, or **Dedicated** on a zone-redundant App Service plan.
- **Azure Container Apps** environments.
- **AKS** node pools across zones, plus the uptime SLA of the Standard tier.
- **API Management** Premium units across zones.

Check each service: some need the setting at creation and can't be changed later.

## Surviving a region failure

For a region outage, run the workload in **two regions**:

- **Active-active:** both regions serve traffic; capacity in each must handle the load if the other fails.
- **Active-passive:** the second region is on standby, warm or cold, and takes over on failover.
- **Azure Front Door** (global HTTP routing with health probes, WAF and caching) or **Traffic Manager** (DNS-based routing for any protocol) sends users to the healthy region.

Data must be replicated too, with each data service's own replication and failover features.

## Exam patterns

- "Survive a **datacentre** failure": **availability zones**.
- "Survive a **region** failure": a **second region** with Front Door or Traffic Manager.
- "Highest VM SLA": **two or more VMs across zones** (99.99%).
- "Scale automatically and spread across zones": **VM Scale Sets** (Flexible).

## Worked example

A ticket-sales site runs a web front end, an API and background workers. Big on-sale days bring ten times the normal traffic. The design: the web front end on a **zone-redundant App Service plan** with autoscale; the API on **AKS** with node pools across **three zones**; workers in a **Flexible scale set** across zones behind no load balancer, reading from a queue; an **Application Gateway v2** spread across zones in front of AKS. For region failure, the same stack runs **active-passive** in a second region, with **Azure Front Door** routing users and failing over on health probes.

## Try it

1. Create two small VMs in zones 1 and 2: `az vm create -g rg-az305-ha -n vm1 --image Ubuntu2404 --zone 1 --size Standard_B1s --generate-ssh-keys` and the same with `-n vm2 --zone 2` (create the resource group first).
2. In the portal, open each VM's **Overview** and confirm the **Availability zone**.
3. Open **Virtual machine scale sets**, select **Create**, and look at the **Availability zones** and **Orchestration mode** options without creating.
4. Clean up: `az group delete -n rg-az305-ha --yes`.

## Exam tips

- Zones protect against a datacentre failure; a second region protects against a region failure.
- VMs across zones: **99.99%**; availability set: **99.95%**; single premium VM: **99.9%**.
- Front a scale set with a **zone-redundant Standard Load Balancer** and health probes.
- PaaS: turn on **zone redundancy**, usually at creation.

## Key terms

- **Availability zone:** a physically separate location within a region.
- **Zone-redundant:** spread across zones automatically by the platform.
- **Zonal:** pinned to a single zone.
- **Fault domain:** a group of hardware sharing power and network.
- **Flexible orchestration:** the scale set mode that manages standard VMs across zones and fault domains.
