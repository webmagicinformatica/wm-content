# Lab: Add memory and a status-update tool with approval

**Goal:** give `Desk assistant` a memory, so it knows what "it" means, and a second tool that changes a request's status, but only after a person approves the call.

**Where and cost:** your own n8n, self-hosted in Docker or the n8n Cloud free trial. About 15 minutes. Same chat model credential and costs as the previous lab: each chat message, and each approval, is part of a workflow execution.

**Before you start:** continue in `Desk assistant` from the previous lab. Open the `requests` data table and find your newest Technical request. Make sure its email appears on only one row and its status is `new`. If the email is shared with other rows, submit a fresh test request through the "Contact the team" form with a new email, such as `test.tech@example.com`, and topic Technical.

## Step 1: Add Simple Memory

1. Open `Desk assistant`. Click the AI Agent's **Memory** connector and add **Simple Memory**.
2. Leave the session ID setting to take the session from the connected Chat Trigger. Every chat then gets its own history.
3. Set **Context Window Length** to `10`.

## Step 2: Add the update tool

1. Click the agent's **Tool** connector and add another **Data table** tool. Rename it `update_status`.
2. Set:
   - **Resource:** Row
   - **Operation:** Update
   - **Data table:** From list, `requests`
   - **Must Match:** All Conditions
3. Click **Add Condition**: column `email`, condition **Equals**. In **Value**, click the star button at the end of the field ("Let the model define this parameter"). The field now shows it is defined automatically by the model. You can also type this expression instead:

```
{{ $fromAI('email', 'The email of the request to update, exactly as returned by find_requests', 'string') }}
```

4. Set **Mapping Column Mode** to **Map Each Column Manually**. Fill only the `status` column, with:

```
{{ $fromAI('status', 'The new status: new, in progress, replied, needs_human or blocked', 'string') }}
```

   Leave every other column out of the mapping, so the tool can change nothing but the status.
5. Set the description manually:

```
Changes data. Sets the status of the request that has this email. Needs the row's email from find_requests. Use only when the user asks to change a status.
```

## Step 3: Turn on human review

1. Click the agent's **Tool** connector again to open the Tools Panel.
2. In the **Human review** section, choose **Chat** as the channel. The approval request will then appear in the same chat.
3. Connect `update_status` to the human review step's tool connector, so the review sits between the agent and the tool. Leave `find_requests` connected directly; reading needs no approval.
4. In the review step, add **Approval Options** and set **Type of Approval** to **Approve and Disapprove**. By default the chat shows only an Approve button.
5. The Chat review needs two more changes, or it fails with an error about **Response Mode**:
   - Open the **Chat Trigger**. Under **Options**, add **Response Mode** and choose **Using Response Nodes**.
   - After the **AI Agent** node, add a **Chat** node with the operation **Send Message** and the message `{{ $json.output }}`. In this mode, this node sends the agent's answer back to the chat.
6. If the review step has a message field, use one that shows the tool and its values, for example:

```
The agent wants to run {{ $tool.name }} with: {{ JSON.stringify($tool.parameters) }}
```

7. Open the AI Agent node and add these lines to the end of the system message:

```
Before you change a status, use find_requests to find the row and its email.
update_status changes data and needs a person's approval. If the call is denied, say so and do not try again.
```

The exact labels in the Tools Panel can change between versions. If yours look different, check the current n8n documentation on human review for tools.

## Step 4: Test the conversation and the approval

1. Open the chat panel. Start a new chat so the memory is empty.
2. Type: `Show me the newest technical request`. The agent calls `find_requests` and describes the row, with its email.
3. Type: `Mark it as in progress`. The word "it" works only because Simple Memory sent the first turn along.
4. An approval message appears in the chat with `update_status`, the email and the status. Read the values. If the email is the one from step 2 and the status is `in progress`, choose **Approve**.
5. The agent confirms the change.
6. Optional: ask it to mark the same request as `blocked`, then choose **Decline**. The agent should say the change was not made.

## Step 5: Check the data and the logs

1. Open the project's **Data tables** tab, then `requests`. The row's status is now `in progress`.
2. In the **Logs** panel, open the run for "Mark it as in progress". You should see `find_requests` (or the memory of it), then the `update_status` request waiting for approval, then the update.
3. Find the Simple Memory step and look at the two turns stored under one session ID.

## Check your work

- The agent understood "it" as the newest technical request, from memory, without asking which one.
- It asked for approval in the chat before `update_status` ran.
- After you approved, the row's status in `requests` is `in progress`.

## Clean up

Keep `Desk assistant`: later labs add more to it. If you want to repeat the lab, open the `requests` data table and set the test row's status back to `new`. Leave the chat private and the workflow unpublished.
