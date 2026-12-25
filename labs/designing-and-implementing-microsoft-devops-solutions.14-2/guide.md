# Lab: Alert on failed pipeline runs, chart work in GitHub Projects insights, and stream Azure DevOps audit events to Log Analytics

## Goal

Make problems visible without anyone watching a screen: email on failed Azure Pipelines and GitHub Actions runs, a chart of work by status in GitHub Projects, and Azure DevOps audit events in a Log Analytics workspace with a log search alert on them.

## Where and cost

- Your Azure DevOps project `az401-lab`, your GitHub account and the Azure portal, in the browser.
- About 40 minutes.
- Pennies: the workspace ingests a few kilobytes of audit events (the first 5 GB a month are free). A log search alert rule is billed per month for each rule, prorated; it costs a few US cents for a day. Delete the rule at the end.

## Before you start

- Labs 02-1 (Boards and GitHub), 02-2 (the **A build fails** notification) and 06-1 (the `az401-app` pipeline) are done.
- Azure DevOps auditing works only for organizations connected to **Microsoft Entra ID**. Check **Organization settings > Microsoft Entra**: if it says the organization isn't connected, skip steps 4 and 5 and read them instead.
- Watch the lessons on monitoring Azure DevOps and GitHub in this section.

## Step 1: Make a pipeline run fail and get the email

1. In `az401-app`, on a branch, add this step at the end of the **Build** job in `azure-pipelines.yml`:

   ```yaml
             - script: exit 1
               displayName: Fail on purpose
               condition: eq(variables['forceFail'], 'true')
   ```

2. Merge it. Open **Pipelines > az401-app > Run pipeline > Variables > Add variable**: name `forceFail`, value `true`. Select **Create**, then **Run**.
3. The **Build** stage fails at **Fail on purpose**. Within a few minutes the **A build fails** subscription from lab 02-2 sends you an email with a link to the run.
4. A variable added this way is saved on the pipeline. Open **Run pipeline > Variables**, set `forceFail` to `false` (or delete it) and run again: the step is skipped and the run succeeds.

## Step 2: Get emailed when a GitHub Actions run fails

1. In GitHub, open your profile menu > **Settings > Notifications**.
2. Under **System > Actions**, choose **Email** and tick **Only notify for failed workflows**.
3. Break `ci.yml` on purpose: on a branch, change `npm test` to `npm test -- --doesnotexist`, push it and open a pull request (a draft is fine). The CI check fails and an email arrives. Close the pull request without merging and delete the branch.

## Step 3: Chart work in a GitHub project

1. Open your GitHub profile > **Projects > New project > Table**, name it `az401 work` and select **Create project**.
2. In the last row, type `#` and pick `az401-app`, then add three or four of its issues (create a few small issues first if you have none). Set their **Status** to **Todo**, **In Progress** and **Done**.
3. Select **Insights** (the chart icon at the top right), then **New chart**. Under **Configure**, set **Layout** to **Bar** and **X-axis** to **Status**, and **Group by** to **Labels** or **Assignees**. Save the changes.
4. The chart shows how much work sits in each status; this is GitHub's version of the flow-of-work widgets you used in Azure Boards in lab 02-1. Repository-level views are under the repository's **Insights** tab (**Pulse**, **Contributors**, **Traffic**).

## Step 4: Stream audit events to Log Analytics

1. In Azure DevOps, open **Organization settings > Policies** and turn **Log Audit Events** **On**. **Organization settings > Auditing** now appears.
2. In Cloud Shell, create a workspace and get the two IDs the stream needs:

   ```bash
   az monitor log-analytics workspace create --resource-group rg-az401-labs --workspace-name law-az401 --location centralindia
   az monitor log-analytics workspace show --resource-group rg-az401-labs --workspace-name law-az401 --query id -o tsv
   az account show --query tenantId -o tsv
   ```

   Use your resource group's region. The first `show` prints the workspace **resource ID** (`/subscriptions/.../workspaces/law-az401`).
3. In Azure DevOps, open **Organization settings > Auditing > Streams > New stream > Azure Monitor Logs**. Paste the workspace resource ID and the tenant ID, then **Sign in to Azure** and confirm. The stream shows as **Enabled**.
4. Make some auditable changes: change a branch policy on the Azure Repos `az401-app`, or add and remove a member of the `az401-release-managers` group from lab 11-2.

Events arrive in batches every half hour or less.

## Step 5: Query the events and alert on them

1. In the portal, open `law-az401` > **Logs** and run (switch the editor to **KQL mode** if it opens in simple mode):

   ```kusto
   AzureDevOpsAuditing
   | where TimeGenerated > ago(1d)
   | project TimeGenerated, OperationName, ActorDisplayName, Details
   | order by TimeGenerated desc
   ```

   You see one row per change, for example `Policy.PolicyConfigModified` or `Group.UpdateGroupMembership.Add`, with your name and a readable description.
2. Count by operation:

   ```kusto
   AzureDevOpsAuditing
   | where TimeGenerated > ago(1d)
   | summarize count() by OperationName
   | order by count_ desc
   ```

3. Create an alert when a branch policy changes. Run this query, then select **New alert rule**:

   ```kusto
   AzureDevOpsAuditing
   | where OperationName startswith "Policy."
   ```

   - **Measurement:** **Table rows**, aggregation **Count**, granularity **1 hour**
   - **Alert logic:** **Greater than** `0`, **Frequency of evaluation** `1 hour`
   - **Actions:** create an action group `ag-az401` with an **Email/SMS message/Push/Voice** notification to your email (or reuse lab 14-1's action group)
   - **Details:** name `Branch policy changed`, severity **2 - Warning**, resource group `rg-az401-labs`
   - Select **Review + create** > **Create**.
4. Change a branch policy again. After the next stream batch and evaluation (up to about an hour and a half), you get an alert email.

## Check your work

- You received a failed-run email from Azure DevOps and from GitHub.
- The `az401 work` project has a bar chart of items by status.
- If your organization is Entra-backed: `AzureDevOpsAuditing` returns your changes, and the `Branch policy changed` rule is listed under **Monitor > Alerts > Alert rules**.

## Clean up

1. Delete the alert rule (**Monitor > Alerts > Alert rules > Branch policy changed > Delete**) and the action group if you created it.
2. Delete the audit stream (**Organization settings > Auditing > Streams**, the stream's **...** > **Delete stream**). Keep **Log Audit Events** on if you like; the audit log itself is free and kept for 90 days.
3. Keep `law-az401` for lab 14-3, or delete it: `az monitor log-analytics workspace delete -g rg-az401-labs -n law-az401 --yes --force true`.
4. Remove the `forceFail` variable if you saved it on the pipeline, and leave the project in GitHub (free).

## Troubleshooting

- **No Auditing in Organization settings:** turn on **Log Audit Events** under **Policies**. If that policy isn't there either, the organization isn't connected to Microsoft Entra ID.
- **`AzureDevOpsAuditing` doesn't exist:** no events have arrived yet. Wait 30 minutes after making a change.
- **The stream won't save:** use the workspace's full resource ID, not its workspace (customer) ID, and sign in with an account that can read the workspace.
- **No GitHub email:** check **Settings > Notifications > Default notifications email**, and that **Actions** isn't set to **On GitHub** only.
