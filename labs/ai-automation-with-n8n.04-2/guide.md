# Lab: Summarise each request and extract fields as JSON

**Goal:** Add an Information Extractor to the `Request desk` workflow so every request gets a one-sentence summary, a sentiment and, when the message has one, an order number, and save these fields in the `requests` data table.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial. It takes about 15 minutes. With the Gemini free-tier key from the chat model lab it costs nothing at the time of writing; with a paid key, a handful of short requests costs very little. Use made-up names and messages only, never real customer data, especially on a free tier.

## Before you start

- Continue in `Request desk` with the `Gemini sandbox` credential (or your paid-key credential) from the chat model lab.
- Your workflow should have the form trigger, the Edit Fields node that cleans the fields, the If node, and the Data table node (Insert row) on the If node's true output.

## Step 1: Add the new columns

1. Open your project's **Data tables** tab and open the `requests` data table.
2. Add three columns, all of type text (string): `summary`, `sentiment` and `order_number`.

## Step 2: Add the Information Extractor

1. In `Request desk`, hover over the connection between the If node's **true** output and the Data table (Insert row) node, and click **+** to insert a node there. Choose **Information Extractor**. If the If node's true output also goes to other nodes, leave those connections as they are.
2. Set **Text** to `{{ $json.message }}`.
3. Click the **Model** connector, choose **Google Gemini Chat Model** (or your provider's chat model), select your credential and a small, fast model. Add **Sampling Temperature** with a low value.
4. Set **Schema Type** to **From Attribute Descriptions** and add four attributes:

| Name | Type | Required | Description |
|---|---|---|---|
| `summary` | String | Yes | One sentence of at most 25 words saying what the customer wants. Use only facts from the message. |
| `product` | String | No | The product the message is about. Leave empty if no product is named. |
| `order_number` | String | No | The order number exactly as written in the message. Leave empty if the message has no order number. Never guess one. |
| `sentiment` | String | Yes | The customer's tone. One of: positive, neutral, negative. |

## Step 3: Run it on the pinned request

1. If the form trigger still has pinned data, run the workflow with **Execute workflow**. If not, open the form's test URL, submit a request, then pin the trigger's output.
2. Open the Information Extractor's output. The attributes appear grouped under `output`. Check each one:
   - `summary` is one sentence and says nothing that isn't in the message.
   - `sentiment` is exactly `positive`, `neutral` or `negative`.
   - `product` and `order_number` are empty unless the message names them.

## Step 4: Map the new fields into the data table

The Information Extractor's output holds only the extracted fields, so the original name, email and message now come from the earlier Edit Fields node.

1. Open the Data table (Insert row) node. In the input panel, switch the node selector to your Edit Fields node and drag `name`, `email`, `topic`, `message` and `received_at` onto their columns again. n8n writes expressions such as `{{ $('Edit Fields').item.json.name }}`; your node name may differ.
2. Keep `status` set to `new`.
3. Switch the input panel back to the Information Extractor and drag `summary`, `sentiment` and `order_number` from `output` onto the new columns. The expressions look like `{{ $json.output.summary }}`.
4. Run the workflow with the pinned data and check that the Insert row node succeeds.

## Step 5: Test with and without an order number

1. Unpin the form trigger's data, so real submissions go through.
2. Choose **Execute workflow** so the form trigger waits, open the test URL and submit:
   - Name `Meera Test`, email `meera@example.com`, topic `Other`, message: `My order ORD-5532 arrived without the charger. Please send it this week.`
3. Run again and submit:
   - Name `Arjun Test`, email `arjun@example.com`, topic `Billing`, message: `How do I change the email address on my invoices?`
4. Open the `requests` data table. The first new row should show `ORD-5532` in `order_number`. The second should have `order_number` empty, not an invented number.

## Check your work

You are done when:

- New rows in the `requests` data table include a one-sentence `summary` and a `sentiment`.
- `order_number` is filled in only for the request whose message contains one, and empty for the other.

## Clean up

Keep everything for the next section: the workflow, the Information Extractor, the new columns and your test rows. If you pinned the form trigger's data again, that's fine; unpin it before you test with real submissions.
