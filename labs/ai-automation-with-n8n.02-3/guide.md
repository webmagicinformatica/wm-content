# Lab: Publish the request desk and read its executions

**Goal:** Put `Request desk` into production. You publish the workflow, open the form at its production URL the way a customer would, submit one request of each topic, and then use the Executions list to check which Switch output each request took. Finally you name this version `v1 routing`, so you can find it again.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. It takes about 10 minutes and costs nothing. No API key or credential is needed.

## Before you start

- Continue in the `Request desk` workflow from the routing lab: `Form`, `Clean fields`, `Long enough` and `Route by topic`, with no pinned data.
- On a self-hosted n8n, the production URL starts with `http://localhost:5678`, so it works only in a browser on your own computer. That is enough for this lab.

## Step 1: Publish the workflow

1. Select **Publish** in the canvas header (or press **Shift+P**).
2. If the publish dialog shows a version name field (it starts as a random ID), replace it with `v1 routing`. Then select **Publish**.
3. Wait until the button shows the workflow as published. If n8n reports that a trigger failed to start, read the message, fix the node it names, and publish again.

The form trigger is now on. Your edits from now on go into a new draft and do not change this published version until you publish again.

## Step 2: Copy the production form URL

1. Open the `Form` node.
2. At the top of the node, switch from **Test URL** to **Production URL** and copy it.
3. Compare it with the test URL: the two addresses are different. Only the production URL works without you in the editor.

## Step 3: Submit three requests as a customer

1. Open a private (incognito) browser window, so you see the form as a customer does, and paste the production URL.
2. Submit three requests, one at a time. Make every message at least 10 characters long, so all three pass the If node:

| Name | Email | Topic | Message |
|---|---|---|---|
| `Asha Rao` | `asha@example.com` | Billing | `Please send a copy of my last invoice.` |
| `Ben Okafor` | `ben@example.com` | Technical | `The export button does nothing when I click it.` |
| `Chen Li` | `chen@example.com` | Other | `Do you offer training for new team members?` |

After each submission the form shows a confirmation. Nothing appears on the canvas: production runs are recorded in the Executions list instead.

## Step 4: Read the executions

1. Back in the editor, open the **Executions** tab of `Request desk`.
2. You see three new executions, each with a status of success, a start time and a duration.
3. Open the oldest of the three (Asha's). The canvas shows the workflow as it ran.
4. Open `Route by topic` in that execution and look at its output: the item is on the **Billing** output.
5. Open the other two executions and check that Ben's item is on **Technical** and Chen's is on **Other**.

If an execution shows an error, open it, select the node marked with the error and read its input. On n8n Cloud, or a self-hosted n8n with the free registered Community licence, **Debug in editor** loads that run's data into the editor so you can fix the workflow and test with the same data.

## Step 5: Name the version in the version history

1. Select the **history** icon in the header to open the version history. The published version is marked.
2. If it is not already named `v1 routing`, open its **Options** menu, choose **Name version**, enter `v1 routing` and select **Save**.

**Name version** depends on your plan: n8n Cloud Pro and Enterprise (the Cloud trial includes Pro features), or a self-hosted Business or Enterprise licence. On the free self-hosted Community Edition, **Name version** isn't offered, and the history keeps only the last 24 hours of versions. Note the date and time of the published version, or download it from the history as a backup.

## Check your work

You are done when:

- The Executions list shows three production runs of `Request desk`.
- Each opened run shows the item on the expected Switch output: Billing, Technical and Other.

## Clean up

Leave the workflow published if you like; you can unpublish it at any time from the menu next to the **Publish** button (or **Ctrl+U**, **Cmd+U** on a Mac). Keep `Request desk` for the next section. On Docker, stop the container with **Ctrl+C** when you finish; while n8n is stopped, the form is offline, and it works again when you start the container.
