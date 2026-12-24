# Lab: Send Azure Boards and GitHub events to a Logic App with service hooks and webhooks, and get notified when a build fails

## Goal

Wire up the feedback loop: an Azure DevOps service hook and a GitHub webhook both post events to one HTTP endpoint (a Logic App), and an Azure DevOps notification subscription emails you when a pipeline run fails.

## Where and cost

- Your Azure DevOps project `az401-lab`, your GitHub repository `az401-app` and the Azure portal, in the browser.
- About 30 minutes.
- A Consumption Logic App is billed per action run. The few dozen runs in this lab cost far less than a US cent. Delete it at the end.

## Before you start

- Lab 01-1 is done: `az401-lab`, `az401-app` and the resource group `rg-az401-labs` exist.
- Watch the lessons on feedback cycles and on service hooks, webhooks and Teams apps in this section.
- You are a Project Administrator in `az401-lab` (the project's creator is) and an admin of `az401-app`.

## Step 1: Create an HTTP endpoint with a Logic App

1. In the Azure portal, search for **Logic apps** and select **+ Add**.
2. Choose **Consumption** (multi-tenant) and select **Select**.
3. Fill in:
   - **Resource group:** `rg-az401-labs`
   - **Logic App name:** `az401-hooks-<your initials>`
   - **Region:** the region of your resource group
4. Select **Review + create**, then **Create**, then **Go to resource**.
5. Open **Development Tools > Logic app designer**. Select **Add a trigger**, search for **Request** and choose **When an HTTP request is received**. Leave the schema empty.
6. Select **+** under the trigger > **Add an action**, search for **Response** and add it. Keep **Status Code** `200`.
7. Select **Save**. Open the trigger again and copy the **HTTP URL**.

The URL contains a signature (`sig=`) that works like a password: anyone with it can call the workflow. Don't paste it into issues, commits or chat.

## Step 2: Add a service hook in Azure DevOps

1. In `az401-lab`, open **Project settings > Service hooks** and select **Create subscription** (or **+**).
2. Choose **Web Hooks** and select **Next**.
3. **Trigger on this type of event:** **Work item updated**. Leave the filters at **[Any]** and select **Next**.
4. **URL:** paste the Logic App URL. Leave **Resource details to send** at **All**. Select **Test**.
5. The test dialog shows a **Succeeded** status with a `200` response. Close it and select **Finish**.
6. Open any User Story from lab 02-1 and change its **State** or add a comment, then **Save**.

## Step 3: Add a webhook in GitHub

1. In `az401-app`, open **Settings > Webhooks > Add webhook**.
2. Fill in:
   - **Payload URL:** the Logic App URL
   - **Content type:** `application/json`
   - **Which events would you like to trigger this webhook?** **Let me select individual events**, then tick **Issues** and untick **Pushes**
3. Select **Add webhook**. GitHub sends a `ping` event straight away.
4. Open a new issue in `az401-app` titled `Test webhook`.
5. Back in **Settings > Webhooks**, open the webhook and its **Recent Deliveries** tab: the `ping` and `issues` deliveries show a green tick and response `200`.

## Step 4: Read what arrived

1. In the Logic App, open **Overview > Run history**. You see one run per event (the service hook test, the work item update, the ping and the issue).
2. Open the work item run, select the trigger and **Show raw outputs**. In the body, find `"eventType": "workitem.updated"` and the changed fields under `resource.fields`.
3. Open the issue run and find `"action": "opened"` and the issue title.

This is the pattern behind most integrations: the sender posts JSON to a URL you control, and the receiver decides what to do (post to a chat channel, create a ticket, start a pipeline).

## Step 5: Get an email when a pipeline run fails

1. In `az401-lab`, open **Project settings > Notifications** and select **New subscription**.
2. Choose **Build** > **A build fails** and select **Next**.
3. **Deliver to:** the team's members (or **Custom email address** with your own address). Leave the filter at the default and select **Finish**.
4. You test this subscription in lab 14-2, which makes a pipeline run fail on purpose.

## Check your work

- **Project settings > Service hooks** lists a Web Hooks subscription for **Work item updated** with recent successful deliveries.
- The GitHub webhook's **Recent Deliveries** shows `ping` and `issues` with response `200`.
- The Logic App's run history shows a run for each event, and the work item run's body contains `workitem.updated`.
- **Project settings > Notifications** lists your **A build fails** subscription.

## Clean up

1. In Azure DevOps, delete the service hook subscription (**Project settings > Service hooks**, select it, **Delete**). Keep the notification subscription for lab 14-2.
2. In GitHub, delete the webhook (**Settings > Webhooks > Delete**) and close the `Test webhook` issue.
3. In the Azure portal, delete the Logic App `az401-hooks-<your initials>`. Keep the resource group.

## Troubleshooting

- **The service hook test fails with 401 or 404:** the URL was copied without its query string. Copy the whole **HTTP URL** again, including `?api-version=...&sig=...`.
- **No run appears for the work item:** service hooks fire only for changes saved after the subscription was created. Save another change.
- **GitHub deliveries show a red cross:** open the delivery and read **Response**. A `400` usually means **Content type** was left at `application/x-www-form-urlencoded`; change it to `application/json` and select **Redeliver**.
- **You don't see Service hooks:** you need Project Administrator rights in `az401-lab`.
