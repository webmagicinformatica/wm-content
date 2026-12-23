# Estimate before you build: the Azure pricing calculator

Your manager asks a simple question: "If we move the booking app to Azure, what will it cost each month?" You haven't deployed anything yet, and you don't want to guess. The **Azure pricing calculator** gives you an estimate in a few minutes. The exam expects you to describe its purpose and use.

## What the pricing calculator is

The **Azure pricing calculator** is a free web tool on the Azure website that **estimates the cost of Azure services before you deploy them**. You don't need an Azure account or subscription to use it, so anyone (a developer, an architect, a finance colleague) can build an estimate.

## Building an estimate

1. **Add products**: pick the services you plan to use, such as Virtual Machines, Azure Storage and Azure SQL Database.
2. **Configure each one** with the options that drive price:
   - **Region**
   - **Tier** (for example Standard or Premium)
   - **Instance size** (for example a VM with 2 vCPUs and 8 GiB memory)
   - **Hours per month** (730 hours is a full month)
   - **Storage** amount and redundancy
   - **Operating system** and licensing
3. **Add support** if you need a paid support plan.
4. The calculator shows a **monthly** and **upfront** total that updates as you change options.

## Comparing options

The calculator makes trade-offs visible:

- **Pay-as-you-go** versus **one-year or three-year reservations** or an **Azure savings plan**.
- **Azure Hybrid Benefit**, if you already own Windows Server or SQL Server licences.
- One **region** against another.
- A smaller VM size, or running VMs only during working hours.

## Tips for a realistic estimate

- **Count everything**, not just the main servers: disks, backups, bandwidth out of Azure, public IP addresses, monitoring data and support all appear on a real bill.
- **Match the hours** to how the resource really runs. A test VM used eight hours a day, five days a week, runs about 175 hours a month, not 730.
- **Use the right region and currency**: choose the region you'll deploy to and the currency you're billed in, so the numbers match the invoice.
- **Check the licensing option**: a Windows VM includes the Windows licence unless you apply Azure Hybrid Benefit.
- **Revisit the estimate** when the design changes; it's quicker than being surprised by the first bill.

## Saving and sharing

You can **save** estimates (sign in to keep them), **share** a link with colleagues and **export** an estimate to **Excel** for budgets and approvals.

## An estimate is not a bill

The calculator gives an **estimate**. Your actual bill depends on **actual usage**: more traffic, more storage or longer running hours cost more. Prices can also **change**. Track real spending after deployment with **Microsoft Cost Management**.

## Comparing on-premises with Azure

The pricing calculator estimates **Azure** costs. To compare the **total cost of ownership (TCO)** of running servers on-premises with running them in Azure, use the **business case** in **Azure Migrate**, which assesses your existing servers and estimates the costs and savings of moving. (The older standalone TCO calculator has been retired.)

## A worked example

The booking app needs two web VMs, a database and 500 GB of blob storage.

1. Add **Virtual Machines**: two instances, chosen region, 730 hours each.
2. Add **Azure SQL Database** with a suitable tier.
3. Add **Storage Accounts**: 500 GB, hot tier, locally redundant.
4. Switch the VMs to a **three-year reservation** and apply **Azure Hybrid Benefit**: the monthly total drops.
5. **Export** to Excel and send it to the manager.

## Try it

Open the Azure pricing calculator on the Azure website, add one virtual machine, and change the region and the savings option. Watch the total change. No account is needed.

## Exam tips

- **Pricing calculator** = estimate **Azure** costs **before** deploying; free, no account needed.
- **Azure Migrate business case** = compare on-premises costs with Azure (TCO).
- **Cost Management** = track **actual** spending after deployment.

## Key terms

- **Estimate**: a forecast of cost based on chosen options.
- **TCO**: total cost of ownership.
