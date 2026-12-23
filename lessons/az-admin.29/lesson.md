# Creating an App Service web app and using deployment slots

Every time your team deploys a new version of the company website, visitors see errors for a minute while the app restarts, and if the release is broken, rolling back takes another deployment. **Deployment slots** in **Azure App Service** fix both problems: you prepare the new version on the side, then swap it into production in one move.

Think of a theatre. A deployment slot is a dressing room next to the stage: the next act gets ready there, then the two acts swap places in one move.

## Creating a web app

When you create a web app you choose:

- **Name**: the default hostname is `<name>.azurewebsites.net`. New apps can instead get a **unique default hostname** that adds a random hash and the region to the name, so check which form the portal shows you.
- **Publish**: code or a container image.
- **Runtime stack**: for example .NET, Node.js, Python or Java (for code).
- **Operating system** and **region**.
- **App Service plan**: the compute the app runs on.

## Configuration

- **App settings** and **connection strings** reach your code as environment variables. A value can be an **Azure Key Vault reference**, such as `@Microsoft.KeyVault(SecretUri=...)`, so the secret stays in the vault.
- **General settings**: **Always On** keeps the app loaded, the HTTP version, and the **FTP state** (turn FTP off or allow FTPS only).
- **Health check**: a path such as `/health` that App Service calls on each instance; unhealthy instances are taken out of rotation.

## Deployment options

ZIP deploy (`az webapp deploy`), **GitHub Actions**, **Azure DevOps** pipelines, local Git, or a container image from a registry. Any of these can deploy to a slot instead of to production.

## Deployment slots

Slots need the **Standard tier or higher** (5 slots in Standard, 20 in Premium). Each slot is a live app with its own hostname, such as `<name>-staging.azurewebsites.net`, running on the same plan.

A **swap** works like this:

1. App Service applies the target slot's settings to the source slot's instances.
2. It **warms up** the source slot: every instance restarts and must answer a request.
3. When all instances are warm, it switches the routing. Production now runs the new version, with no cold start.
4. The old version is now in the staging slot, so **rolling back** is just another swap.

**Swap with preview** pauses after step 1 so you can test the staging slot with production settings, then complete or cancel the swap. **Auto swap** swaps a slot into production automatically after each deployment to it.

## What swaps and what stays

| Swaps with the content | Stays with the slot |
|---|---|
| Code and content | Settings marked as **deployment slot settings** (sticky) |
| General settings such as the stack version | Custom domains, and TLS settings and certificates |
| App settings and connection strings not marked sticky | Scale settings and Always On |
| | Publishing endpoints |

Mark a setting as a **deployment slot setting** when it belongs to the environment, not to the code: a staging database connection string must never follow the code into production.

## Traffic routing

You can send a percentage of production traffic to a slot, for example 10% to staging, to test a version with real users. Set it back to 0% to stop. A user's session sticks to the slot it was routed to.

## Worked example

A shop's web app runs version 1 in production on a Standard plan. You create a `staging` slot and mark the `DB_CONNECTION` setting as sticky, so each slot keeps its own database. You deploy version 2 to staging with ZIP deploy and test it at the staging hostname. Then you swap: App Service warms up version 2 with the production settings and switches the routing. Visitors see version 2 with no errors. An hour later you find a bug, so you swap again and version 1 is back in production within the time of one swap.

## Try it

A Standard plan bills by the hour while it exists, so finish with the clean-up step.

1. Create a resource group, a Standard plan and an app:
   ```bash
   az group create --name rg-az104-labs --location eastus
   az appservice plan create --resource-group rg-az104-labs --name plan-web --sku S1 --is-linux
   az webapp create --resource-group rg-az104-labs --plan plan-web \
     --name <unique-app-name> --runtime "NODE:20-lts"
   ```
2. Create a staging slot: `az webapp deployment slot create --resource-group rg-az104-labs --name <unique-app-name> --slot staging`.
3. Add a sticky setting: `az webapp config appsettings set --resource-group rg-az104-labs --name <unique-app-name> --slot staging --slot-settings ENVIRONMENT=staging`.
4. Swap staging into production:
   ```bash
   az webapp deployment slot swap --resource-group rg-az104-labs \
     --name <unique-app-name> --slot staging --target-slot production
   ```
5. Send 10% of traffic to staging: `az webapp traffic-routing set --resource-group rg-az104-labs --name <unique-app-name> --distribution staging=10`.
6. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Deployment slots need Standard or higher; Basic has none.
- A swap warms up the source slot before switching, so there is no downtime.
- Settings marked as deployment slot settings stay with the slot.
- Roll back by swapping again.
- Traffic routing sends a percentage of production traffic to a slot.

## Key terms

- **Deployment slot**: a live app with its own hostname that shares the plan.
- **Swap**: exchanging the content of two slots after warm-up.
- **Swap with preview**: a swap that pauses so you can test before completing it.
- **Auto swap**: an automatic swap after each deployment to a slot.
- **Slot setting (sticky)**: a setting that stays with its slot during a swap.
