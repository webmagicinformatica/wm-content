# Microsoft Cost Management: cost analysis, budgets and alerts

A small team gets their first big Azure invoice, and it's three times what they expected. A forgotten test cluster ran all month. Nobody noticed, because nobody was watching. **Microsoft Cost Management** is the tool that would have caught it: it shows where the money goes and warns you before a budget is blown.

## What Cost Management is

**Microsoft Cost Management** helps you **monitor, analyse and optimise** your cloud spending. It's built into the Azure portal and is **included at no extra cost** for Azure resources. You open it from a subscription, a resource group, a management group or a billing account, and it shows costs for that **scope**.

## Cost analysis

**Cost analysis** is the interactive view of your costs. You can:

- See **accumulated costs** for the current month and a **forecast** of where the month will end.
- **Group and filter** by subscription, resource group, **service**, **location**, **resource** or **tag**.
- Switch between **daily** and **monthly** views and compare periods.
- Use smart views, such as costs by service or by resource, to find the biggest spenders quickly.

## Budgets

A **budget** sets a **spending threshold** for a scope over a period (monthly, quarterly or yearly). You add **alert conditions** as percentages of the budget, for example **50%, 80% and 100%**, based on actual or forecast cost.

- When a threshold is reached, Cost Management sends an **email** to the people you choose.
- A budget can also call an **action group**, which can trigger automation, such as a runbook or a logic app that shuts down development VMs.
- A budget **doesn't stop spending by itself**. Without automation, resources keep running and billing.

## Cost alerts

Cost Management raises several kinds of **cost alerts**:

| Alert | When it fires |
|---|---|
| **Budget alerts** | Spending reaches a budget threshold |
| **Credit alerts** | Azure credit (for example from an Enterprise Agreement prepayment) is being used up |
| **Department spending quota alerts** | A department reaches its quota (Enterprise Agreement) |
| **Anomaly alerts** | Spending changes unusually compared with the normal pattern |

## Recommendations

Cost Management shows **cost recommendations** from **Azure Advisor**, such as right-sizing or shutting down underused virtual machines, deleting unattached disks, and buying **reservations** for steady workloads.

## Exports

You can schedule **exports** that save your cost data to an **Azure Storage account** every day, week or month, for reporting in tools like Excel or Power BI.

## A worked example

1. The team creates a **monthly budget** of $500 on their subscription, with alerts at 50%, 80% and 100%.
2. They link an **action group** that emails the lead and runs automation to stop VMs tagged environment=dev at 100%.
3. In **cost analysis**, they group by **resource** and find the test cluster at the top.
4. **Advisor** recommends shutting down two idle VMs.
5. Next month, the forecast stays under budget.

## Try it

1. In the Azure portal, open **Cost Management** from your subscription.
2. Open **Cost analysis** and group by **service name**.
3. Open **Budgets** and look at any budget you already have, or create a small one with an alert at 80%.

## Exam tips

- **Cost Management** = see, analyse and optimise actual spending; free for Azure.
- **Budgets** alert at thresholds; they **don't stop** resources unless you add automation.
- **Pricing calculator** is for estimates **before** deployment; Cost Management for **actual** costs **after**.

## Key terms

- **Cost analysis**: interactive exploration of costs.
- **Budget**: a spending threshold with alerts.
- **Action group**: a set of notifications and actions Azure can trigger.
