# Lab: Build a chat agent that answers from the requests table

**Goal:** build `Desk assistant`, a chat agent your support team can ask about customer requests. It answers only from the `requests` data table and shows you each tool call it makes.

**Where and cost:** your own n8n, self-hosted in Docker or the n8n Cloud free trial, in your browser. About 15 minutes. It uses the chat model credential you already have. A Google Gemini free-tier key costs nothing within its rate limits; a paid OpenAI or Anthropic key costs a little per message, so keep its spending limit on. Every chat message runs the workflow once, which counts as an execution on Cloud.

**Before you start:** continue from the previous lab. You need the `requests` data table with at least six rows, including two or more Technical requests with status `new` and at least one Billing request. If you have fewer, submit a few through your "Contact the team" form first. The table holds made-up test data only; don't put real customer data in it on a free model tier.

## Step 1: Create the workflow and the agent

1. In your project, create a new workflow and name it `Desk assistant`.
2. Add the first step: search for **Chat Trigger** and add it. Leave **Make Chat Publicly Available** turned off. You will test in the editor.
3. Click **+** after the Chat Trigger and add an **AI Agent** node. Leave **Source for Prompt (User Message)** set to **Connected Chat Trigger Node**.
4. On the agent's **Chat Model** connector, add the chat model you used before (for example **Google Gemini Chat Model**), select your credential and pick a small, fast model.

## Step 2: Write the system message

1. Open the AI Agent node. Under **Options**, click **Add Option** and choose **System Message**.
2. Replace the text with:

```
You help the support team find and summarise customer requests.
Always use the find_requests tool before you answer a question about requests.
Answer only from the tool results. Never invent names, emails or order numbers.
If the tool returns nothing that answers the question, say you don't know.
Keep answers short: a number, a list or two or three sentences.
```

3. Close the node.

## Step 3: Connect the Data table tool

1. Click the agent's **Tool** connector and search for **Data table**. Add it.
2. Rename the tool node `find_requests`. The model sees this name, so keep it short and clear.
3. Set:
   - **Resource:** Row
   - **Operation:** Get
   - **Data table:** From list, `requests`
   - Leave **Conditions** empty.
   - **Return All:** off, **Limit:** `50`
   - **Order By:** on, column `received_at`, descending
4. Set the tool's description so the model knows when to use it. Where the node asks how to set the description, choose to set it manually and enter:

```
Gets the 50 newest customer requests with name, email, topic, category, status, message and summary. Use it to find requests by email, category or status, and to count them.
```

This tool only reads, so it cannot change anything. On a small learning table the model filters the rows itself. For a large table you would let the model fill the conditions instead; the next lab shows how a model fills a field.

## Step 4: Chat with the agent

1. Click the chat button at the bottom of the canvas to open the chat panel.
2. Type: `How many technical requests are new?`
3. Check the answer against your data table. Open the project's **Data tables** tab, open `requests`, and count the rows with category Technical and status `new`.
4. Type: `What did the last billing request say?` The answer should match the message, or the summary, of your newest Billing row.

If an answer is wrong, don't change the model first. Read the next step, then fix the description or the system message.

## Step 5: Read the tool calls in the logs

1. Open the **Logs** panel under the canvas. Each chat message is one run.
2. Select the run for your first question. You should see the AI Agent, a model call, then `find_requests` with the rows it returned, then a final model call with the answer.
3. Select the run for your second question and find its `find_requests` call too.
4. If a run has no `find_requests` call, the agent answered without looking. Check that the system message tells it to always use the tool, and that the tool description mentions what you asked about.

## Check your work

- The agent answered both questions correctly, and the answers match what you see in the `requests` data table.
- The logs show a `find_requests` Data table tool call in the run for each question.

## Clean up

Keep `Desk assistant` as it is: the next lab adds memory and a second tool. Nothing else to clean up. Leave the chat private (not public) and the workflow unpublished.
