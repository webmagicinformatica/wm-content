# Sorting text with the Text Classifier and Sentiment Analysis nodes

Your team's contact form gets fifty messages a day. People pick the wrong topic, or choose Other for everything, so someone still reads every message and decides where it goes. That is a judgement step, and it is where a language model helps.

n8n has two nodes for this: the **Text Classifier** sorts text into categories you define, and **Sentiment Analysis** sorts it by feeling. Both send each item out of a different output.

## What the Text Classifier does

Like the Basic LLM Chain, the Text Classifier is a root node that needs a chat model sub-node. You set two things.

- **Input Prompt**: the text to classify. By default it reads a field called `text`. For a form request you point it at the message with an expression, for example `{{ $json.message }}`.
- **Categories**: a list of names, each with a description. Every category becomes its own output on the node.

For each item, the model reads the text and your categories and picks one. The item leaves through that category's output with its fields unchanged.

## Descriptions decide the quality

The model sees only the category name and its description, so the description does the work. A good one says:

1. what belongs in the category,
2. what does not belong, especially things that look similar,
3. a short example.

| Category | Description |
|---|---|
| Billing | Payments, invoices, refunds, charges and plan changes. Not login problems. Example: "I was charged twice this month." |
| Technical | Something in the product does not work: errors, login problems, slow pages. Example: "The export button shows an error." |
| Sales | Questions from people who want to buy or buy more: prices, quotes, extra seats. Example: "Do you have a plan for 20 people?" |
| Other | Not a category you add: the **Other** branch from the option below catches thanks, feedback and anything unclear. |

When the classifier gets something wrong, fix the description first. It is usually the cause.

## When nothing fits, and when several fit

Two options in the node control the edge cases.

- **When No Clear Match**: what happens when no category fits. The default, **Discard Item**, drops the item with no error. **Output on Extra, 'Other' Branch** adds an output called Other, so you can still save the item or send it to a person. For a support inbox, choose the Other branch: a lost request is worse than one a person sorts by hand.
- **Allow Multiple Classes To Be True**: off, each item goes to exactly one category. On, the item can go out of several outputs. That suits tagging, but one request may then be saved twice. Leave it off when each item should be stored once.

An **Include Confidence Scores** option adds the model's score for each category; treat the scores as rough estimates. A low model temperature, close to 0, keeps answers consistent.

## The Sentiment Analysis node

Sentiment Analysis works the same way, but the categories are feelings. You set **Text to Analyze**, again an expression such as `{{ $json.message }}`. The default **Sentiment Categories** are Positive, Neutral and Negative, and you can change them, for example to Very Positive, Positive, Neutral, Negative and Very Negative. Each category becomes an output.

**Include Detailed Results** adds a strength and a confidence score to each item; treat them as rough indicators. n8n's documentation advises a temperature of 0 or close to it for this node. A common use: send every Negative request to a person at once.

## Classifier or Switch?

The Switch node routes items by rules on a field. The two do different jobs.

| | Switch | Text Classifier |
|---|---|---|
| Routes on | A field you already have, such as the Topic dropdown | Free text that a model must read |
| Cost | Free and instant | A model call for every item |
| Result | The same every time | Usually right, sometimes wrong |

Use a Switch when the answer is already in a field, and the classifier only when someone would otherwise read the text.

## A worked example

With the table above and the Other branch on, "I paid for the annual plan but the invoice says monthly" goes to **Billing**, "Since this morning the dashboard will not load" to **Technical**, "Can we get a quote for our whole team?" to **Sales** and "Thanks for the quick help last week" to **Other**. None uses the category word: the model decides from meaning.

## Test before you trust

Before a classifier routes real work, run it on ten or twenty messages whose right category you know, and count how many land correctly. Fix the descriptions and run them again. We come back to this with evaluations.

## Try it

You need the chat model credential you created earlier. On a free tier, use made-up messages, not real customer data.

1. Open your **AI sandbox** workflow. Add an **Edit Fields** node after the Manual Trigger with one field, `message`, set to: "I was charged twice for my subscription."
2. Add a **Text Classifier** after it. Set **Input Prompt** to `{{ $json.message }}`.
3. Add the three categories Billing, Technical and Sales with the descriptions from the table above.
4. Under **Options**, set **When No Clear Match** to **Output on Extra, 'Other' Branch**.
5. Connect your chat model sub-node, with a low temperature.
6. Run the workflow. The item should leave through the Billing output.
7. Change the message to "Thank you for the webinar" and run it again. It should leave through Other.
8. Clean up: delete the Edit Fields and Text Classifier nodes from AI sandbox, or keep them for practice.

## Common mistakes

- **Leaving When No Clear Match on Discard Item**: unclear requests vanish without an error.
- **Category names with no descriptions**: the model guesses what "Sales" means for you.
- **A classifier for a field you already have**: a Switch is free and exact.
- **Multiple classes turned on by accident**: one request is saved twice.
- **Trusting it after one good run**: test on real examples first.

## Key terms

- **Text Classifier**: an AI node that sorts each item into your categories, one output per category.
- **Category description**: tells the model what belongs in a category and what does not.
- **When No Clear Match**: decides whether an unmatched item is discarded or sent to an Other output.
- **Sentiment Analysis**: an AI node that sorts text by feeling, such as Positive, Neutral or Negative.
- **Temperature**: a model setting; low values make answers more consistent.
