# Cloud pricing models compared: pay-as-you-go, commitments, spot capacity and data transfer

Two companies run the same application on the same cloud. One pays much less than the other every month. The difference is not the hardware; it is how they pay. Cloud prices are built from a few simple parts, and each provider offers similar ways to pay less when you can commit, or when you can tolerate interruptions.

## What you pay for

Most cloud bills are made of four kinds of charge:

- **Compute time**: virtual machines, containers or functions, billed by the second, minute or hour while they run.
- **Storage**: priced per gigabyte per month (GB-month), plus extras such as snapshots.
- **Requests and operations**: for example, reads and writes to object storage, or calls to an API.
- **Data transfer**: moving data out of the cloud or between regions.

Prices differ by **region**, so the same machine can cost more in one region than another. Always check the provider's pricing page for current numbers.

Most real workloads mix the options below, matching each part of the work to the cheapest option that still fits.

## Pay-as-you-go


**Pay-as-you-go**, also called **on-demand**, means no commitment: you start and stop resources whenever you like and pay for the time used. It is the most flexible option and the most expensive per hour. It suits new projects, unpredictable workloads and short experiments.

Think of a hotel night: you can leave tomorrow, but each night costs the most.

## Commitments for steady use

If you know you will use a certain amount of compute for **one or three years**, you can commit to it in exchange for a lower price:

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Flexible spend commitment | Savings Plans | Azure savings plan for compute | Committed use discounts (spend-based) |
| Commitment to specific resources | Reserved Instances | Azure Reservations | Committed use discounts (resource-based) |
| Automatic discount | No | No | Sustained use discounts on some VM types: the longer a VM runs in a month, the bigger the automatic discount |

A flexible spend commitment keeps applying when you change machine sizes, which makes it a safer first step. You pay for the commitment whether you use it or not, so commit only to the steady base of your usage, not your peaks. This is like a year's lease: cheaper per night, but you pay even when you are away.

## Spot capacity

Providers sell **spare capacity** at a deep discount. The catch: they can **take it back at short notice** when they need it.

- **Amazon EC2 Spot Instances**
- **Azure Spot Virtual Machines**
- **Spot VMs** on Google Cloud

Spot suits **batch and fault-tolerant work**: data processing, rendering, test environments, or extra workers that can stop and restart. Design spot work to save progress often and restart automatically. It does not suit a single database or anything that must not be interrupted. Think of a standby airline seat: cheap, but you can be bumped.

## Data transfer

- **Data coming in** to the cloud (ingress) is usually **free**.
- **Data going out** to the internet (**egress**) is **charged** per gigabyte.
- Data moving **between regions**, and sometimes between zones, is also charged.

Egress surprises many teams, for example a website serving large videos directly from storage. A CDN, caching and keeping traffic within one region can reduce it.

## Licences

Software such as Windows Server or SQL Server needs a licence. You can either **pay for it in the hourly price**, or **bring your own licence** where the terms allow, for example **Azure Hybrid Benefit**, which lets eligible customers use existing Windows Server and SQL Server licences on Azure.

## A worked example

A web shop has a steady base of four servers all year, extra demand during sales, and nightly report jobs.

1. The four base servers run under a **one-year commitment** (Savings Plan, Azure savings plan or committed use discount).
2. Sale-time extras run **on-demand**, so the shop pays only during the sale.
3. The nightly reports run on **spot** capacity; if a machine is taken back, the job restarts.
4. Product images are served through a **CDN** to cut egress charges.

## Try it

1. Open the pricing page for virtual machines on one provider.
2. Pick one small size in one region and note its on-demand price.
3. Find the same size's price with a one-year commitment, and its spot price, if shown.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Committing to peak usage and paying for capacity you don't use.
- Running a production database on spot capacity.
- Forgetting egress charges when designing a data-heavy application.
- Comparing prices across regions without checking that the service exists in both.

## Key terms

- **Pay-as-you-go (on-demand)**: no commitment, highest price per hour.
- **Commitment**: a one- or three-year agreement for a lower price.
- **Sustained use discount**: Google Cloud's automatic discount for long-running VMs of some types.
- **Spot capacity**: discounted spare capacity that can be taken back.
- **Egress**: data leaving the cloud, usually charged.
- **Bring your own licence**: using licences you already own, such as with Azure Hybrid Benefit.
