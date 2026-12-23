# Lab: Send a daily digest of the requests

**Goal:** Build a second workflow, `Daily digest`, that runs at 18:00 every day. It gets today's rows from the `requests` data table, collects them into one item with an Aggregate node, asks a model for a short digest, and sends it to you with the notification channel you already use.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. It takes about 15 minutes. The digest is one model call per run, whatever the number of requests. On a Google Gemini free-tier key this costs nothing within the rate limits; on a paid key, check the provider's pricing page. A self-hosted n8n runs the schedule only while the container is running.

## Before you start

- Continue from the triage lab: the `requests` data table holds rows with `category`, `summary` and `sentiment` filled in.
- Make sure there are at least three rows from today. If not, submit a few test requests through the `Request desk` test form first.
- You need your chat model credential and the Gmail or Telegram credential from the notification lab.

## Step 1: Create the workflow and the schedule

1. In your project, create a new workflow and name it `Daily digest`.
2. Add a **Schedule Trigger** and set:
   - **Trigger Interval:** `Days`
   - **Days Between Triggers:** `1`
   - **Trigger at Hour:** `6pm`
   - **Trigger at Minute:** `0`
3. The schedule uses your n8n's time zone. On Docker you set it with `GENERIC_TIMEZONE` when you started n8n; a workflow can also have its own time zone in its settings. Check that 18:00 means your local time.

## Step 2: Get today's rows

1. Add a **Data table** node after the trigger with:
   - **Resource:** `Row`
   - **Operation:** `Get`
   - **Data table:** `requests`
   - **Must Match:** `All Conditions`
   - **Conditions:** column `received_at`, condition **Greater Than or Equal**, value `{{ $today.toISO() }}`
   - **Return All:** on
2. `$today` is midnight at the start of today, so this finds every request received since then. It works on a text column because `received_at` is ISO text in your n8n's time zone, and a later time also sorts later as text. Choose **Execute step**: you should see one item per request from today.

## Step 3: Collect the rows into one item

1. Add an **Aggregate** node with:
   - **Aggregate:** `All Item Data`
   - **Put Output in Field:** `requests`
   - **Include:** `Specified Fields`
   - **Fields To Include:** `name, category, summary, sentiment, status`
2. Execute the step. The output should be a single item holding a `requests` list.

Leaving out email addresses and full messages keeps the prompt short and sends the model only what the digest needs.

## Step 4: Write the digest with a Basic LLM Chain

1. Add a **Basic LLM Chain** after the Aggregate node. Set the prompt source to define it below, and enter:

   ```
   You write a short end-of-day digest for the support team lead.
   Today's requests, as a list:
   {{ JSON.stringify($json.requests) }}

   Write plain text, at most 12 lines:
   1. The number of requests in each category: Billing, Technical, Sales, Other.
   2. The three requests that need attention most, one line each: name, category and why.
   3. Any request that looks like a complaint, one line each, or "No complaints today."
   Use only the requests above. Do not add requests or details that are not in the list.
   ```

2. Connect your chat model sub-node, with a low temperature if the model offers one.
3. Execute the step and read the `text` field.

## Step 5: Send the digest

Add the node for the channel you set up earlier:

- **Gmail**, operation **Send**: **To** your own address, **Subject** `Daily digest {{ $now.toFormat('yyyy-MM-dd') }}`, **Email Type** `Text`, **Message** `{{ $json.text }}`.
- **Telegram**, operation **Send Message**: your **Chat ID**, **Text** `{{ $json.text }}`, and under **Additional Fields** set **Parse Mode** to **HTML**, as in the notification lab. Without it, a `*` or `_` in the model's text can make Telegram reject the message.

Choose **Execute workflow** to run the whole workflow once by hand.

## Check your work

- Running `Daily digest` by hand sends you exactly one message.
- The message shows the number of requests per category and the three most urgent requests, one line each.
- Open the `requests` data table and compare. Each count should match today's rows, and every request named in the digest should exist. If a count is wrong, the model miscounted: models are not reliable at exact counting, so treat the numbers as a draft until they match.

On a day with no requests, the Data table node returns nothing and the workflow stops there, so no message is sent.

## Clean up

- Publish `Daily digest` only if you want a message every day at 18:00. Otherwise leave it unpublished; you can still run it by hand.
- Keep the workflow: later labs use it.
