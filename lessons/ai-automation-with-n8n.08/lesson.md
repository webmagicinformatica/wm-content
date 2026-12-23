# Edit Fields, If, Switch and Filter: shaping and routing data

Your contact form collects requests about billing, technical problems and everything else. Billing questions should go to finance, technical ones to support, and the rest to a shared inbox. Some people submit the form with an empty message, and those should not go anywhere. This is the everyday work of **shaping** data (making each item clean and tidy) and **routing** it (sending each item down the right path). In n8n four nodes do most of it: **Edit Fields (Set)**, **If**, **Switch** and **Filter**.

## Edit Fields (Set): shape each item

The **Edit Fields** node (also listed as Set) builds the fields an item should have. For each field you give a **name**, a **type** (such as string, number or boolean) and a **value**, fixed or an expression.

Typical uses:

- **Add** a field: `received_at` = `{{ $now.toISO() }}`.
- **Clean** a field: `email` = `{{ $json.email.trim().toLowerCase() }}`.
- **Rename** a field: create `customer_name` with the value of `name`, and leave `name` out.
- **Keep only some fields**: list just the ones you want.

By default the node outputs **only the fields you set**. That gives clean items with no leftovers. If you want to keep all the incoming fields as well, turn on the option **Include Other Input Fields**. Clean items make every later step easier to read, and they keep data you don't need out of your records.

## If: two paths

The **If** node checks a condition for each item and sends it to one of two outputs: **true** or **false**. A condition has three parts: a value (usually an expression), a **comparison** and, where needed, a second value. For example: `{{ $json.message }}` **is not empty**.

You can add several conditions and join them with **AND** (all must match) or **OR** (any can match). Both outputs can connect to further nodes, or you can leave the false output unconnected, and those items simply stop there.

## Switch: many paths

The **Switch** node is for more than two paths. In **Rules** mode you add one rule per output, for example:

| Rule | Output |
|---|---|
| `{{ $json.topic }}` is equal to `Billing` | Billing |
| `{{ $json.topic }}` is equal to `Technical` | Technical |

Turn on **Rename Output** in a rule to give the output a readable name. For items that match no rule, the **Fallback Output** option decides: **None** (the default) drops them, **Extra Output** sends them to an extra output that you can rename, for example to "Other". By default an item goes to the first rule it matches; an option can send it to every matching output instead.

## Filter: keep or drop

The **Filter** node has one output. Items that meet the conditions pass; the others are **dropped**. Use it when you don't need to do anything with the items that fail, for example "only orders above 1,000 rupees" or "only messages that aren't empty".

## Choosing between them

| You need | Use |
|---|---|
| Two different actions, yes or no | **If** |
| Three or more paths by a value such as category or country | **Switch** |
| Just to remove items you don't want | **Filter** |
| To build or tidy the fields themselves | **Edit Fields** |

## Condition types

Conditions are grouped by data type, and each type has its own comparisons:

- **String** (text): is equal to, contains, starts with, is empty, is not empty, and more. An **Ignore Case** option treats `billing` and `Billing` the same.
- **Number**: is equal to, is greater than, is less than.
- **Date & Time**: is after, is before.
- **Boolean**: is true, is false.

n8n checks that the value has the type you chose. A number that arrives as text, such as `"1499"` from a form, can fail a Number comparison. Turn on **Convert types where required** and n8n converts it for you. If it can't, you see an error that tells you which value was the wrong type.

To check the **length** of a text, compare a number: `{{ $json.message.length }}` with Number **is greater than or equal to** `10`.

## Bringing paths back together

When two paths need to continue as one, the **Merge** node joins them. You will use it more when we look at sub-workflows.

## Worked example: the request desk

1. **Edit Fields** builds clean fields: name (trimmed), email (lower case), topic, message and received_at.
2. **If** checks that the message is at least 10 characters. Short messages go to the false output and stop.
3. **Switch** on `topic`: Billing, Technical, and a fallback output for everything else.

Three requests go in: a billing question, a technical problem and a two-word message. The first reaches the Billing output, the second the Technical output, and the third stops at the If node.

## Try it

1. Create a workflow `Routing test` with a **Manual Trigger**.
2. Add **Edit Fields** with a field `topic` = `Technical`.
3. Add a **Switch** with two rules, `{{ $json.topic }}` is equal to `Billing` and is equal to `Technical`, and set **Fallback Output** to **Extra Output**.
4. Run it and see which output the item takes. Change `topic` to `Sales` and run again: it takes the fallback output.
5. Clean up: delete the `Routing test` workflow.

## Common mistakes

- **Forgetting the fallback output.** With None, items that match no rule disappear without a trace.
- **Case differences.** `technical` is not equal to `Technical` unless you turn on Ignore Case.
- **Text that looks like a number.** Turn on Convert types where required.
- **Using If when nothing happens on the false side.** A Filter is clearer.
- **Losing fields in Edit Fields.** Only the fields you set are kept unless you include the other input fields.

## Key terms

- **Edit Fields (Set)**: builds, cleans and renames the fields of each item.
- **If**: two outputs, true and false.
- **Switch**: many outputs by rules, with an optional fallback output.
- **Filter**: keeps matching items and drops the rest.
- **Condition**: a value, a comparison and, where needed, a second value.
- **Merge**: joins two paths into one.
