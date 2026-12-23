# Interpreting usage reports for metered products

The monthly GitHub bill is higher than last month, and finance wants to know why by Friday. Licences have not changed, so the difference is in metered products: things billed by how much you use them, such as GitHub Actions minutes, storage and GitHub Codespaces. The billing usage pages and the usage report tell you exactly which product, organization and repository the spend came from, if you know how to read them.

## The usage page

On GitHub's enhanced billing platform, open **Billing & Licensing** and then the **Usage** (or **Metered usage**) view:

- for an **organization**: the organization's **Settings**, then **Billing & Licensing** under Access;
- for an **enterprise** (GitHub Enterprise Cloud): the enterprise's **Billing & Licensing** tab.

The page has three controls:

- **Filter**: limit the data to a product (for example Actions), an organization, a repository, a cost center or a SKU.
- **Group by**: split the chart and table by product, SKU, organization, repository or cost center. The options change with your filters.
- **Time frame**: the period to show, such as the current billing cycle or a past month.

The chart and the usage breakdown table below it both follow your choices. You can download the chart data from the chart's options menu. Menu names change, so check the current documentation if yours differ.

## The usage report

For detail, select **Get usage report**, choose the report and period, and select **Email me the report**. GitHub emails a download link to your primary email address, and the link expires after 24 hours. There are two main reports:

| Report | Period | Extra detail |
|---|---|---|
| Summarized usage report | Up to one year | Daily totals per product, SKU, organization and repository |
| Detailed usage report | Up to 31 days | Adds `username`, `user_id` and `workflow_path` |

The main columns are `date`, `product`, `sku`, `quantity`, `unit_type`, `applied_cost_per_quantity`, `gross_amount`, `discount_amount`, `net_amount`, `organization`, `repository` and `cost_center_name`.

- **SKU** (stock keeping unit) is the exact thing billed, such as Linux minutes or Codespaces storage.
- **gross_amount** is the full price of the usage, **discount_amount** is what is covered (for example by included usage or free public repository usage), and **net_amount** is what you pay.

## What drives each product

- **GitHub Actions minutes**: billed by runner type and operating system. Windows and macOS minutes cost more than Linux minutes, and larger runners cost more again. Self-hosted runners use no minutes. Actions on public repositories with standard GitHub-hosted runners are free.
- **Storage**: GitHub Actions artifacts and GitHub Packages are billed by storage used over the month; check the current documentation for how cache storage is billed.
- **GitHub Codespaces**: compute is billed per hour by machine type while a codespace runs, and storage while it exists, even when stopped.
- **Git LFS**: storage and bandwidth for large files.

Most of these include a monthly quota with the plan, which resets at the start of each billing cycle. Quotas and prices change, so check the current pricing page. GitHub also sends included-usage alerts as you approach and reach a quota.

## Budgets and alerts

A **budget** sets a spending amount for a product or a SKU, scoped to the enterprise, an organization, a repository or a cost center. Create one under **Billing & Licensing > Budgets and alerts > New budget**.

- **Alerts** can fire at 75%, 90% and 100% of the budget, in the UI and by email, to owners and billing managers by default.
- For metered products such as GitHub Actions and GitHub Codespaces, you can tick **Stop usage when budget limit is reached**. For most licence-based products, such as GitHub Copilot or GitHub Enterprise seats, a budget only alerts. GitHub Advanced Security licence budgets are the exception: at the limit they stop the products being enabled on more repositories, without turning them off where they already run.
- A budget counts usage only from the day you create it, so the first billing cycle can still go over the amount.
- Avoid overlapping budgets, such as a product budget and a SKU budget for the same usage: the first one to run out can block people unexpectedly.

## Cost centers

A **cost center** groups resources so their spend can be charged back to a business unit. Enterprise owners and billing managers can create them for any resource; organization owners for their own organization's resources. You can add organizations, repositories, users and enterprise teams. Metered usage such as Actions minutes is charged to the cost center that holds the repository or organization where it happened; licence-based products are charged by user. With Azure billing, each cost center can be billed to its own Azure subscription. You can then filter the usage page and the report by cost center.

## Worked example

Finance asks why the Actions line rose. You request the summarized report for the last two months and rank repositories by Actions minutes:

```python
import csv
from collections import Counter

minutes = Counter()
with open("usage_report.csv") as f:
    for row in csv.DictReader(f):
        if row["product"].lower() == "actions" and row["unit_type"].lower() == "minutes":
            minutes[row["repository"]] += float(row["quantity"])

for repo, total in minutes.most_common(5):
    print(f"{total:>10.0f}  {repo}")
```

The top repository ran most of its minutes on macOS runners after a new mobile workflow was added. That explains the rise, and gives the team something concrete to optimize.

## Try it

1. In an organization you own, open **Settings > Billing & Licensing** and the usage view.
2. Filter to Actions and group by repository, then by SKU.
3. Select **Get usage report** and request a summarized report for the current month.
4. Clean up: delete the downloaded file when you have read it.

## Exam tips

- Filter and group the usage page by product, organization, repository, cost center or SKU to find where spend comes from.
- The detailed report adds user and workflow path, but covers at most 31 days.
- Budgets can stop metered usage at the limit; for most licences they only alert (GitHub Advanced Security licences are the exception).
- Cost centers charge usage back to business units, and can each have their own Azure subscription.

## Key terms

- **Metered product**: a product billed by how much you use it.
- **SKU**: the specific billed item, such as Linux Actions minutes.
- **Budget**: a spending amount with alerts, and optionally a stop at the limit.
- **Cost center**: a group of resources whose spend is reported and billed together.
