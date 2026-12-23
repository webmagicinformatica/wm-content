# Items and JSON: how data moves between nodes

Three customers fill in your contact form on the same morning. One asks about an invoice, one reports a login problem and one wants a demo. In n8n, those three replies travel through your workflow as three separate **items**. If you can read items, you can understand almost everything a workflow does, and you can find out quickly why a step did something unexpected.

## JSON in plain words

n8n describes data in **JSON**, a common text format for structured data. JSON is a set of **field names** and **values**:

```json
{
  "name": "Asha Rao",
  "email": "asha@example.com",
  "topic": "Billing",
  "urgent": false,
  "order_total": 1499,
  "tags": ["invoice", "refund"],
  "address": { "city": "Pune", "country": "India" }
}
```

- A **field** has a name in quotes, a colon and a value.
- A value can be **text** (in quotes), a **number**, **true or false**, a **list** in square brackets, or a **nested object** in curly brackets, which is a group of fields inside a field.
- Field names are case-sensitive: `email` and `Email` are different fields.

You never have to type JSON to use n8n, but you will read it often.

## Items: one record each

An **item** is one record: one form reply, one email, one row from a sheet, one order. Nodes pass a **list of items** to the next node. Most nodes then **run once for each item**. If an Edit Fields node receives three items, it builds its fields three times, once per item, and outputs three items.

This has a useful side effect. You design a step for a single record, and n8n repeats it for as many records as arrive.

## One in, many out

The number of items can change along the way:

| What happens | Items in | Items out |
|---|---|---|
| A form submission starts the workflow | none | 1 |
| A Google Sheets node reads a sheet with 20 rows | 1 | 20 |
| An email node then runs for each row | 20 | 20 emails sent |
| A Filter node drops rows marked done | 20 | perhaps 12 |

Watch for this multiplication. If a node that sends a message runs after a node that returned 20 items, you get 20 messages. Always look at the item count on the connection or in the output panel before you add a step that sends, saves or charges something.

## Three views of the same data

Open any node and you see an **input** panel on the left and an **output** panel on the right. Each can show the items in three views:

- **Table**: one row per item and one column per field. Best for scanning many items.
- **JSON**: the raw data. Best for nested fields and lists.
- **Schema**: the field names and their types, without every value. Best for finding a field to use.

The data is the same in all three. Switch views to whatever makes the question easier to answer.

## Pinning data while you build

Each test run of a form or an email trigger needs a new submission or a new email. That gets slow. **Pinning** saves a node's current output so that later test runs reuse it:

1. Run the node once so it has output.
2. In the output panel, select the **Pin data** icon. A banner says the data is pinned.
3. Build and test the next nodes as often as you like. The pinned node does not fetch new data.
4. Select **Unpin** in the banner when you want fresh data again.

Pinned data is only for building and testing. Production runs always use real data. Avoid pinning real customer details in a workflow you will share; use test values instead.

## Mapping fields by dragging

To use a field in a later node, you do not have to type its name. Drag the field from the input panel (in any view) and drop it into a parameter of the node. n8n writes a small **expression** for you, such as `{{ $json.email }}`, and shows a preview of the value. Expressions get their own topic shortly.

## Worked example: three requests

Your form trigger outputs three items:

| name | email | topic |
|---|---|---|
| Asha Rao | asha@example.com | Billing |
| Ben Okafor | ben@example.com | Technical |
| Chen Li | chen@example.com | Other |

You add an Edit Fields node and drag `name` into a new field called `greeting`, then type `Hello ` in front of it. The node runs three times and outputs three items: "Hello Asha Rao", "Hello Ben Okafor" and "Hello Chen Li". You did not set up a loop. n8n handled each item in turn.

## Try it

1. Open your `Hello n8n` workflow, or create a new workflow with a **Manual Trigger**.
2. Add an **Edit Fields (Set)** node. Add a field `name` with the value `Asha Rao` and a field `topic` with the value `Billing`.
3. Select **Execute workflow**, open the Edit Fields node and switch its output between **Table**, **JSON** and **Schema**.
4. Select the **Pin data** icon in the output panel, then run the workflow again and notice the banner.
5. Clean up: select **Unpin**, and delete any test workflow you created that you don't need.

## Common mistakes

- **Expecting one run when many items arrive.** A node after a 20-row sheet runs 20 times, so a "send email" step sends 20 emails.
- **Forgetting that data is pinned.** If your test results never change, check for the "pinned" banner.
- **Mixing up field name case.** `Email` and `email` are different fields.
- **Pinning real personal data** in a workflow you later export or share.

## Key terms

- **JSON**: a text format of field names and values.
- **Item**: one record passed between nodes.
- **Input and output panels**: the data a node received and the data it produced.
- **Table, JSON and Schema views**: three ways to look at the same items.
- **Pinning**: saving a node's output to reuse while you build.
- **Mapping**: dragging a field from the input into a node's parameter.
