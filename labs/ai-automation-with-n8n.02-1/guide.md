# Lab: Collect requests with an n8n form

**Goal:** Start the `Request desk` workflow, the main project you build on across the labs. You create an n8n form called "Contact the team" that collects a name, an email, a topic and a message. You submit two test requests, read them as items, and pin one so later nodes can be built without submitting the form again.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. It takes about 12 minutes and costs nothing. No API key or credential is needed.

## Before you start

- Continue in the same n8n you started in the first lab. On Docker, start the container again with the same `docker run` command; your `Hello n8n` workflow is still there because of the volume.
- Use test values only, such as `asha@example.com`. Don't type real customer details into a form you are testing.

## Step 1: Create the workflow and the form trigger

1. On the **Overview** page, select **Create workflow**.
2. Select the workflow name at the top left (it starts as "My workflow") and rename it to `Request desk`.
3. Select **Add first step** (the plus in the middle of the canvas), search for `form` and choose **n8n Form**, then the trigger **On form submission**.
4. In the node's parameters, set:
   - **Form Title:** `Contact the team`
   - **Form Description:** `Tell us what you need and we'll get back to you.`
5. Leave **Authentication** at **None** and **Respond When** at **Form Is Submitted**.

## Step 2: Add the four fields

Under **Form Elements**, add one element for each field below. For every field, fill in **Label** (what people see) and **Custom Field Name** (the key used in the data). Older n8n versions call these **Field Label** and **Field Name**. If your version has no separate name box, the label is used as the key.

| Label | Custom Field Name | Element Type | Required Field |
|---|---|---|---|
| Name | `name` | Text Input | on |
| Email | `email` | Email | on |
| Topic | `topic` | Dropdown | off |
| Message | `message` | Textarea | on |

For **Topic**, select **Add Field Option** three times and enter `Billing`, `Technical` and `Other`. A dropdown lets a person pick one topic.

## Step 3: Rename the node

Close the node. Right-click the form trigger on the canvas, choose **Rename** (or select it and press **F2**), and name it `Form`. Later labs read the original answers with expressions such as `{{ $('Form').item.json.name }}`, and the name must match exactly.

## Step 4: Submit two test requests

1. Open the `Form` node and select **Execute step**. n8n registers the form's **test URL** and waits for a submission. The test URL is shown in the node under **Test URL**; open it in a new browser tab.
2. Submit the first request:
   - Name: `Asha Rao`
   - Email: `asha@example.com`
   - Topic: `Billing`
   - Message: `I was charged twice for my December invoice.`
3. Go back to the n8n tab. The output panel now shows one item.
4. Select **Execute step** again and submit a second request in the form tab:
   - Name: `Ben Okafor`
   - Email: `ben@example.com`
   - Topic: `Technical`
   - Message: `The login page shows an error after I reset my password.`

Each test submission starts one run, and the output shows the latest one. Each submission is always **one item**.

## Step 5: Read the item in three views

In the `Form` node's output panel, switch between the views:

- **Table:** one row with columns `name`, `email`, `topic` and `message`, plus `submittedAt`, the time of submission, added by n8n.
- **JSON:** the same values as field names and values in curly brackets.
- **Schema:** the field names and their types.

Check that the keys are in lower case, exactly as you typed them in **Custom Field Name**. If you see `Name` with a capital letter instead, open the node and fix the Custom Field Name.

## Step 6: Pin the output

1. In the output panel, select the **Pin data** icon.
2. A banner says the data is pinned.

From now on, when you test later nodes, n8n reuses this item instead of waiting for a new form submission. The pinned data is only for building; real submissions after publishing always use real data.

## Check your work

You are done when:

- The `Form` node shows a pinned item with `name`, `email`, `topic` and `message` from your test submission.
- The workflow is named `Request desk`, and the trigger node is named `Form`.

## Clean up

Nothing to delete. Keep the `Request desk` workflow, with its pinned data: the next labs add to it. On Docker, you can stop the container with **Ctrl+C** when you finish; the volume keeps your work.
