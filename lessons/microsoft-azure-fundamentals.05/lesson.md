# Pay for what you use: the consumption-based model and cloud pricing models

A company plans a new online store. On-premises, it would have to buy enough servers for the busiest day of the year, Black Friday, and pay for all of them upfront, even though most would sit idle for eleven months. In the cloud, it pays for a small setup most of the year and more on the busy days. That's the **consumption-based model**, and it changes how IT is paid for.

## CapEx and OpEx

| | **Capital expenditure (CapEx)** | **Operational expenditure (OpEx)** |
|---|---|---|
| What | **Upfront** spending on **physical infrastructure** | Spending on **services as you use them** |
| Examples | Buying servers, building a datacenter | Cloud subscriptions, paying per hour of a VM |
| Accounting | **Depreciated** over several years | Deducted in the period it's spent |
| Risk | You pay even if you over-estimated | You pay only for what you consume |

Traditional datacenters are mostly **CapEx**. The cloud is mostly **OpEx**.

## The consumption-based model

In the **consumption-based model**:

- There's **no upfront cost** for hardware.
- You **pay only for what you use**: for example per second of compute, per GB stored, per million requests.
- When you **stop using** a resource and delete it, you **stop paying**.
- You **don't need to buy for peak capacity**: add resources when demand rises and remove them when it falls.

## Azure pricing models

Azure offers several ways to pay, each suited to a different kind of workload.

### Pay-as-you-go

Pay per second, minute or hour with **no commitment**. It's the **most flexible** option and the right choice for **unpredictable** or short-lived workloads, and for trying things out.

### Azure Reservations

**Commit** to a **specific resource**, such as a particular VM size in a particular region, for **one or three years**, in exchange for a **large discount** compared with pay-as-you-go. Best for **steady, predictable** workloads that run all the time. You can pay upfront or monthly.

### Azure savings plan for compute

**Commit** to a **fixed hourly spend** on compute for **one or three years**. The discount applies across eligible compute services, **VM sizes and regions**, so it's **more flexible** than a reservation if your usage changes shape, though the discount can be a little smaller.

### Azure Spot Virtual Machines

Use Azure's **spare capacity** at **deep discounts**. Azure can **evict** (stop) spot VMs at short notice when it needs the capacity back, so they suit **interruptible** work: batch jobs, rendering, testing.

### Azure Hybrid Benefit

If you already own **Windows Server** or **SQL Server** licences (with Software Assurance or qualifying subscriptions), **reuse** them in Azure and pay only for the underlying compute, not for the licence again.

## Choosing a pricing model

| Workload | Best fit |
|---|---|
| Unpredictable, short-term, experiments | **Pay-as-you-go** |
| Steady, always-on, same VM size and region | **Reservation** |
| Steady spend, but sizes or regions change | **Savings plan** |
| Can be interrupted, flexible timing | **Spot VMs** |
| You already own Windows Server or SQL Server licences | Add **Azure Hybrid Benefit** |

## A worked example

1. The online store's web servers run all year at a steady level: **three-year reservations**.
2. Extra servers for Black Friday are added for a few days: **pay-as-you-go**.
3. Nightly image processing can wait if interrupted: **spot VMs**.
4. The store's SQL Server licences come with it: **Azure Hybrid Benefit**.

## Exam tips

- **CapEx** = upfront, physical, depreciated. **OpEx** = pay as you use.
- The cloud's **consumption-based model** means no upfront cost and paying only for what you use.
- **"Steady, predictable"**: reservation or savings plan. **"Can be interrupted"**: spot. **"Unpredictable"**: pay-as-you-go.

## Key terms

- **Depreciation**: spreading the cost of an asset over its useful life.
- **Eviction**: Azure stopping a spot VM to reclaim capacity.
