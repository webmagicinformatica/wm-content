# Controlling consumption: quotas, budgets, billing reports, Spot VMs and Dynamic Workload Scheduler

A research team gets a cloud project for a three-month study. In the first week, a script with a bug starts hundreds of
virtual machines overnight. In the second month, an AI training job needs a batch of GPUs, and the team pays full price
for capacity it only needed for a few days. Neither problem needs a new policy document. Each needs the right control:
a limit, an alert, better visibility or a cheaper way to buy capacity.

## Where controls attach: the resource hierarchy

Budgets, quotas and policies attach to the **resource hierarchy**: the organisation node, folders, projects and
resources. The hierarchy brings four benefits: **access control** set once and **inherited** by everything below,
**security and compliance** policies applied consistently, and **visibility and auditing**, because costs and logs
can be viewed per project or folder.

## Quotas: limits on use

**Quotas** cap how much of a resource a project can use, for example the number of virtual CPUs or GPUs in a region.
Google Cloud sets default quotas that protect both you and other customers from runaway use. You can also set **your
own lower limits** (quota overrides), so a test project can never grow beyond a size you choose. A buggy script hits the
limit instead of the bill.

## Budgets and threshold alerts

A **budget** sets a planned amount for a billing account or project. **Threshold rules** send alerts when actual or
forecast spend reaches percentages you choose, for example **50%, 90% and 100%**. Alerts go by email to billing
administrators and others you choose, and can also be sent as messages that other systems act on.

The key fact: **a budget alerts; it does not stop spending on its own**. If you want automatic action, such as stopping
resources, you have to build it, for example by triggering automation from the budget's notifications.

## Cloud Billing reports

**Cloud Billing reports** show spending by project, service, location, label and time period, and **forecast** the rest
of the month. They answer "what are we spending, where, and where is it heading?" Combined with labels, they show costs
per team or product.

## Cheaper capacity for the right work

- **Spot VMs** use spare capacity at a large discount, but can be stopped at short notice. They suit interruptible,
  fault-tolerant work such as batch jobs, rendering and some testing.
- **Committed use discounts** lower the price of **steady** workloads in return for committing to use for one or three
  years.
- **Dynamic Workload Scheduler** helps you get **GPUs and TPUs** for AI and other accelerator-heavy jobs efficiently. In
  **flex-start** mode, a job waits in a queue and starts when the capacity it needs is available, at a better price than
  standard on-demand. In **calendar** mode, you reserve capacity for a fixed future period, for example a planned training
  run.

Check the current pricing page for the discounts and terms.

## Right-size and switch off

The cheapest resource is one you don't run. **Recommendations** from Active Assist point to **idle** resources (a VM
nobody uses, an unattached disk) and **oversized** ones (a VM using a fraction of its CPU), and suggest what to change.
Schedules can stop development environments at night and at weekends.

## Choosing the control

| Problem | Control |
|---|---|
| Runaway use from a bug or mistake | Quotas, including your own lower limits |
| Spend drifting past the plan | Budgets with threshold alerts |
| Not knowing where money goes | Cloud Billing reports with labels |
| Paying full price for interruptible work | Spot VMs |
| Paying full price for steady work | Committed use discounts |
| Getting GPUs or TPUs for AI jobs efficiently | Dynamic Workload Scheduler |
| Paying for unused resources | Recommendations, right-sizing, schedules |

## A worked example

The research team sets a quota override limiting its project to a modest number of CPUs, so the buggy script fails
safely. A budget alerts the lead at 50%, 90% and 100% of the planned amount. Billing reports, filtered by the label
`study=climate`, show where the money goes. Data preparation runs on Spot VMs, and the GPU training job uses Dynamic
Workload Scheduler in flex-start mode, starting when capacity is free. Recommendations flag two idle VMs, which are
deleted.

## Try it

1. Write down three things that could make a cloud bill grow unexpectedly.
2. Next to each, write the control from the table that would catch it.
3. Mark which controls only warn and which actually limit use.

## Exam tips

- **Budgets alert but don't cap spending** on their own; quotas limit use.
- **Spot VMs** for interruptible work; **committed use discounts** for steady work.
- **Dynamic Workload Scheduler** gets GPUs and TPUs, with **flex-start** and **calendar** modes.
- **Billing reports** show and forecast spend; **recommendations** find idle and oversized resources.

## Key terms

- **Quota**: a limit on how much of a resource a project can use.
- **Budget threshold rule**: an alert at a percentage of planned spend.
- **Flex-start**: Dynamic Workload Scheduler mode that starts a job when capacity is available.
- **Calendar mode**: reserving accelerator capacity for a fixed future period.
- **Right-sizing**: matching resource size to actual need.
