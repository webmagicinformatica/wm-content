# Lab: Sort messages with an AI step in n8n

## Goal

You will build an n8n workflow called "Inbox sorter". A form receives a customer message, an AI step sorts it into one of four categories, and each category goes down its own branch, where a node adds a label and a draft reply for a person to review. Nothing is ever sent automatically.

## Where and cost

- **Where:** your web browser, with n8n Cloud (free trial) or n8n running on your own computer, and Google AI Studio for a Gemini API key.
- **Time:** about 20 minutes.
- **Cost:** nothing. n8n Cloud offers a free trial; check n8n's current plan page for how long it lasts and what it includes, and stop if it asks for anything you don't want to give. Self-hosted n8n is free to run. The Gemini API has a free tier with rate limits, through a key from Google AI Studio; no card is needed.
- **Privacy:** on the free tier, Google may use your prompts and responses to improve its products. Use only the made-up messages in this guide, never real customer emails.

## Before you start

- A Google account, for Google AI Studio.
- Choose how to run n8n:
  - **n8n Cloud (easiest):** go to `n8n.io`, choose **Get started** or **Start free trial**, and create an account. When your workspace is ready, open it.
  - **Self-hosted, only if you already have Docker:** run this command in a terminal, then open `http://localhost:5678` in your browser and create the owner account it asks for:

```bash
docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
```

The terminal shows log lines ending with the address of the editor. Leave the terminal open while you work; press **Ctrl+C** to stop n8n. Your workflows are kept in the `n8n_data` volume.

n8n's screens change between versions. If a button below has a slightly different name, search the node panel by the node's name.

## 1. Create the workflow and the form

1. In n8n, select **Create workflow** (or **+** then **Workflow**). Click the name at the top (it starts as "My workflow") and rename it `Inbox sorter`.
2. Select **Add first step** (the large **+** in the middle of the canvas), type `form` in the search box, and choose **n8n Form** then **On form submission** (this is the **Form Trigger** node).
3. In the node's settings:
   - **Form Title:** `Northwind Leaf inbox`
   - **Form Description:** `Paste one customer message.`
   - Under **Form Elements**, select **Add Form Element**. **Field Label:** `Message`. **Element Type:** **Textarea**. Turn **Required Field** on.
4. Close the node panel (the back arrow or click the canvas).

## 2. Get a Gemini API key and add it as a credential

1. In a new tab, go to `aistudio.google.com` and sign in with your Google account. Accept the terms if asked.
2. Select **Get API key**, then **Create API key**. Copy the key. Treat it like a password: don't paste it into chats, documents or node text fields.
3. Back in n8n, you will add the key when you add the model in the next part. n8n stores it in its **credentials** store, so it never appears inside the workflow.

## 3. Add the AI step: a Text Classifier

1. Hover over the Form Trigger node and click the **+** on its right side. Search for `Text Classifier` and select it.
2. **Text to Classify:** click into the field, switch it to **Expression** if needed, and enter:

```text
{{ $json.Message }}
```

You can also drag the **Message** field from the input panel on the left into the box. The preview under the field shows the text once you have test data.

3. Under **Categories**, select **Add Category** four times and fill them in exactly:

| Category | Description |
|---|---|
| `Complaint` | The customer is unhappy about an order, a product, a delay or a refund, including questions that chase an earlier problem. |
| `Question` | The customer asks for information, such as shipping, products or opening hours, and is not unhappy about anything. |
| `Invoice` | A supplier or partner sends an invoice or asks about a payment we owe. |
| `Other` | Anything else, such as sponsorship requests, job applications or marketing offers. |

4. Leave **Allow Multiple Classes To Be True** off, so each message gets exactly one category.
5. Close the node panel. Under the Text Classifier node on the canvas you will see a connector labelled **Model** (with a **+**), and on its right side one output for each category.
6. Click the **+** on the **Model** connector, search for `Google Gemini Chat Model`, and select it.
7. In **Credential to connect with**, choose **Create new credential**. In the credential form (named **Google Gemini(PaLM) Api** or similar), paste your key into **API Key**, leave **Host** as it is, and select **Save**. n8n tests the key and shows a success message. Close the credential window.
8. In **Model**, pick a current "flash" model from the list. Flash models are small and fast, which suits sorting. Model names change; any current Gemini model in the list works.
9. Close the panel.

## 4. Add one Edit Fields node per category

Each category's output gets its own **Edit Fields (Set)** node, which adds a label, a priority and a draft reply.

