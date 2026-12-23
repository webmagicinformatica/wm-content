# App Service plans: pricing tiers, scale up and autoscale

Your team runs three small web apps: a public site, an internal API and an admin portal. A marketing campaign is coming, and the public site must cope with five times its usual traffic for a week. Before you touch the apps, you need to understand where they actually run: the **App Service plan**.

## What a plan is

An **Azure App Service** plan is the compute that runs your apps. It defines:

- the **region** the compute lives in;
- the **operating system** (Windows or Linux);
- the **instance size** (CPU and memory of each machine);
- the **instance count** (how many machines).

Every app in a plan runs on **all** of the plan's instances and shares them. Three apps in one plan with two instances means each app runs on both instances. You pay for the plan, not for each app, so grouping small apps in one plan saves money. Put a busy or critical app in its own plan so it cannot starve the others.

## Pricing tiers

The tier decides what the plan can do. Higher tiers unlock features.

| Tier | Compute | Scale out | Deployment slots | Notes |
|---|---|---|---|---|
| **Free** and **Shared** | Shared with other customers | No | No | Development and testing only; Shared allows custom domains, but not TLS bindings |
| **Basic** | Dedicated | Manual only | No | TLS bindings and managed certificates; backups |
| **Standard** | Dedicated | Manual or autoscale | 5 | Rule-based autoscale |
| **Premium v3** and **v4** | Dedicated, faster | More instances, automatic scaling | 20 | Zone redundancy |
| **Isolated v2** | Dedicated, in an App Service Environment | Yes | 20 | Network isolation in your own virtual network |

Instance limits per tier change over time, so check the current documentation and pricing page before you size a plan.

## Scale up and scale out

- **Scale up** (vertical): change the tier or the instance size, for example from Basic B1 to Standard S1, or from S1 to Premium v3 P1v3. Each instance gets more CPU and memory, or the plan gets new features.
- **Scale out** (horizontal): add instances. App Service spreads requests across them.

There are three ways to scale out:

1. **Manual**: you set the instance count (Basic and up).
2. **Rule-based autoscale** (Standard and up): Azure Monitor autoscale adds and removes instances by rules on metrics.
3. **Automatic scaling** (Premium): the platform scales out based on HTTP traffic, keeps **prewarmed instances** ready, and you set a maximum burst. You don't write rules.

## Autoscale rules

A rule-based autoscale setting has:

- a **metric**, such as CPU percentage, memory percentage or HTTP queue length;
- a **threshold** and a time window, such as "average CPU above 70% for 10 minutes";
- an **action**, such as add one instance;
- a **cool-down**, a pause after a scale action before rules are checked again;
- a **minimum**, **maximum** and **default** instance count.

Always pair a scale-out rule with a scale-in rule, or the plan grows and never shrinks.

## Zone redundancy and moving apps

**Zone redundancy** (Premium v2 and later, and Isolated v2) spreads instances across availability zones in a region. In current regions it needs at least two instances; check the documentation for your region.

You can **move an app to another plan** only if the target plan is in the **same resource group and region** (the same webspace) and uses the same operating system. Otherwise, clone or redeploy the app.

## Worked example

The three apps share one Standard S1 Linux plan in East US with one instance. For the campaign, you move the public site to its own Standard S1 plan in the same resource group and region. On that plan you add autoscale: minimum 1, maximum 3, default 1, add one instance when average CPU is above 70% for 10 minutes, and remove one when it is below 30% for 10 minutes. During the campaign the site grows to three instances, then shrinks back to one. The other two apps keep their own plan and are not affected.

## Try it

A Standard plan bills by the hour while it exists, so finish with the clean-up step.

1. Create a resource group: `az group create --name rg-az104-labs --location eastus`.
2. Create a Standard Linux plan and an app:
   ```bash
   az appservice plan create --resource-group rg-az104-labs --name plan-web \
     --sku S1 --is-linux --number-of-workers 1
   az webapp create --resource-group rg-az104-labs --plan plan-web \
     --name <unique-app-name> --runtime "NODE:22-lts"
   ```
3. Scale out by hand: `az appservice plan update --resource-group rg-az104-labs --name plan-web --number-of-workers 2`.
4. Add autoscale with two rules:
   ```bash
   az monitor autoscale create --resource-group rg-az104-labs \
     --resource plan-web --resource-type Microsoft.Web/serverfarms \
     --name autoscale-web --min-count 1 --max-count 3 --count 1
   az monitor autoscale rule create --resource-group rg-az104-labs \
     --autoscale-name autoscale-web --condition "CpuPercentage > 70 avg 10m" --scale out 1
   az monitor autoscale rule create --resource-group rg-az104-labs \
     --autoscale-name autoscale-web --condition "CpuPercentage < 30 avg 10m" --scale in 1
   ```
5. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Apps in one plan share its instances; you pay per plan, not per app.
- Free and Shared can't scale out; Basic scales manually; autoscale needs Standard or higher.
- Scale up changes the tier or size; scale out changes the instance count.
- Deployment slots: 5 in Standard, 20 in Premium; none in Basic.
- Moving an app between plans needs the same resource group and region.

## Key terms

- **App Service plan**: the region, OS, size and count of the machines that run your apps.
- **Scale up**: a bigger tier or instance size.
- **Scale out**: more instances.
- **Automatic scaling**: platform-managed scale out on HTTP traffic, with prewarmed instances (Premium).
- **Cool-down**: the wait after a scale action before rules are evaluated again.
