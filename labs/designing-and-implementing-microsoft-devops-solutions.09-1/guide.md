# Lab: Deploy to an App Service staging slot, swap it, and roll out a feature flag

## Goal

Deploy `az401-app` to a staging slot from Azure Pipelines, swap it into production, and switch a feature on for about half of requests with Azure App Configuration.

## Where and cost

- Your Azure subscription (Azure portal and Cloud Shell) and `az401-lab` in Azure DevOps.
- About 40 minutes.
- **This lab costs money:** deployment slots need a Standard (S1) or higher App Service plan, billed by the hour while it exists (check the current App Service pricing page). Delete it at the end. The App Configuration Free tier costs nothing.

## Before you start

Continue with `az401-app`, the pipeline from the earlier labs and the resource group `rg-az401-labs`.

## Create the web app and slot

1. In the Azure portal, select **Create a resource > Web App** and set:
   - **Resource group:** `rg-az401-labs`
   - **Name:** `az401-web-<your initials>` (must be unique)
   - **Publish:** **Code**; **Runtime stack:** **Node 22 LTS** (or the newest Node LTS the list offers); **Operating System:** **Linux**
   - **Pricing plan:** create a new plan, **Standard S1**
2. Select **Review + create > Create**.
3. Open the web app, go to **Deployment > Deployment slots > + Add slot**, name it `staging`, clone settings from the production slot, and select **Add**.

## Create the App Configuration store and flag

1. Select **Create a resource > App Configuration**: resource group `rg-az401-labs`, name `az401-config-<your initials>`, **Pricing tier: Free**. Create it.
2. Open the store, go to **Operations > Feature manager > Create**:
   - **Feature flag name:** `Beta`, **Enable feature flag:** selected
   - Select **Use feature filter** and add a **Custom** filter named `Microsoft.Percentage` with a parameter `Value` set to `50`
3. Select **Apply**.
4. On the web app's **staging** slot, open **Settings > Identity**, turn **System assigned** to **On** and save. Do the same on the production slot.
5. In the App Configuration store, open **Access control (IAM) > Add role assignment**, choose **App Configuration Data Reader** and add both managed identities.
6. On both slots, open **Settings > Environment variables** and add `APPCONFIG_ENDPOINT` with the store's endpoint (from its **Overview**, for example `https://az401-config-ab.azconfig.io`).

Leave **Deployment slot setting** unticked: both slots use the same store, so the value can move with a swap. A setting that must stay with one slot, such as a production database connection string, is marked as a deployment slot setting so a swap doesn't carry it across.

A new role assignment can take a few minutes to take effect. If the app later fails to start with a 403 error from App Configuration, wait and restart the slot.

## Add code that reads the flag

1. In `az401-app`, add the dependencies and a start script to `package.json`:

   ```json
   "scripts": { "start": "node index.js" },
   "dependencies": {
     "@azure/app-configuration-provider": "^2.0.0",
     "@azure/identity": "^4.0.0",
     "@microsoft/feature-management": "^2.0.0",
     "express": "^4.19.0"
   }
   ```

   Merge these keys into your existing `package.json`, keeping its other scripts.
2. Add `index.js`:

   ```javascript
   const express = require('express');
   const { DefaultAzureCredential } = require('@azure/identity');
   const { load } = require('@azure/app-configuration-provider');
   const { FeatureManager, ConfigurationMapFeatureFlagProvider } = require('@microsoft/feature-management');

   // The JavaScript library has no built-in percentage filter, so register one for the Microsoft.Percentage name.
   class PercentageFilter {
     name = 'Microsoft.Percentage';
     evaluate(context) {
       return Math.random() * 100 < Number(context.parameters.Value);
     }
   }

   async function main() {
     const settings = await load(process.env.APPCONFIG_ENDPOINT, new DefaultAzureCredential(), {
       featureFlagOptions: { enabled: true, refresh: { enabled: true, refreshIntervalInMs: 10000 } }
     });
     const features = new FeatureManager(new ConfigurationMapFeatureFlagProvider(settings), {
       customFilters: [new PercentageFilter()]
     });
     const app = express();
     app.get('/', async (req, res) => {
       await settings.refresh();
       const beta = await features.isEnabled('Beta');
       res.send(`Version ${process.env.APP_VERSION || '1'}: ${beta ? 'Beta checkout' : 'Classic checkout'}`);
     });
     app.listen(process.env.PORT || 8080);
   }
   main();
   ```

## Create the service connection and deploy to staging

1. In `az401-lab`, go to **Project settings > Service connections > New service connection > Azure Resource Manager**.
2. Set **Identity type** to **App registration (automatic)** and **Credential** to **Workload identity federation**, scope **Subscription**, pick your subscription and the resource group `rg-az401-labs`. Name it `az401-azure` and save.
3. Replace the **Deploy** stage in `azure-pipelines.yml`:

   ```yaml
     - stage: Deploy
       dependsOn: Test
       jobs:
         - deployment: DeployStaging
           environment: staging
           strategy:
             runOnce:
               deploy:
                 steps:
                   - checkout: self
                   - task: npmAuthenticate@0
                     inputs:
                       workingFile: .npmrc
                   - script: npm install --omit=dev
                     displayName: 'Install production dependencies'
                   - task: AzureWebApp@1
                     inputs:
                       azureSubscription: az401-azure
                       appType: webAppLinux
                       appName: az401-web-<your initials>
                       deployToSlotOrASE: true
                       resourceGroupName: rg-az401-labs
                       slotName: staging
                       package: $(System.DefaultWorkingDirectory)
   ```

   Replace `<your initials>` with your value. The `npmAuthenticate@0` step is needed because the `.npmrc` from the packages lab sends `npm install` through `az401-feed`.
4. Run the pipeline, approve **Deploy**, and select **Permit** if asked to allow the service connection.
5. Browse `https://az401-web-<your initials>-staging.azurewebsites.net` (the slot's URL is on its **Overview**). Refresh several times: you see **Beta checkout** and **Classic checkout** in roughly equal numbers.

## Swap into production

1. On the web app, open **Deployment slots** and select **Swap**. Source **staging**, target **production**. Select **Swap**.
2. Browse the production URL `https://az401-web-<your initials>.azurewebsites.net`. It now serves the version you deployed to staging.

CLI fallback in Cloud Shell:

```bash
az webapp deployment slot swap --resource-group rg-az401-labs --name az401-web-<your initials> --slot staging --target-slot production
```

## Toggle the flag

1. In **Feature manager**, turn **Beta** off. Within about 10 seconds, every refresh shows **Classic checkout**.
2. Turn it on again: about half of the responses show **Beta checkout**.

## Check your work

- Production serves the version you deployed to staging after the swap.
- The `Beta` flag changes behaviour for about half of requests, and turning it off changes it for all.

## Clean up

Delete the web app, its App Service plan and the App Configuration store (select each in `rg-az401-labs` and choose **Delete**). The S1 plan is billed until you delete it. Keep the resource group and the `az401-azure` service connection.
