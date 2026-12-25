# Lab: Send the activity log to Azure Monitor Logs and query it with KQL

## Goal

Use Azure Monitor beyond the portal's quick views: create a Log Analytics workspace, send your subscription's activity log to it, make a few changes, query them with the Kusto Query Language (KQL), chart the result and pin it to a dashboard.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal.
- **Time:** about 30 minutes, including about 10 minutes of waiting for data.
- **Cost:** a workspace bills by the data it ingests and keeps, but activity log data has no ingestion charge and is kept free for up to 90 days. Delete the diagnostic setting and the workspace at the end.

## Before you start

You need `rg-az900-labs` and your region. You queried the activity log in the portal in the previous monitoring lab; this lab stores it where you can query it with KQL. Watch the lessons on Azure Monitor and Log Analytics in this section.

## Create a Log Analytics workspace

1. Search for `Log Analytics workspaces` > **+ Create**. Enter **Resource group:** `rg-az900-labs`, **Name:** `law-az900`, **Region:** `<your-region>`. Select **Review + Create** > **Create**.

## Send the activity log to it

2. Search for `Monitor` and open **Azure Monitor**. Select **Activity log** > **Export Activity Logs** (or **Diagnostic settings** on the toolbar).
3. Make sure your subscription is selected and select **+ Add diagnostic setting**.
4. Enter **Diagnostic setting name:** `to-law-az900`. Tick the categories **Administrative**, **Policy** and **ServiceHealth**. Under **Destination details**, tick **Send to Log Analytics workspace** and choose `law-az900`. Select **Save**.

## Make some changes to log

5. Open **Resource groups** > `rg-az900-labs` > **Tags**, add a tag `lab` with value `monitor` and select **Apply**.
6. Create an empty resource group named `rg-az900-temp` (**Resource groups > + Create**, any region), then delete it (**Delete resource group**, type the name).
7. Wait 10 to 20 minutes: activity log records take 3 to 20 minutes to reach the workspace.

## Query with KQL

8. Open `law-az900` > **Logs**. Close the queries gallery if it opens, and switch the editor to **KQL mode** if it's in simple mode.
9. Run:

   ```kusto
   AzureActivity
   | where TimeGenerated > ago(1h)
   | project TimeGenerated, OperationNameValue, ActivityStatusValue, ResourceGroup, Caller
   | order by TimeGenerated desc
   ```

   Expected: rows for your tag change (`MICROSOFT.RESOURCES/TAGS/WRITE`) and the resource group create and delete (`MICROSOFT.RESOURCES/SUBSCRIPTIONS/RESOURCEGROUPS/WRITE` and `/DELETE`), with your account as `Caller` and statuses such as `Start` and `Success`. Letter case can vary (for example `Microsoft.Resources/...`).
10. Count operations and chart them:

    ```kusto
    AzureActivity
    | where TimeGenerated > ago(1h)
    | summarize Operations = count() by OperationNameValue
    | render barchart
    ```

11. Select **Pin to** (or **...** > **Pin to dashboard**) and pin the chart to a new or existing dashboard. Open **Dashboard** from the portal menu to see it.

## Where Azure Monitor fits

12. Write one line each: **metrics** (numbers over time, kept 93 days, used for fast alerts), **logs** (records you query with KQL in a workspace), **alerts** (act when a metric or log condition is met), and **Application Insights** (monitoring for your own web apps: requests, failures, response times and dependencies).

## Check your work

- The KQL query lists your tag change and the resource group create and delete.
- The bar chart is pinned to a dashboard.

## Clean up

13. In **Azure Monitor > Activity log > Export Activity Logs**, open `to-law-az900` and select **Delete**. Do this first: otherwise the subscription keeps sending records to the workspace.
14. Open `law-az900` and select **Delete**, then confirm. If the portal offers **Delete the workspace permanently**, tick it so the name can be reused at once. Remove the `lab` tag from `rg-az900-labs` if you like, and delete the dashboard tile (or the whole dashboard, if you created a new one). Keep `rg-az900-labs`.

## Troubleshooting

- **`AzureActivity` returns no rows:** wait another 10 minutes and check the diagnostic setting sends to `law-az900`. Only changes made after you created the setting are sent.
- **The table name isn't recognised:** no activity data has arrived yet; the table appears with the first record.
- **You can't add a diagnostic setting:** you need Owner or Contributor (or Monitoring Contributor) on the subscription.
