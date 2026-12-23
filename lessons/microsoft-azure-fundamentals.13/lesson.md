# What affects Azure costs: resource type, usage, region, bandwidth and how you buy

Two teams run the same web app on Azure. One pays twice as much as the other. Same code, same users. The difference is in the choices: the size of the virtual machines, the region, how much data leaves Azure, whether they committed to a reservation, and whether anyone deleted the test machines. The exam asks you to **describe the factors that affect costs in Azure**, and each factor has a way to lower it.

## Resource type and size

Every service has its own pricing, and within a service the **size and tier** matter. A larger virtual machine size, a **Premium** storage tier or a higher database tier costs more. Pick the smallest size that meets the need, and resize later if required.

## Consumption

Azure is **pay as you go**: you pay for what you use, often per second, per hour or per GB. If you can **commit** to steady use, you pay less:

- **Azure Reservations**: commit to a specific resource (for example a VM size in a region) for **one or three years** for a significant discount.
- **Azure savings plan for compute**: commit to a fixed **hourly spend** on compute for one or three years, with flexibility across sizes and regions.
- **Spot virtual machines**: use spare capacity at a deep discount, for work that can be **interrupted** (Azure can evict them).

## Maintenance

Resources you no longer use **still cost money**. A deleted VM can leave behind its **managed disks**, **public IP address** and backups. Idle VMs that are running still bill for compute. Clean up regularly, and stop or **deallocate** VMs you don't need (a stopped-but-allocated VM still bills for compute).

## Geography

**Prices differ by region**, because power, labour and taxes differ. The same VM can cost more in one region than another. Choose regions for latency, compliance and price together.

## Network traffic (bandwidth)

- **Inbound data** (ingress) into Azure is generally **free**.
- **Outbound data** (egress) to the internet is **charged**, and so is data transferred **between regions** and between availability zones in some cases.
- Keep chatty services in the same region, and use caching or a content delivery network to reduce egress.

## Subscription type and offers

The way you buy matters: a **free account** with credits, **pay-as-you-go**, an **Enterprise Agreement**, or a **Microsoft Customer Agreement**, each with its own prices and terms. Some subscriptions include usage allowances.

## Azure Marketplace

Third-party solutions bought through **Azure Marketplace** add their own charges (software licences) on top of the Azure resources they run on.

## Licences: Azure Hybrid Benefit

If you already own **Windows Server** or **SQL Server** licences with Software Assurance (or qualifying subscriptions), **Azure Hybrid Benefit** lets you reuse them in Azure, so you don't pay for the licence again.

## Summary table

| Factor | Raises cost | Lowers cost |
|---|---|---|
| Resource type | Large sizes, premium tiers | Right-size |
| Consumption | Pay-as-you-go for steady loads | Reservations, savings plan, spot VMs |
| Maintenance | Orphaned disks, idle VMs | Clean up, deallocate |
| Geography | Expensive regions | Compare regions |
| Bandwidth | Egress, cross-region traffic | Keep traffic local |
| Licences | Paying for licences again | Azure Hybrid Benefit |

## Exam tips

- **Inbound data is free; outbound is charged.**
- Reservations and savings plans are for **steady, committed** workloads; spot VMs for **interruptible** work.
- A stopped VM that's still **allocated** keeps billing for compute.

## Key terms

- **Egress**: data leaving Azure.
- **Reservation**: a one- or three-year commitment for a discount.
- **Azure Hybrid Benefit**: reusing existing licences in Azure.
