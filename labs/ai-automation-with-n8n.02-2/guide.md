# Lab: Clean and route the requests

**Goal:** Turn the raw form answers in `Request desk` into clean items and send each request down the right path. You add an Edit Fields node that tidies the fields and stamps the time, an If node that stops messages that are too short, and a Switch that routes requests by topic: Billing, Technical, or Other.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. It takes about 12 minutes and costs nothing. No API key or credential is needed.

## Before you start

- Continue in the `Request desk` workflow from the form lab. The `Form` node should still show its pinned item.
- To switch a field to an expression, hover over it and choose **Expression**, then type or paste the expression. The preview under the field shows the result for the pinned item.

## Step 1: Add an Edit Fields node that builds clean fields

1. Select the **+** on the right of the `Form` node, search for `Edit Fields` and choose **Edit Fields (Set)**.
2. Leave **Mode** at **Manual Mapping**. Add five fields with **Add Field**. Set each as an expression:

| Name | Type | Value |
|---|---|---|
| `name` | String | `{{ $json.name.trim() }}` |
| `email` | String | `{{ $json.email.trim().toLowerCase() }}` |
| `topic` | String | `{{ $json.topic }}` |
| `message` | String | `{{ $json.message.trim() }}` |
| `received_at` | String | `{{ $now.toISO() }}` |

3. Leave **Include Other Input Fields** off, so the output holds only these five fields.
4. Select **Execute step**. The output shows one clean item. `received_at` holds the current date and time, such as `2026-12-22T10:15:30.000+05:30`.
5. Close the node and rename it `Clean fields` (right-click > **Rename**, or **F2**).

## Step 2: Add an If node for short messages

1. Select the **+** after `Clean fields`, search for `If` and add the **If** node. Rename it `Long enough`.
2. Set up one condition:
   - First value (expression): `{{ $json.message.length }}`
   - Comparison: **Number > is greater than or equal to**
   - Second value: `10`
3. Select **Execute step**. The pinned request has a long message, so the item appears on the **true** output.

Requests with a message shorter than 10 characters go to the **false** output. Leave the false output unconnected: those items stop there.

## Step 3: Add a Switch on topic

1. Drag from the **true** output of `Long enough` and add a **Switch** node. Rename it `Route by topic`.
2. Leave **Mode** at **Rules**. Add two routing rules:
   - Rule 1: value `{{ $json.topic }}`, comparison **String > is equal to**, value `Billing`. Turn on **Rename Output** and enter `Billing`.
   - Rule 2: value `{{ $json.topic }}`, comparison **String > is equal to**, value `Technical`. Turn on **Rename Output** and enter `Technical`.
3. Under **Options**, select **Add option > Fallback Output** and choose **Extra Output**. Add **Rename Fallback Output** and enter `Other`.

The Switch now has three outputs: Billing, Technical and Other. Topic "Other", and any request with no topic, goes to the fallback.

## Step 4: Run with the pinned data

1. Select **Execute workflow**. The run uses the pinned item instead of waiting for a submission.
2. Follow the item along the canvas. The connection labels show the item count on each path. Your pinned request (Ben's Technical one, if you pinned the second submission) should reach the matching output.

## Step 5: Unpin and test with new submissions

1. Open the `Form` node and select **Unpin** in the banner of the output panel. Close the node.
2. Select **Execute workflow**. n8n waits for a form submission. Open the form's test URL (shown in the `Form` node) and submit:
   - Name: `  Chen Li ` (with extra spaces)
   - Email: `Chen@Example.com`
   - Topic: `Technical`
   - Message: `The mobile app closes when I open my orders.`
3. Back in n8n, open `Clean fields`: the name has no extra spaces and the email is `chen@example.com`. Follow the item to the **Technical** output of `Route by topic`.
4. Select **Execute workflow** again and submit a short request: Name `Dev Patel`, Email `dev@example.com`, Topic `Billing`, Message `Call me`.
5. This time the item stops at the **false** output of `Long enough`, and `Route by topic` doesn't run.

## Check your work

You are done when:

- A Technical request reaches the **Technical** output of the Switch.
- A two-word message ("Call me") stops at the If node's **false** output.

If an item takes the wrong path, open the node and look at the item in its input panel. The usual causes are a topic with different capital letters, or a field name with a capital letter from the form.

## Clean up

Nothing to delete. Keep the workflow as it is for the next lab. You don't need to pin data again: the next lab uses real submissions.
