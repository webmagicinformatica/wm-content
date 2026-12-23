# Expressions: using data from earlier nodes

A new request arrives from your contact form, and you want the notification to say "New Billing request from Asha, received 2026-12-22". Asha's name, the topic and the date change every time, so you can't type them in. You need the node to fill them in from the data. In n8n you do that with an **expression**: a small formula inside a node's field that n8n replaces with a real value when the node runs.

## Fixed values and expressions

Every parameter in a node can hold either:

- a **fixed value**: text you type, used the same way every time, such as `Billing team`;
- an **expression**: a formula between double curly brackets, `{{ }}`, that n8n works out for each item.

To switch a field, hover over it and choose **Expression** instead of **Fixed** (or start typing `{{`). The field turns into an expression editor. You can mix plain text and expressions in one field:

```
New {{ $json.topic }} request from {{ $json.name }}
```

For the item `{ "topic": "Billing", "name": "Asha" }` this becomes "New Billing request from Asha".

## Reading fields

| Expression | What it gives you |
|---|---|
| `{{ $json.email }}` | The `email` field of the **current item**, from the node just before this one |
| `{{ $json.address.city }}` | A nested field: `city` inside `address` |
| `{{ $('Form').item.json.name }}` | The `name` field from an **earlier node called Form**, for the matching item |

`$json` always means "the item this node is working on now". It only sees the output of the node directly before. When you need a value from further back, for example the original form answers after several other nodes have changed the data, name the node: `$('Form').item.json.name`. The name in quotes must match the node's name on the canvas exactly, including capital letters and spaces. That is a good reason to give nodes short, clear names.

The easiest way to get these right is to **drag** a field from the input panel into the field. n8n writes the expression for you.

## Built-in values

n8n also gives you some ready-made values:

- `{{ $now }}`: the current date and time, in the workflow's time zone. Format it with `toFormat`, for example `{{ $now.toFormat('yyyy-MM-dd') }}` gives `2026-12-22`, and `{{ $now.toISO() }}` gives a full date and time in a standard format.
- `{{ $execution.id }}`: the ID of this run, handy for finding it later in the Executions list.
- `{{ $workflow.name }}`: the workflow's name.

## Small transformations

You can tidy a value as you insert it:

| Expression | Example result |
|---|---|
| `{{ $json.topic.toUpperCase() }}` | `BILLING` |
| `{{ $json.email.trim() }}` | the email without spaces at the start or end |
| `{{ $json.name.split(' ')[0] }}` | `Asha` from `Asha Rao`: the first word |
| `{{ $json.phone ?? 'unknown' }}` | the phone number, or `unknown` when the field is missing |

The `??` part gives a **default value**. If the field on the left is missing or null (it has no value at all), the value on the right is used instead. A field that holds empty text is not replaced. This stops messages that say "Phone: undefined".

## The live preview and errors

Under an expression field, n8n shows a **preview of the result** for the current item. Read it every time. Common signs of trouble:

- The preview is empty or shows `undefined`: the field name is misspelled, has different capital letters, or doesn't exist on this item.
- A red message says the referenced node hasn't been executed: run the earlier nodes first (or pin their data), so there is data to read.
- A red syntax error: often a missing bracket or a full stop at the end.

## When an expression gets too long

If an expression grows to a whole line of brackets, split the work. Use an **Edit Fields** node to build values step by step: one field for the first name, one for the formatted date, one for the topic in capitals. Then the message node uses those simple fields. This is easier to read and to fix. The Code node can do more, but you won't need it for everyday mapping.

## Worked example

Input item from the Form node: `{ "name": "Asha Rao", "email": " Asha@Example.com ", "topic": "Billing" }`.

In a later node, the subject field is:

```
New {{ $('Form').item.json.topic }} request from {{ $('Form').item.json.name.split(' ')[0] }} on {{ $now.toFormat('yyyy-MM-dd') }}
```

Preview: "New Billing request from Asha on 2026-12-22". A second field, `{{ $json.email.trim().toLowerCase() }}`, gives `asha@example.com`.

## Try it

1. Open your `Hello n8n` workflow.
2. In the Edit Fields node, add a field `run_info` and switch it to **Expression**.
3. Type `Run {{ $execution.id }} of {{ $workflow.name }}` and look at the preview.
4. Add a field `first_word` with the expression `{{ $workflow.name.split(' ')[0] }}`. The preview shows `Hello`, the first word of the workflow name.
5. Clean up: remove the two test fields, so `Hello n8n` is as it was.

## Common mistakes

- **Typing a value with `{{ }}` in Fixed mode.** It appears as plain text. Switch to Expression.
- **A node name that doesn't match.** `$('form')` is not `$('Form')`. Rename nodes before you reference them, not after.
- **Using `$json` for data from far back.** `$json` only sees the node just before.
- **No default for optional fields.** Use `?? 'unknown'` so messages never say "undefined".
- **Ignoring the preview.** It tells you the result before you run anything.

## Key terms

- **Expression**: a formula between `{{ }}` that n8n fills in for each item.
- **`$json`**: the current item's data from the previous node.
- **`$('Node name').item.json`**: data from a named earlier node.
- **`$now`**: the current date and time.
- **Default value (`??`)**: a fallback used when a field is missing.
