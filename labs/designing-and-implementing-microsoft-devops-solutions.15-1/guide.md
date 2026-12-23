# Lab: Ask in plain language, read the KQL, and review a cloud agent session log

## Goal

Turn a plain-language question into a KQL query, check and improve the query, and see how GitHub records what Copilot cloud agent did.

## Where and cost

- Your Azure subscription (Azure portal) and your GitHub account, in the browser.
- About 25 minutes. Querying a small workspace costs nothing extra.
- Azure SRE Agent isn't deployed here, because it bills for every hour it exists; the lessons walk through it instead.

## Before you start

Use the Application Insights resource `az401-ai` and its workspace from the previous lab. If its app no longer gets traffic, run the traffic loop from that lab again so there is recent data.

## Ask in plain language

1. Open `az401-ai` and select **Monitoring > Logs**. Close the query gallery.
2. Use the natural-language option offered in the Logs page (for example the **Copilot** button or the **Azure Copilot** pane in the portal header) and ask:

   `Show failed requests in the last hour by operation name`

3. Copilot proposes a query similar to:

   ```kusto
   requests
   | where timestamp > ago(1h)
   | where success == false
   | summarize failedCount = count() by operation_Name
   ```

   If the option isn't available in your tenant or region, type this query yourself.

## Read and improve the query

1. Before you run it, check:
   - **Table:** `requests` holds incoming requests (a workspace query would use `AppRequests` with `TimeGenerated` instead).
   - **Filter:** `success == false` keeps only failures.
   - **Time range:** `ago(1h)` matches the question.
2. Run it. `GET /fail` appears with its count.
3. Edit it to show failures over time in five-minute buckets:

   ```kusto
   requests
   | where timestamp > ago(1h)
   | where success == false
   | summarize failedCount = count() by bin(timestamp, 5m), operation_Name
   | render timechart
   ```

4. Run it again: a chart shows failures per five minutes. Select **Save > Save as query**, name it `Failed requests by operation`.

## Review an agent session log

If your Copilot plan includes Copilot cloud agent:

1. In `az401-app`, create an issue: title `Add a CONTRIBUTING.md`, body `Add a short CONTRIBUTING.md that explains how to run tests and open a pull request.`
2. In the issue's **Assignees**, select **Copilot**. Copilot reacts and, after a short while, opens a draft pull request from a `copilot/` branch.
3. On the pull request, select **View session**. Read the log and write down three steps it took, for example: it read `package.json`, it ran `npm test`, and it created `CONTRIBUTING.md`.
4. If the pull request needs workflow runs, select **Approve and run workflows** only after you've checked the changes.

If your plan doesn't include Copilot cloud agent:

1. If you are an organization owner, open the organization's **Settings > Archive > Logs > Audit log** and filter with `actor:Copilot`. On a personal account, open **Settings > Security log** instead.
2. Note which events are recorded (for example, Copilot sessions or pull request actions) and the details each event lists. An empty result is also a valid finding.

## Check your work

- You have a working KQL query that you edited from a natural-language start.
- You have a list of three agent steps, or notes on the Copilot audit events you found.

## Clean up

Close or merge the agent's pull request. Then finish the clean-up from the previous lab: delete the web app, its plan, the availability test, the alert rule, `az401-ai` and its workspace if you created it for these labs.
