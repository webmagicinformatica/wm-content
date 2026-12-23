# Your Azure account for hands-on practice: free account, budget alert and clean-up

The best way to learn Azure is to use it: create a resource, look around, break something, delete it. But a forgotten virtual machine can keep running for weeks and run up a bill. This lesson sets up a **practice account** with three safety habits: a **budget alert**, **one resource group per exercise** and a **clean-up** at the end of every session.

## The Azure free account

The **Azure free account** is the easiest way to start. It typically includes:

- **Credit** to spend on any Azure service during the **first 30 days**.
- Some popular services **free for 12 months**, within monthly limits.
- Some services that are **always free**, within limits.

Offers change from time to time, so check the **Azure free account page** for the current details. To sign up, you need a **Microsoft account** (or a work or school account), a **phone number** and a **credit or debit card** for **identity checks**. You aren't charged unless you choose to move to paid usage.

## After the free period: pay-as-you-go

When the credit or free period ends, you can **upgrade to pay-as-you-go**. Then you pay only for what runs. Two things to remember:

- **Stopped isn't deleted.** A stopped virtual machine stops billing for compute only when it's **deallocated**, and its **disks** still cost money. Delete what you don't need.
- **Small things add up**: public IP addresses, disks, backups and log data all carry charges.

## Set a budget alert first

Before you create anything, set a **budget** in **Microsoft Cost Management**:

1. In the Azure portal, open **Cost Management**, then **Budgets**, for your subscription.
2. Create a **monthly** budget with a small amount you're comfortable with.
3. Add **email alerts** at **50%**, **80%** and **100%** of the budget.

A budget alert is like a **smoke alarm, not a sprinkler**: it **tells you** about the problem, but it **doesn't stop spending** on its own. When an alert arrives, find what's running and delete it.

## One resource group per exercise

A **resource group** is a container for related resources. Use it as your **unit of clean-up**:

- Create **one resource group** for each exercise, with a clear name such as **rg-practice-storage**.
- Put **everything** for that exercise in it.
- When you're done, **delete the resource group**, and everything inside it is deleted too.

## Pick one region

Choose **one region near you** and use it for every exercise. It keeps things tidy, makes resources easy to find, and avoids charges for data moving between regions.

## Use the right account

Sign in with an account that's **Owner** of the subscription, so you can create resources and assign roles in the exercises. A **work account** may be limited by your organisation's policies, such as allowed regions or blocked services; a personal practice subscription avoids that.

## Other ways to practise

- **Microsoft Learn sandboxes**: some Microsoft Learn modules give you a **free, temporary subscription** for that module's exercises, with nothing to clean up afterwards.
- **Azure for Students**: if you're a student at an eligible school, you may get credit **without a card**.
- **Visual Studio subscriptions**: some include a monthly Azure credit.

Whatever you use, keep the same habits: a budget, one resource group per exercise and a clean-up at the end.

## The clean-up habit

At the end of every session:

1. Open **Resource groups** and delete the ones you created.
2. Check **All resources** for anything left behind.
3. Glance at **Cost analysis** once a week to see what you've spent.

## Try it

1. Create your free account (or use an existing subscription).
2. Set a **monthly budget** with alerts at 50%, 80% and 100%.
3. Create a resource group called **rg-practice-test** in your chosen region, then **delete** it.

## Key terms

- **Subscription**: the billing and management container for your Azure resources.
- **Budget**: a spending threshold with alerts.
- **Resource group**: a container for related resources that you can manage and delete together.
