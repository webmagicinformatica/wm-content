# Summarising long text with the Summarization Chain

At six in the evening, your manager asks: what came in today, and what needs attention? The answers are in twenty request rows, or in a forty-page report nobody has time to read. A summary turns that into five lines someone can act on. The right n8n node depends on how much text you have and how many items it is spread across.

## Short text: a Basic LLM Chain is enough

When the text fits easily in the model's context window (the amount of text a model can take in at once), you do not need anything special. A **Basic LLM Chain** with a clear prompt does the job:

- who the summary is for,
- how long it should be,
- what to include and what to leave out,
- the format, for example three bullet points.

"Summarise this customer request in one sentence for a support agent. Include the product and what the customer wants." is a better prompt than "Summarise this."

## Long text: the Summarization Chain

A long contract, a meeting transcript or a big report may not fit in the context window at all. Even when it does, a very long prompt costs more and the model may skip details in the middle. The **Summarization Chain** node handles this. It splits the text into chunks, summarises the pieces and combines them into one summary.

You choose the input under **Data to Summarize**:

- **Use Node Input (JSON)**: text in the fields of the incoming items;
- **Use Node Input (Binary)**: a file attached to the items;
- **Use Document Loader**: text from a document loader sub-node.

The **Chunking Strategy** sets how the text is split. With **Simple**, you set **Characters Per Chunk** and **Chunk Overlap**, a few characters repeated between neighbouring chunks so that a sentence cut in half is not lost. **Advanced** lets you connect a text splitter sub-node instead.

## Three summarization methods

Under **Add Option > Summarization Method and Prompts**, you pick how the pieces are combined:

| Method | How it works | Good for |
|---|---|---|
| Map Reduce | Summarises each chunk on its own, then combines the summaries | Most long documents; n8n's documentation recommends it |
| Refine | Summarises the first chunk, then updates that summary with each next chunk in turn | Text where order matters, such as a story or a meeting |
| Stuff | Sends all the text to the model in one prompt | Short text that fits in the context window |

You can also rewrite the **Individual Summary Prompts** and the **Final Prompt to Combine**. Both must keep the `{text}` placeholder, which is where n8n puts the text.

## Many items: aggregate first

Most AI nodes run once per item. Send twenty request rows into a summary node and you get twenty separate summaries, and pay for twenty model calls. A digest needs one summary of all twenty.

The fix is the **Aggregate** node. With **All Item Data**, it collects every item into one list inside a single item, in a field you name, such as `requests`. With **Individual Fields**, it collects only the fields you list, which keeps the prompt smaller. After the Aggregate node there is one item, so the summary runs once.

```
{{ JSON.stringify($json.requests) }}
```

This expression, placed in a Basic LLM Chain prompt, writes the aggregated list into the prompt as text. Include only the fields the summary needs, such as category, summary and sentiment, not every email address.

## A daily digest

A digest of the request desk might ask for:

1. the number of requests in each category,
2. the three that need attention most, with one line each,
3. anything that looks like a complaint.

The flow is short: a Schedule Trigger, a Data table node that gets today's rows, an Aggregate node, a Basic LLM Chain for the digest, and a notification. If the day's text grows too long for one prompt, swap the chain for a Summarization Chain with Map Reduce.

A model is not reliable at exact counting. For numbers that someone will act on, compare the counts with the data table, or count with a node such as **Summarize** and give the model the numbers.

## Write for the reader

A summary is only useful if its reader can act on it.

- A manager wants decisions and numbers: how many, what is urgent, what is blocked.
- A support agent wants the customer's problem and what they asked for.
- Leave out greetings, repeated details and anything the reader will not use.

Ask for that in the prompt, and set a length limit.

## Keep the source

A summary leaves things out, and a model can get a detail wrong. Keep a way back to the original: the requester's email, a link to the document, or the row in the data table. Then anyone who doubts a line can check it in seconds.

## Try it

You need your chat model credential and a few rows in the `requests` data table.

1. Open **AI sandbox**. Add a **Data table** node after the Manual Trigger: Resource **Row**, Operation **Get**, table `requests`, with **Return All** on.
2. Add an **Aggregate** node: **Individual Fields**, with the fields `category` and `summary`.
3. Run up to here and check that there is now one item with two lists.
4. Add a **Basic LLM Chain** with the prompt: "Write a three-line digest for a team lead. Categories: {{ JSON.stringify($json.category) }}. Summaries: {{ JSON.stringify($json.summary) }}." Connect your chat model.
5. Run it and compare the digest with the rows. Is every count right? Is anything mentioned that is not in the rows?
6. Clean up: delete the three nodes from AI sandbox, or keep them for practice.

## Common mistakes

- **Summarising item by item** when you wanted one digest: aggregate first.
- **Stuff for very long text**: use Map Reduce.
- **Trusting counts from the model**: check them, or count with a node.
- **No reader in the prompt**: you get a summary nobody can act on.
- **No way back to the source**: nobody can check a doubtful line.

## Key terms

- **Context window**: how much text a model can take in at once.
- **Summarization Chain**: an n8n AI node that splits long text into chunks and combines their summaries.
- **Chunk overlap**: characters repeated between neighbouring chunks, so a split sentence is not lost.
- **Map Reduce, Refine, Stuff**: the three ways the Summarization Chain combines chunks.
- **Aggregate**: the n8n node that collects many items into one.
