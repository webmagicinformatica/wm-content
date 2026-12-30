# Lab: Estimate a solution with the pricing calculator and report costs by tag

## Goal

Estimate a small solution before you build it, compare pay-as-you-go with a one-year commitment, and then tag your practice resource group so Cost Management can report spending by tag.

## Where and cost

- **Where:** the Azure pricing calculator on the Azure website, then your own Azure subscription in the Azure portal.
- **Time:** about 20 minutes.
- **Cost:** nothing. The pricing calculator creates no resources and needs no sign-in, and tags are free.

## Before you start

You need `rg-az900-labs` and your region. Prices in the calculator change over time and differ by region and currency, so your numbers will not match anyone else's, and that is expected.

## Build an estimate in the pricing calculator

1. In your browser, open azure.microsoft.com/pricing/calculator.
2. On the **Products** tab, search for `Virtual Machines` and select the **Virtual Machines** tile. A message confirms it was added; select **View** (or scroll down to **Your Estimate**).
3. In the **Virtual Machines** section of the estimate, set:
   - **Region:** `<your-region>`
   - **Operating system:** **Linux**
   - **Type:** **Ubuntu** (or **OS only**)
   - **Tier:** **Standard**
   - **Instance:** **B2s** (2 vCPUs, 4 GB RAM)
   - **Virtual machines:** `1`, for `730` **Hours** (a full month)
   - **Savings Options:** **Pay as you go**
4. Note the monthly cost shown for the VM.
5. Scroll back up to **Products**, search for `Storage Accounts` and select the **Storage Accounts** tile. In its section, set:
   - **Region:** `<your-region>`
   - **Type:** **Block Blob Storage**
   - **Performance:** **Standard**
   - **Storage account type:** **General Purpose V2**
   - **Access tier:** **Hot**
   - **Redundancy:** **LRS**
   - **Capacity:** `100` **GB**
6. Leave the operations and data transfer fields at their defaults, and note the storage line's monthly cost and the **Estimated monthly cost** at the bottom of the estimate.

## Compare a commitment and export the estimate

7. In the **Virtual Machines** section, change **Savings Options** from **Pay as you go** to **1 year savings plan**. (Reservations are another way to commit, but 1-year reservations are no longer sold for older sizes such as B2s.) The VM's monthly cost drops; the calculator also shows the upfront or monthly payment for the commitment.
8. Write down both VM figures: pay-as-you-go and one-year commitment. This is the trade-off: a commitment fits a steady workload you will run all year; pay-as-you-go fits work you might stop.
9. At the bottom of the estimate, select **Export** to download it as an Excel file. Open it and check that it lists the VM and the storage account with their monthly costs.

Remember: an estimate is not a bill. What you pay depends on what you actually run, and prices can change.

## Tag the resource group

10. In the Azure portal, open **Resource groups > rg-az900-labs** and select **Tags** in the left menu.
11. Add two tags under the existing `course : az900`:
    - **Name:** `environment`, **Value:** `lab`
    - **Name:** `owner`, **Value:** your name (for example `asha`)
12. Select **Apply**. The **Overview** page now shows the three tags.

CLI fallback (Azure Cloud Shell, Bash): merge the new tags with the existing ones:

```bash
az group update --name rg-az900-labs --set tags.environment=lab tags.owner=<your-name>
```

## Look at costs by resource group and by tag

13. In the search bar, type `Cost analysis` and select **Cost analysis** (part of **Cost Management**). Check that the scope is your subscription.
14. Open the **Accumulated costs** view (from the view menu or **All views**).
15. Select **Group by** and choose **Resource group name**. The chart and table split your costs by group.
16. Select **Group by** again and choose **Tag**, then `environment`. Costs from resources without that tag are shown as **untagged**. Tags are not inherited: a resource group's tags don't appear on its resources' costs unless you use Azure Policy or Cost Management's tag inheritance setting.
17. Look at the dashed **Forecast** part of the chart: Cost Management's estimate of the month's total if you keep spending at the same rate.

New costs can take some hours to appear, and a new account may show almost nothing. That still shows you where to look.

## Check your work

- You have an exported estimate that shows the VM's pay-as-you-go price and its one-year commitment price.
- `rg-az900-labs` shows the tags `environment : lab` and `owner : <your-name>`.

## Clean up

Nothing to remove: the pricing calculator creates nothing, and tags cost nothing. Keep the tags and `rg-az900-labs` for the next labs.
