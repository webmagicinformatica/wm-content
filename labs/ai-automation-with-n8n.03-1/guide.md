# Lab: Save every request to a data table

**Goal:** Give the request desk a memory. Every valid request from the form is saved as a row in an n8n data table called `requests`, with the status `new`, and a second small branch finds all the rows that are still new.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. About 12 minutes. Free: data tables are built into n8n and need no credential or outside account. On n8n Cloud, each test run counts as an execution on your trial.

## Before you start

- Continue in the `Request desk` workflow from the previous section: `Form` (the "Contact the team" form), `Clean fields`, `Long enough` and `Route by topic`.
- If the `Form` node still shows pinned data, open it and select **Unpin**, so that real test submissions come through.
- Keep a second browser tab free for the test form.

## Step 1: Create the data table

1. Go to the **Overview** page (or your project) and open the **Data tables** tab.
2. Use the button at the top right and choose **Create Data table**.
3. **Name:** `requests`. Choose **From scratch**.
4. Add these seven columns, each with the type **String**:
   - `name`
   - `email`
   - `topic`
   - `message`
   - `received_at`
   - `status`
   - `category`
5. Check the spelling carefully: later labs map fields to these exact names. The table is empty for now.

`received_at` is stored as text in ISO format, such as `2026-12-22T10:15:00.000+05:30`, exactly as the Edit Fields node builds it. `category` stays empty until AI triage fills it in a later lab.

## Step 2: Insert a row for every valid request

1. Open the `Request desk` workflow.
2. Hover over the **true** output of `Long enough` and select **+**. The true output already leads to `Route by topic`; a second connection from the same output is fine, because n8n sends the item down both.
3. Search for **Data table** and choose the row action **Insert row** (Resource **Row**, Operation **Insert**).
4. **Data table:** **From list**, then `requests`.
5. **Mapping Column Mode:** **Map Each Column Manually**. Map the columns from the input panel, dragging each field onto its column or typing the expression:

| Column | Value |
|---|---|
| name | `{{ $json.name }}` |
| email | `{{ $json.email }}` |
| topic | `{{ $json.topic }}` |
| message | `{{ $json.message }}` |
| received_at | `{{ $json.received_at }}` |
| status | `new` (a fixed value, not an expression) |

6. Leave `category` out of the mapping, or empty.
7. Rename the node `Save request` (select its title and type the new name).

## Step 3: Submit two test requests

1. Select **Execute workflow**. The form trigger starts listening.
2. Open the `Form` node, copy its **Test URL** and open it in your second tab.
3. Submit a request: Name `Asha Rao`, Email `asha@example.com`, Topic `Billing`, Message `I was charged twice for invoice 1042.`
4. Back in the editor, check that `Save request` shows a green tick and one output item.
5. Select **Execute workflow** again and submit a second request: Name `Ravi Kumar`, Email `ravi@example.com`, Topic `Technical`, Message `The checkout page shows an error after I enter my card.`
6. Open the **Data tables** tab and open `requests`. You should see two rows with status `new` and an empty `category`.

If a column is empty that should be filled, open `Save request`, check the expression preview for that column and fix the field name.

## Step 4: Find the rows that are still new

This is a small test branch on the same canvas. It doesn't touch the form.

1. On an empty part of the canvas, add a **Manual Trigger** (search for "Manual Trigger", or **Trigger manually**).
2. Connect a **Data table** node to it with the operation **Get row(s)** (Resource **Row**, Operation **Get**).
3. **Data table:** `requests`.
4. **Must Match:** **All Conditions**. Select **Add Condition**:
   - **Column:** `status`
   - **Condition:** **Equals**
   - **Value:** `new`
5. Turn on **Return All**.
6. Rename the node `Get new requests` and select **Execute step** on it.

The output panel shows two items, one for each saved request, with every column you mapped, plus a few columns that n8n adds itself, such as the row id.

## Optional: save production submissions too

Your edits are a draft. If `Request desk` is published, the production form still runs the old version, which doesn't save rows. To save real submissions as well, select **Publish** (Shift+P) and give the version a name such as `v2 data table`.

## Check your work

- The `requests` data table holds your two test requests, each with name, email, topic, message, received_at and status `new`.
- The `Get new requests` node returns those rows when you run it.

## Clean up

Keep the `requests` data table and the `Request desk` workflow, including the `Get new requests` branch. Later labs read and update these rows. If you want a clean start later, you can delete the test rows from the table view, but keep the table and its columns.
