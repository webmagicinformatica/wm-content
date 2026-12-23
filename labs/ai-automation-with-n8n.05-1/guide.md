# Lab: Let AI triage the requests by category

**Goal:** Add a Text Classifier to the `Request desk` workflow so that a model reads each request and sorts it into Billing, Technical, Sales or Other. Each request is then saved in the `requests` data table with its category, and a message that fits nowhere lands in Other instead of disappearing.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. It takes about 15 minutes. The classifier makes one model call per request, on top of the Information Extractor's call. On a Google Gemini free-tier key this costs nothing within the rate limits; on a paid OpenAI or Anthropic key, a few test runs cost very little (check the provider's pricing page). On a free tier, write made-up requests, not real customer details.

## Before you start

- Continue in `Request desk` from the extraction lab: the Information Extractor feeds `Save request` (the Data table insert), and the `requests` data table has a `category` column.
- You need the chat model credential you created earlier.
- If `Request desk` is published, your edits are saved as a draft. The production form keeps running the published version until you publish again.

## Step 1: Add the Text Classifier

1. Open `Request desk`. Hover over the connection between the **Information Extractor** and `Save request`, and delete it.
2. Choose the **+** on the Information Extractor's output and add a **Text Classifier**.
3. Set **Input Prompt** to the message from your cleaning step. The Information Extractor's output holds only the extracted fields, so point back to `Clean fields` by its name:

   ```
   {{ $('Clean fields').item.json.message }}
   ```

   The preview under the field should show the request's message.
4. Under **Categories**, add three categories:

   | Name | Description |
   |---|---|
   | Billing | Payments, invoices, refunds, charges and plan changes. Not login problems. Example: "I was charged twice this month." |
   | Technical | Something in the product does not work: errors, login problems, slow or blank pages. Example: "The export button shows an error." |
   | Sales | Someone wants to buy or buy more: prices, quotes, extra seats, demos. Example: "Do you have a plan for 20 people?" |

   You don't add an Other category: the next step creates it.
5. Under **Options**, choose **Add Option > When No Clear Match** and set it to **Output on Extra, 'Other' Branch**. Leave **Allow Multiple Classes To Be True** off, so each request is saved once.
6. On the classifier's **Model** connector, add the same chat model as your Information Extractor, with your credential. If the model offers a temperature setting, set it to 0 or close to it.

The classifier now shows four outputs: Billing, Technical, Sales and Other.

## Step 2: Set the category on each output

1. On the **Billing** output, add an **Edit Fields (Set)** node and rename it `Set Billing`. Add one field: name `category`, type String, value `Billing`.
2. Turn on **Include Other Input Fields** so the extracted `output` (summary, sentiment, order number) travels on with the item.
3. Repeat for the other outputs: `Set Technical` (category `Technical`), `Set Sales` (category `Sales`) and `Set Other` (category `Other`).
4. Connect all four Set nodes to `Save request`.
5. Open `Save request` and map the `category` column to `{{ $json.category }}`. The other mappings stay as they were: `{{ $('Clean fields').item.json.name }}` and the like for the form answers, and `{{ $json.output.summary }}` and the like for the extracted fields. If a preview is empty, check the node name in the expression.

## Step 3: Test with four requests

1. Unpin the `Form` node's data if it is pinned. Choose **Execute workflow** (if n8n asks which trigger to run, choose `Form`) and open the form's test URL. Submit one request, then choose **Execute workflow** again before each next one.
2. Choose Topic **Other** every time, so the dropdown gives the model no help. Use messages that avoid the category words:

   | Message | Expected category |
   |---|---|
   | I paid for the annual plan but my receipt says monthly. | Billing |
   | Since this morning the dashboard stays blank after I sign in. | Technical |
   | Could you send a quote for our team of twelve? | Sales |
   | Hello, just checking in with the team today. | Other |

3. After each run, see which classifier output the item took on the canvas.
4. Open the `requests` data table from your project's **Data tables** tab and read the `category` column.

If a request lands in the wrong category, improve that category's description (what belongs, what doesn't, an example) and submit it again. The description is almost always the cause.

## Check your work

- Each of your four test requests is saved in `requests` with the expected category.
- The unclear message ("Hello, just checking in...") is saved with category `Other`, and no request went missing.
- The `summary` and `sentiment` columns are still filled for the new rows.

## Clean up

- Keep the `Request desk` workflow: later labs build on it. If you published it earlier, publish again when you want the production form to use the classifier.
- You may delete the old Switch on topic, or keep it for comparison. If you delete it, move `Notify technical` from its Technical output to `Set Technical` first, and change its expressions to read from `Clean fields`, for example `{{ $('Clean fields').item.json.name }}`.
- Optional: delete the test rows from the `requests` data table.
