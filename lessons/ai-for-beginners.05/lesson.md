# Get tables and JSON from AI every time

Your manager sends a paragraph of notes about five laptops: prices, weights, battery life, all mixed together. You ask an assistant to "compare them". You get a friendly essay. What you needed was a table you could paste into a spreadsheet, with the same columns every time.

## Why structure matters

A *structured* answer has a fixed shape: the same columns, the same fields, in the same order. Structured answers are:

- **easier to scan**: you see differences at a glance;
- **easier to compare**: one row per item, one column per fact;
- **easy to paste** into Google Sheets, Microsoft Excel or Word;
- **usable by automations and code**, which need data in a predictable shape.

Free text is fine for reading. For anything you will sort, filter, count or pass to another tool, ask for structure.

## Ask for the format explicitly

The model can't guess the columns you have in mind. Say them.

**For a table**, list the columns in order:

> Make a table with these columns, in this order: Model, Price, Weight (kg), Battery (hours), Ports. One row per laptop. No text before or after the table.

**For JSON**, give the exact keys and a short example. *JSON* (JavaScript Object Notation) is a plain-text format for data with named fields. Automations and code read it easily.

> Return a JSON list. Each item has exactly these keys: "model", "price", "weight_kg", "battery_hours". Example: {"model": "Model A", "price": 54000, "weight_kg": 1.4, "battery_hours": 10}

**Say what to do with missing values.** This is the most important line. If the notes don't mention a laptop's weight, you want the word "unknown", not a guess:

> If a value is not in the notes, write "unknown". Do not estimate.

Without that line, many models fill gaps with numbers that look reasonable and are made up.

## Markdown tables and JSON: which one when

| Format | Best for |
|---|---|
| Markdown table | Reading, and copying into Google Sheets, Microsoft Excel or Word |
| JSON | Automations, workflow tools and code |

A *Markdown table* is the kind of table assistants draw in chat, with columns and rows. Most assistants also offer a copy button. Paste it into a spreadsheet and the columns usually land in the right cells.

## Keep it consistent

If you will run the same request again next week, keep the format identical:

- the same column names, in the same order;
- one row per item, never two items in one row;
- no extra text before or after the table or JSON.

Save the request in your AI notes as a template. Consistent output means your spreadsheet formulas and automations keep working.

## Check the result

Structured output looks tidy, and that makes errors easy to miss. Before you use it:

1. **Count the rows.** Five laptops in, five rows out.
2. **Look for invented values.** Any cell that should be "unknown" but holds a number is a warning sign.
3. **Spot-check against the source.** Pick two or three values and find them in the original notes.

## Worked example: five laptops

The source notes say, among other things: "Model C is the lightest at 1.1 kg, battery about 12 hours, price not confirmed yet."

You ask for JSON with the four keys and the "unknown" rule. The item for Model C comes back as:

```json
{"model": "Model C", "price": "unknown", "weight_kg": 1.1, "battery_hours": 12}
```

That is correct: the price was not in the notes. Then you ask for the same data as a table with the same columns, and paste it into a spreadsheet. You count five rows, and you check two values against the notes. Done.

If Model C's price had come back as 49,000, you would know it was invented, because the notes never gave one.

## Structured outputs in code

When you call an AI model from code, many APIs can force the answer to match a *schema*, a written description of the exact fields and types you expect. This feature is called **structured outputs**. You will use it when working with Python and AI APIs. In code, a missing number is usually written as `null`, JSON's empty value, rather than the text "unknown", so the field keeps the right type. In a chat app, clear instructions and checks do the same job.

## Try it

1. Paste a short paragraph describing three or four products into an assistant.
2. Ask for a table with columns you name, one row per product, and "unknown" for missing values.
3. Paste the table into Google Sheets or Microsoft Excel and check that each value sits in the right column.
4. Ask for the same data as JSON with fixed keys, and check that no value was invented.

There is nothing to clean up.

## Common mistakes

- **Saying "compare them" and hoping for a table.** Name the columns.
- **Leaving out the missing-value rule.** The model will often guess.
- **Changing the column names each time.** Your spreadsheet and automations break.
- **Trusting tidy output without counting rows.**

## Key terms

- **Structured output**: an answer with a fixed shape, such as a table or JSON with set keys.
- **Markdown table**: a simple text table that chat apps display as rows and columns.
- **JSON**: a plain-text data format with named fields, read by code and automations.
- **Key**: the name of a field in JSON, such as "price".
- **Schema**: a description of the exact fields and types an answer must have.