1. Click the **+** next to the **Complaint** output of the Text Classifier. Search for `Edit Fields` and choose **Edit Fields (Set)**.
2. Keep **Mode** as **Manual Mapping**. Select **Add Field** four times and set:

| Name | Type | Value |
|---|---|---|
| `label` | String | `Complaint` |
| `priority` | String | `high` |
| `draft_reply` | String | `Hello, thank you for telling us, and we're sorry about this. A member of our team will look into it and reply within one working day. Northwind Leaf customer care` |
| `status` | String | `Draft for review. Not sent.` |

3. Turn on **Include Other Input Fields** (if your version shows it) so the original message stays with the result.
4. Rename the node: double-click its title and type `Complaint draft`.
5. Repeat for the other three outputs, renaming each node:

| Output | Node name | label | priority | draft_reply |
|---|---|---|---|---|
| Question | `Question draft` | `Question` | `normal` | `Hello, thank you for your question. We'll check the details and reply within two working days. Northwind Leaf customer care` |
| Invoice | `Invoice draft` | `Invoice` | `normal` | `Hello, thank you for the invoice. We have passed it to our accounts team, who will confirm receipt. Northwind Leaf accounts` |
| Other | `Other draft` | `Other` | `low` | `Hello, thank you for getting in touch. We'll read your message and reply if we can help. Northwind Leaf` |

Set `status` to `Draft for review. Not sent.` in every node. There is no email or messaging node anywhere in this workflow: a person reads each draft before anything is sent.

6. Select **Save** (top right, or **Ctrl+S** / **Cmd+S**).

Alternative, if you want the AI to choose a priority and write each draft: use a **Basic LLM Chain** node that returns JSON with `category`, `priority` and `draft_reply`, then a **Switch** node with one rule per category (for example `{{ $json.category }}` is equal to `Complaint`). The Text Classifier above does the routing for you, so the Switch is not needed in this lab.

## 5. Test with the five sample messages

1. Select **Execute workflow** (it may be called **Test workflow** in your version). n8n opens a test version of your form in a new tab.
2. Paste message 1 into **Message** and select **Submit**. Back in the editor, the path the message took is highlighted, and each node that ran shows a green tick and an item count.
3. Click the Edit Fields node on the highlighted path to see its output: the message, `label`, `priority`, `draft_reply` and `status`.
4. Repeat steps 1 to 3 for each of the other messages, one execution per message.

```text
Message 1:
My order NL-2041 arrived with the tin dented and half the tea spilled in the box. This is the second time. Please send a replacement.

Message 2:
Hello, do you ship to Singapore, and how long does delivery usually take?

Message 3:
Please find attached our invoice INV-7781 for 120 empty tea tins delivered on 3 March. Payment is due within 30 days.

Message 4:
Hi, I'm organising a charity fun run in June and wondered if Northwind Leaf would like to sponsor a water station.

Message 5:
I asked twice last week when my refund will arrive and nobody has replied. When will I get my money back?
```

Expected routes:

| Message | Expected branch | Why |
|---|---|---|
| 1 | Complaint | Damaged order, second time |
| 2 | Question | Asks for information, not unhappy |
| 3 | Invoice | A supplier's invoice |
| 4 | Other | A sponsorship request |
| 5 | Complaint | Written as a question, but it chases an unanswered refund |

Message 5 is the tricky one. If it lands in **Question**, open the Text Classifier and make the Complaint description stronger, for example by adding `If the customer has already asked before or is chasing money, it is a Complaint.` Then run message 5 again.

5. Open the **Executions** tab (at the top of the canvas, or in the side menu) to see the list of runs. Click each one to check which branch it took. If test runs are not listed, open the workflow's **Settings** and turn on saving manual executions, then run the messages again.

## Check your work

- All five sample messages have run through the workflow, and each one landed in the expected branch from the table above.
- Each run's Edit Fields output holds a label, a priority and a sensible draft reply for that category, with status "Draft for review. Not sent."
- The workflow has no node that sends email or messages: nothing is sent automatically.
- Your Gemini key is stored only in n8n's credentials, not in any node's text.

## Clean up

- Deactivate the workflow if you activated or published it (use the **Active** switch, or **Unpublish**, at the top of the editor). A workflow you only ran with **Execute workflow** is not active.
- If you used the n8n Cloud trial, you can let it expire. If you ran n8n yourself, press **Ctrl+C** in the terminal to stop it.
- Keep your Gemini API key in Google AI Studio: the Python labs use it too. Delete it there only if you won't do them.
