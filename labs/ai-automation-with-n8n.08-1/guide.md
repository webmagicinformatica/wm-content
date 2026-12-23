# Lab: Ask a person to approve the AI reply before it is sent

**Goal:** Add a human approval step to the `Request desk` workflow. For each Billing request, a model drafts a short reply, you get a message with the request and the draft, and the workflow waits. Approve, and the request's row in the `requests` data table changes to `replied`. Decline, and it changes to `needs_human`. Nothing is sent to the customer: in this lab, "reply" only updates the row.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. About 15 minutes. It uses your chat model credential (a free-tier Gemini key is enough, within its rate limits) and the Gmail or Telegram credential from the notification lab. No other cost.

## Before you start

- Continue in `Request desk` from the triage lab: the form, the Information Extractor, the Text Classifier and the Data table insert into `requests` all work.
- Have your `Support policy` text from the policy lab open, so you can paste its refund and billing rules into a prompt.
- Use made-up names and emails in test requests, such as `asha@example.com`. Don't send real customer data to a free-tier model.

## Step 1: Draft a reply for Billing requests

1. Open `Request desk`. After the Data table node that inserts the row, add an **If** node. Rename it `Is billing`.
2. Condition: `{{ $json.category }}` (String) **is equal to** `Billing`.
3. On the **true** output, add a **Basic LLM Chain** and connect your chat model sub-node (a small, fast model).
4. Set the prompt to define below, and write:

```text
You write short, polite replies for a support team.
Write a reply of at most 80 words to this billing request.
Follow these rules and promise nothing they don't allow:
<paste the refund and billing rules from your Support policy here>

Customer name: {{ $json.name }}
Request: {{ $json.message }}
```

5. Rename the node `Draft reply`. Run it with a pinned Billing request and read the draft in the output.

## Step 2: Send the draft and wait for a decision

1. After `Draft reply`, add your notification node: **Gmail** or **Telegram**. Choose the **Message** resource and the operation **Send and Wait for Response** (the Gmail documentation also calls it Send and Wait for Approval; pick the one your node lists).
2. Send it to yourself: your own email address (Gmail **To**) or your **Chat ID** (Telegram).
3. Subject (Gmail): `Approve reply to {{ $('Is billing').item.json.name }}`
4. Message:

```text
Request from {{ $('Is billing').item.json.name }} ({{ $('Is billing').item.json.email }}):
{{ $('Is billing').item.json.message }}

Draft reply:
{{ $json.text }}

Approve marks the request as replied. Decline sends it to a person.
```

5. **Response Type**: **Approval**. **Type of Approval**: **Approve and Disapprove**, so you get Approve and Decline buttons.
6. Add the option **Limit Wait Time**, set to an interval of **1 hour**, so a forgotten test doesn't wait for ever.
7. Rename the node `Ask for approval`.

If you renamed nodes differently, the easiest way to build these expressions is to drag fields from the input panel.

## Step 3: Route the answer

1. After `Ask for approval`, add an **If** node named `Approved?` with the condition `{{ $json.data.approved }}` (Boolean) **is true**.
2. On the **true** output, add a **Data table** node: Resource **Row**, Operation **Update**, data table `requests`, **Must Match**: **All Conditions**.
   - Condition 1: column `email` **Equals** `{{ $('Is billing').item.json.email }}`
   - Condition 2: column `received_at` **Equals** `{{ $('Is billing').item.json.received_at }}`
   - Map only the column `status` to `replied`.
3. Copy that node to the **false** output and change `status` to `needs_human`. A decline and a timeout both go here, so nothing is treated as approved by accident.

## Step 4: Test it end to end

1. Select **Execute workflow**, open the form's test URL and submit a billing request (or use the production form if the workflow is published), for example: "I was charged twice for my March invoice. Can I get one charge refunded?"
2. The run stops at `Ask for approval` and waits. In the **Executions** list, it shows as **waiting**.
3. Open the message you received and select **Approve**. The buttons open a small n8n page; on a self-hosted n8n, open it in a browser on the same computer that runs n8n.
4. Back in Executions, the execution has finished. Open the `requests` data table: the row shows `status` = `replied`.
5. Submit a second billing request and select **Decline**. Its row shows `needs_human`.

## Check your work

- After you click **Approve**, the paused execution finishes and the request's row shows status `replied`.
- A declined request's row shows `needs_human`.
- No email or message went to the test customer address.

## Clean up

- Keep the workflow: later labs build on it. Nothing was sent to the test customer, because the "reply" step only updates the row.
- If you pinned data for Step 1, unpin it before publishing.
- If a test execution is still waiting, it resumes on its own after the 1-hour limit without an approval, so it takes the false path. Check it in Executions if you want to see the timeout output.
