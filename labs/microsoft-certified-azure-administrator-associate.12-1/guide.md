# Lab: A web app with a staging slot, a swap and scale out

**Goal:** create an App Service plan and web app, add a staging slot, give each slot a sticky setting, deploy a new version to staging and swap it into production, then scale the plan out and check its TLS settings.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 30 minutes. Deployment slots need the **Standard** tier or higher, so this lab uses an **S1** plan, which is not free: it costs roughly ten cents an hour per instance (check the current pricing page). Delete it the same day.

**Before you start:**

- You need `rg-az104-labs`. Some free and student subscriptions can't create Standard plans; if the first command fails with a quota or SKU error, read the steps and watch the matching lesson instead.
- Choose a globally unique app name (run `echo` on each and note the value; if Cloud Shell reconnects, set it again to that same value, not a new random one):

```bash
APP=web-az104-$RANDOM
```

## 1. Create the plan and the app

```bash
az appservice plan create -g rg-az104-labs -n plan-lab --sku S1 --is-linux
az webapp create -g rg-az104-labs -p plan-lab -n $APP --runtime "PHP:8.3"
az webapp show -g rg-az104-labs -n $APP --query defaultHostName -o tsv
```

Open `https://<the host name>` in a browser. You see App Service's default page. (If `PHP:8.3` isn't offered, run `az webapp list-runtimes --os-type linux` and pick another PHP version.)

## 2. Deploy version 1 to production

```bash
echo '<h1>Version 1</h1>' > index.html
az webapp deploy -g rg-az104-labs -n $APP --src-path index.html \
  --type static --target-path index.html
```

Refresh the browser and see **Version 1**.

## 3. Create a staging slot

```bash
az webapp deployment slot create -g rg-az104-labs -n $APP --slot staging
```

The slot is a separate app with its own host name, `<app>-staging.azurewebsites.net`, running on the same plan.

## 4. Add a sticky setting to each slot

```bash
az webapp config appsettings set -g rg-az104-labs -n $APP \
  --slot-settings ENV_NAME=production
az webapp config appsettings set -g rg-az104-labs -n $APP --slot staging \
  --slot-settings ENV_NAME=staging
```

`--slot-settings` marks each value as a **deployment slot setting**, so it stays with its slot during a swap. In the portal, **Settings > Environment variables** shows **Deployment slot setting** ticked for `ENV_NAME`. Production connection strings are usually sticky in the same way.

## 5. Deploy version 2 to staging and swap

```bash
echo '<h1>Version 2</h1>' > index.html
az webapp deploy -g rg-az104-labs -n $APP --slot staging --src-path index.html \
  --type static --target-path index.html
```

Open `https://<app>-staging.azurewebsites.net` and see **Version 2**, while production still shows **Version 1**. Now swap:

```bash
az webapp deployment slot swap -g rg-az104-labs -n $APP \
  --slot staging --target-slot production
```

Refresh production: it shows **Version 2**, and staging now holds Version 1, ready for a quick swap back if something goes wrong. Check the sticky setting:

```bash
az webapp config appsettings list -g rg-az104-labs -n $APP \
  --query "[?name=='ENV_NAME'].value" -o tsv
```

It prints `production`. The code moved; the sticky setting didn't.

## 6. Scale out and check TLS settings

```bash
az appservice plan update -g rg-az104-labs -n plan-lab --number-of-workers 2
az appservice plan show -g rg-az104-labs -n plan-lab --query sku.capacity
```

It prints `2`: every app and slot on the plan now runs on two instances. In the portal:

1. Open **plan-lab > Settings > Scale out (App Service plan)** and see **Manual** with an instance count of 2. On Standard and above you could add an autoscale rule here instead.
2. Open the web app's **Settings > Configuration > General settings**. Note **HTTPS Only** (turn it **On** and save if it's off) and **Minimum Inbound TLS Version**, which should be **1.2** or higher.

## Check your work

- Production shows **Version 2** after the swap.
- `ENV_NAME` is still `production` in the production slot.
- The plan shows 2 instances.

## Clean up

Delete the app (with its slot) and the plan today, because the S1 plan bills by the hour:

```bash
az webapp delete -g rg-az104-labs -n $APP
az appservice plan delete -g rg-az104-labs -n plan-lab --yes
```

Keep `rg-az104-labs`.
