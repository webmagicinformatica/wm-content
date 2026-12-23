# Lab: Review Azure Advisor, create a Service Health alert and query the activity log

## Goal

Use three monitoring tools on your own subscription: read your Azure Advisor score and a recommendation, create a Service Health alert that emails you about Azure issues in your region, look at Resource Health, and use the activity log to find who created or deleted what in earlier labs.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing. Advisor, Service Health, Resource Health and the activity log are free, and an activity log alert with an email action costs nothing.

## Before you start

You need `rg-az900-labs` (it may now be empty, which is fine) and your region. Make sure the `no-delete` lock and the Allowed locations policy from the governance lab were removed.

## Read Azure Advisor

1. In the search bar, type `Advisor` and open **Advisor**.
2. On **Overview** (or **Advisor score**), note your **Advisor score**: how well you follow best practices, overall and for each category. In a new or nearly empty subscription the score may be missing or have few recommendations; that is normal.
3. Look at the five categories: **Reliability**, **Security**, **Performance**, **Cost** and **Operational excellence**.
4. Open **Recommendations** and pick any one. Note its category, its impact and the resource it applies to. Each recommendation can be acted on, postponed or dismissed; leave it as it is for now. Security recommendations come from Microsoft Defender for Cloud.

## Create a Service Health alert

5. In the search bar, type `Service Health` and open it. Select **Health alerts** in the left menu, then **+ Create service health alert**.
6. On the **Condition** tab:
   - **Subscription:** your subscription
   - **Services:** **Select all** (or leave all selected)
   - **Regions:** `<your-region>` and **Global**
   - **Event types:** keep all selected (**Service issue**, **Planned maintenance**, **Health advisories** and **Security advisory**)
7. Select **Next: Actions**, then **+ Create action group**. On the action group's **Basics** tab:
   - **Resource group:** `rg-az900-labs`
   - **Region:** **Global**
   - **Action group name:** `ag-az900`
   - **Display name:** `ag-az900`
8. On the **Notifications** tab, set **Notification type** to **Email/SMS message/Push/Voice**. In the pane that opens, tick **Email**, type your email address and select **OK**. **Name** the notification `email-me`.
9. Select **Review + create**, then **Create**. The new action group is selected for your alert. You receive an email saying you were added to the action group.
10. Select **Next: Details** and enter:
    - **Resource group:** `rg-az900-labs`
    - **Alert rule name:** `sh-az900`
    - **Enable alert rule upon creation:** ticked
11. Select **Review + create**, then **Create**.
12. Open **Monitor > Alerts > Alert rules** (or **Service Health > Health alerts**). `sh-az900` is listed with status **Enabled**.

## Look at Resource Health

13. In **Service Health**, select **Resource health**. Choose your subscription and a **Resource type** that you have, for example **Storage account** or **Virtual machine** if you kept one.
14. Each resource shows a health state such as **Available**. Select one to see its health history. If you deleted everything in earlier labs, the list is empty: note that, because Resource Health reports only on resources you have.

## Query the activity log

15. In the search bar, type `Monitor`, open **Monitor** and select **Activity log**.
16. Set **Timespan** to a range that covers your earlier labs (for example **Last week**, or a custom range; the activity log keeps 90 days).
17. Select **Add filter > Resource group** and choose `rg-az900-labs`. Select **Apply** if asked.
18. Read the list. Each row shows an **Operation name** (for example **Create or Update Virtual Machine**, **Delete Storage Account** or **Create role assignment**), a **Status**, a **Time** and **Event initiated by**, which is the account that did it.
19. Select one event and open **Summary** or **JSON** to see the details of that operation.

CLI fallback (Azure Cloud Shell, Bash): the last week of operations on the group:

```bash
az monitor activity-log list --resource-group rg-az900-labs --offset 7d \
  --query "[].{time:eventTimestamp, operation:operationName.localizedValue, status:status.localizedValue, caller:caller}" \
  --output table
```

## Check your work

- The Service Health alert `sh-az900` is listed and **Enabled**.
- You found at least one earlier operation in the activity log, with who did it.

## Clean up

The alert rule and the action group cost nothing, so you can keep them. To remove them, open **Monitor > Alerts > Alert rules**, tick `sh-az900` and select **Delete**; then open **Monitor > Alerts > Action groups**, tick `ag-az900` and select **Delete**.

If you are done with the course, delete everything else as well:

1. Open **Resource groups > rg-az900-labs > Delete resource group**, type the name and select **Delete**.
2. Open **Cost Management > Budgets**, select `budget-az900` and select **Delete budget**.
