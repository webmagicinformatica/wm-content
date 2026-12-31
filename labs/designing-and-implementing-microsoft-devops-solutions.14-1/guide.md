# Lab: Instrument the app with Application Insights and query it with KQL

## Goal

Send telemetry from a small web app to Application Insights, explore it in the portal, query it with KQL, and add an availability test with an alert.

## Where and cost

- Your Azure subscription: the Azure portal and Azure Cloud Shell (Bash).
- About 30 minutes. A small lab stays within the free data allowance, and the web app uses the Free (F1) tier. **The standard availability test is billed per test run** (check the current Azure Monitor pricing page); a few hours at a 5-minute frequency costs very little, but delete it at the end. If `NODE:22-lts` isn't offered, run `az webapp list-runtimes --os linux` and pick the newest Node LTS.

## Before you start

Use the resource group `rg-az401-labs`. If you still have the web app from the deployment slots lab you can delete it now; this lab creates its own small app.

## Create Application Insights

1. In the portal, select **Create a resource > Application Insights**:
   - **Resource group:** `rg-az401-labs`
   - **Name:** `az401-ai`
   - **Region:** near you
   - **Log Analytics workspace:** a new or existing one (all Application Insights resources are workspace-based)
2. Select **Review + create > Create**. On the **Overview**, copy the **Connection String**.

## Create and deploy a small app

1. Open Cloud Shell (Bash) and create the app:

   ```bash
   mkdir monitor-demo && cd monitor-demo
   npm init -y
   npm install express @azure/monitor-opentelemetry
   ```

2. Create `index.js`:

   ```javascript
   const { useAzureMonitor } = require('@azure/monitor-opentelemetry');
   useAzureMonitor(); // reads APPLICATIONINSIGHTS_CONNECTION_STRING
   const express = require('express');
   const https = require('https');

   const app = express();
   app.get('/', (req, res) => res.send('ok'));
   app.get('/slow', (req, res) => setTimeout(() => res.send('slow ok'), 1500));
   app.get('/fail', (req, res) => res.status(500).send('failed on purpose'));
   app.get('/call', (req, res) => {
     https.get('https://example.com', r => { r.resume(); res.send(`example.com said ${r.statusCode}`); })
          .on('error', () => res.status(502).send('dependency failed'));
   });
   app.listen(process.env.PORT || 8080);
   ```

3. Add a start script and deploy (pick a unique name):

   ```bash
   npm pkg set scripts.start="node index.js"
   az webapp up --name az401-mon-<your initials> --resource-group rg-az401-labs --runtime "NODE:22-lts" --sku F1
   ```

4. Add the connection string as an app setting:

   ```bash
   az webapp config appsettings set --name az401-mon-<your initials> --resource-group rg-az401-labs \
     --settings APPLICATIONINSIGHTS_CONNECTION_STRING="<paste the connection string>"
   ```

## Generate traffic and explore

1. Send some requests:

   ```bash
   URL=https://az401-mon-<your initials>.azurewebsites.net
   for i in $(seq 1 30); do curl -s $URL/ > /dev/null; curl -s $URL/slow > /dev/null; curl -s $URL/call > /dev/null; done
   for i in $(seq 1 10); do curl -s $URL/fail > /dev/null; done
   ```

2. Wait two or three minutes, then open `az401-ai` in the portal:
   - **Investigate > Application map**: the app and a dependency on `example.com`.
   - **Investigate > Failures**: the `GET /fail` operation with HTTP 500 results.
   - **Investigate > Performance**: `GET /slow` has the longest duration. Select it, then a sample, to open an **end-to-end transaction** view.

## Query with KQL

Open **Monitoring > Logs**, close the query gallery, and run each query:

```kusto
requests
| where timestamp > ago(1h)
| summarize count() by resultCode
```

```kusto
requests
| where timestamp > ago(1h)
| summarize p95 = percentile(duration, 95) by bin(timestamp, 5m)
| render timechart
```

```kusto
dependencies
| where timestamp > ago(1h)
| summarize avgDuration = avg(duration), calls = count() by target
| order by avgDuration desc
| take 5
```

The first shows counts for 200 and 500, the second draws a chart, and the third lists `example.com`.

## Add an availability test and alert

1. In `az401-ai`, open **Investigate > Availability > + Add Standard test**:
   - **Test name:** `home-page`
   - **URL:** your app's home page
   - **Test frequency:** 5 minutes; keep the default test locations
   - **Alerts:** **Enabled**
2. Select **Create**. After a few minutes, the test shows green results from each location.
3. Open **Monitoring > Alerts > Alert rules**, select the rule for `home-page`, then **Edit > Actions > Create action group**. Name it `ag-az401`, add an **Email** notification with your address, and save the rule.

## Check your work

- Your three queries return results.
- The availability test shows green locations.
- The alert rule exists and uses your email action group.

## Clean up

The next lab queries this data, so keep `az401-ai` and its Log Analytics workspace until you finish it. Then delete the web app, its App Service plan, the availability test, the alert rule and action group, `az401-ai`, and the workspace if you created it just for these labs. Keep the resource group.
