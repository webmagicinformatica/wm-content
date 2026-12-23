# Your Azure practice subscription: budget alerts, one resource group per lab and clean-up

The fastest way to understand a design choice is to build a small version of it. The fastest way to get an unpleasant bill is to forget what you built. A few habits let you practise designs in your own Azure subscription for very little money.

## What you need

- **An Azure subscription where you are Owner.** A free account or a pay-as-you-go subscription both work. Some labs create management groups or role assignments, which need Owner on the subscription.
- **Azure Cloud Shell (Bash).** It runs in the browser from the Azure portal, with the Azure CLI already installed and signed in as you. Nothing to install on your computer.
- **The Azure portal** for the steps that are easier to see than to type.

## Habit 1: a budget with alerts

In **Microsoft Cost Management**, create a monthly budget on your subscription, for example a small amount in your currency, with email alerts at 50%, 80% and 100% of actual spend. A budget is an **alert, not a spending cap**: Azure keeps running resources when you pass it. It tells you something was left running.

## Habit 2: one resource group per lab

Each lab creates everything inside one resource group named `rg-az305-<topic>`, for example `rg-az305-sql`. Deleting the resource group deletes everything in it, so clean-up is one command:

```bash
az group delete --name rg-az305-sql --yes --no-wait
```

## Habit 3: tags that say when something should go

Tag every lab resource group:

```bash
az group create --name rg-az305-demo --location westeurope \
  --tags course=az305 expires=2027-01-31
```

Then list anything you forgot:

```bash
az group list --tag course=az305 --query "[].{name:name, expires:tags.expires}" -o table
```

## Habit 4: one region, and its pair

Pick one region near you that supports **availability zones**, and use it for every lab. The recovery and high availability labs also use its **paired region**. Model and service availability differs by region, so if a lab step fails with a "not available in this region" error, try your region's pair or another zone-enabled region.

## What labs cost

Most labs cost cents if you delete them the same day. A few resources bill by the hour whether you use them or not: databases, Service Bus Standard namespaces, NAT gateways, virtual machines and private endpoints. Those labs say so and tell you to delete them the same day. No lab asks you to lock anything permanently, such as an immutability policy or a backup vault lock.

## Who can do what

If you share a subscription with colleagues, agree the naming convention and tags first, and give each person Contributor on their own resource groups instead of Owner on the subscription. That keeps one person's lab from deleting another's, and it mirrors how real organisations delegate access by scope. If you can't create management groups or policy assignments because you aren't Owner, do those steps at resource group scope instead, or read them and skip ahead.

## Worked example

You start a networking lab at 7 pm, create `rg-az305-net` with the tag `expires` set to tomorrow, and get interrupted. Next morning the budget alert hasn't fired, but your daily habit is to run the `az group list --tag course=az305` command. It shows `rg-az305-net`, you delete it, and the hours it ran cost you a small amount instead of a month of charges.

## Try it

1. In the Azure portal, open **Cost Management > Budgets > Add** and create a monthly budget with alerts at 50%, 80% and 100%.
2. Open Cloud Shell (Bash) and run `az account show` to confirm the subscription.
3. Create a resource group `rg-az305-demo` with the tags `course=az305` and an `expires` date.
4. List resource groups by tag with the command above.
5. Clean up: `az group delete --name rg-az305-demo --yes`.

## Exam tips

- A budget alerts; it does not stop resources. To enforce limits, combine budgets with Azure Policy or automation.
- Resource groups are lifecycle containers: resources that are deployed and deleted together belong together.
- Tags support cost reporting and ownership, but they are not inherited unless a policy adds them.

## Key terms

- **Budget:** a cost threshold in Microsoft Cost Management that sends alerts.
- **Resource group:** a container for resources that share a lifecycle.
- **Tag:** a name-value pair on a resource for cost, ownership or automation.
- **Paired region:** the region Azure pairs with yours for recovery and planned maintenance.
