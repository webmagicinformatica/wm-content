# Lab: Onboard Microsoft Sentinel, connect Azure Activity and set table retention

**Goal:** turn on Microsoft Sentinel for a Log Analytics workspace, manage it from the Microsoft Defender portal, stream your subscription's activity log into it, and set how long a table keeps its data.

**Where and cost:** the Azure portal and the Microsoft Defender portal (security.microsoft.com), in your lab subscription. About 30 minutes, plus a wait of about 15 minutes for data. Sentinel and Log Analytics bill by the gigabyte ingested; Azure Activity data is free to ingest into Sentinel and the volume here is tiny. A new workspace may also be offered a free Sentinel trial. Check the current pricing page.

**Before you start:** `rg-sc500-labs` exists and `Microsoft.OperationalInsights` is registered. You are Owner of the subscription and Security Administrator (or Global Administrator) in the tenant, which you need to connect the workspace to the Defender portal. The Azure portal experience for Sentinel retires after 31 March 2027, so this lab works in the Defender portal wherever it can.

## Create the workspace and add Sentinel

1. In the [Azure portal](https://portal.azure.com), search for **Microsoft Sentinel** and select **+ Create**.
2. Select **+ Create a new workspace**: **Resource group:** `rg-sc500-labs`, **Name:** `law-sc500-sentinel`, **Region:** East US. Select **Review + Create > Create**.
3. When the workspace appears in the list, select it and choose **Add**. Sentinel is now enabled on the workspace.

## Connect the workspace to the Defender portal

4. Open the [Microsoft Defender portal](https://security.microsoft.com). If a banner offers to connect a workspace, select it. Otherwise go to **System > Settings > Microsoft Sentinel > Workspaces**, select **Connect a workspace**, choose `law-sc500-sentinel` and, if asked, make it the primary workspace. Select **Connect**.
5. After a few minutes, **Microsoft Sentinel** appears in the Defender portal's left menu. Owners who create a new Sentinel workspace are often connected automatically; if the workspace already shows as connected, skip the previous step.

## Install the Azure Activity solution

6. In the Defender portal, go to **Microsoft Sentinel > Content management > Content hub**.
7. Search for **Azure Activity**, select the solution and choose **Install**. The solution adds the data connector, analytics rule templates, workbooks and hunting queries for the activity log.

## Connect the Azure Activity data

8. Go to **Microsoft Sentinel > Configuration > Data connectors**, select **Azure Activity** and **Open connector page**.
9. Under **Configuration**, select **Launch Azure Policy Assignment wizard**. This opens the Azure portal on the built-in policy that creates a diagnostic setting for the subscription's activity log.
10. On **Basics**, set **Scope** to your lab subscription. On **Parameters**, set **Primary Log Analytics workspace** to `law-sc500-sentinel`. On **Remediation**, tick **Create a remediation task**, keep the system-assigned managed identity, and select **Review + create > Create**.

The remediation task creates the diagnostic setting for your existing subscription. The policy's managed identity makes the change, which is why the wizard creates one.

## Create some activity

11. Open Cloud Shell in Bash and add, then remove, a tag on the resource group with the Tags API, which records a `Microsoft.Resources/tags/write` operation in the activity log:

    ```bash
    RG_ID=$(az group show -n rg-sc500-labs --query id -o tsv)
    az tag update --resource-id $RG_ID --operation Merge --tags purpose=sc500-lab
    az tag update --resource-id $RG_ID --operation Delete --tags purpose=sc500-lab
    ```

## Query the data

12. Wait about 15 minutes. Then in the Defender portal go to **Investigation & response > Hunting > Advanced hunting** (or open **Logs** on the workspace in the Azure portal) and run:

    ```kusto
    AzureActivity
    | where OperationNameValue has "tags"
    | project TimeGenerated, Caller, OperationNameValue, ActivityStatusValue
    | take 10
    ```

    You see rows for your tag changes, with your account as the caller.

13. Back on the **Azure Activity** connector page, the status shows **Connected** with data received.

## Set table retention

14. In the Azure portal, open **Log Analytics workspaces > law-sc500-sentinel > Settings > Tables**.
15. Find **AzureActivity**, select the ellipsis (**...**) and choose **Manage table**.
16. Read the two settings:
    - **Interactive retention**: how long data stays in the analytics tier, where you can query it at full speed and use it in analytics rules.
    - **Total retention period**: the full time data is kept. Data older than the interactive period stays in low-cost long-term retention and can be reached with search jobs or by restoring it.
17. Set **Total retention period** to **180 days** and select **Save**.

## Check your work

- The Defender portal shows Microsoft Sentinel with `law-sc500-sentinel` connected.
- The **Azure Activity** connector shows **Connected**.
- The `AzureActivity` query returns your tag changes.
- The **AzureActivity** table shows a total retention of 180 days.

## Clean up

1. In the Azure portal, go to **Policy > Assignments**, find the Azure Activity diagnostic settings assignment on your subscription and delete it. Then open **Monitor > Activity log > Export Activity Logs** and delete the diagnostic setting it created. In the subscription's **Access control (IAM) > Role assignments**, remove the leftover assignment for the policy's managed identity (it now shows as an unknown identity).
2. Keep the workspace if you will do the Sentinel automation lab next. Otherwise, in the Defender portal disconnect it under **System > Settings > Microsoft Sentinel > Workspaces**, then delete it in the Azure portal; deleting the workspace removes Sentinel from it:

   ```bash
   az monitor log-analytics workspace delete -g rg-sc500-labs -n law-sc500-sentinel --yes --force true
   ```

3. The test tag was already removed in the activity step.
