# Designing good tools for AI agents: names, descriptions, inputs and errors

An agent has a tool called `query` with one free-text argument and a description that says "Runs a query." A customer asks where their parcel is, and the agent calls `query("parcel")`, gets back 4,000 lines of JSON, and answers with the wrong order. The model wasn't careless. It chose from what it could see, and what it could see was vague. Tool design is prompt design: the name, description and schema are the only things the model knows about your tool.

## Write tools like documentation for a new colleague

The model picks a tool from its **name**, its **description** and its **input schema**. Write them the way you'd explain the tool to a new colleague on their first day:

- **Name**: a verb and an object, specific to the task: `get_order_status`, `search_help_center`, `propose_refund`. Not `query`, `do_action` or `api_call`.
- **Description**: what it does, **when to use it**, when **not** to use it, and what it returns. "Look up the status and delivery date of one TrailMart order. Use it when the customer gives an order id. Don't use it for general delivery questions; use search_help_center for those."

## Fewer, task-shaped tools

It is tempting to expose every endpoint of your API as a tool. Five thin wrappers (`get_customer`, `list_orders`, `get_order`, `get_shipment`, `get_courier_event`) force the model to plan a multi-step sequence for a simple question, and each step is a chance to go wrong. One **task-shaped** tool, `get_order_status(order_id)`, does those lookups in code and returns the answer the model needs. Fewer tools also mean shorter prompts and fewer wrong choices.

## Tight inputs

Make the schema do the checking:

- mark **required** fields;
- use **enums** for fixed choices (`"reason": {"enum": ["damaged", "wrong_item", "changed_mind"]}`);
- give **formats and patterns** (`"pattern": "^TM-\\d{5}$"`), number ranges and an **example** in the description;
- forbid extra fields (`"additionalProperties": false`).

Then validate in code before running, and reject anything that doesn't match. A tight schema prevents most bad calls; validation catches the rest.

## Useful outputs

Return **only what the model needs**, in a compact, readable form:

```json
{"order_id": "TM-48213", "status": "shipped", "carrier": "TrailPost Couriers", "eta": "2026-12-28", "items": 2}
```

Not the full database row with forty internal fields. Large outputs cost tokens, push important context out of the window and make the model more likely to pick the wrong detail. Include **ids** the model can reuse in the next call. For lists, **paginate or truncate** ("first 5 of 37 results; ask with page=2 for more").

(The carrier is part of TrailMart's fictional data.)

## Helpful errors

When a call fails, say **what went wrong and how to fix it**: "Order id must look like TM-12345 (TM, a dash, five digits). You sent 'TM48213'." The model can correct itself on the next step. "Error 400" or a stack trace teaches it nothing.

## Separate reads from writes

Split tools that **read** (`get_order_status`, `search_help_center`) from tools that **change things** (`propose_refund`, `send_email`). Mark which write tools need **approval**, and make them propose an action rather than perform it. That lets you give an agent read tools freely while keeping writes behind limits and a person's decision.

## A worked example

| Bad | Good |
|---|---|
| `query(text)` | `get_order_status(order_id)` |
| "Runs a query." | "Look up the status and delivery date of one order. Use when the customer gives an order id like TM-48213." |
| Free-text input | `order_id` required, pattern `^TM-\d{5}$` |
| Whole database row | Five fields with the order id |
| "Error 400" | "Order id must look like TM-12345." |

With the bad version, the model calls `query` for a returns-policy question and guesses. With the good version, it calls `get_order_status` only for order questions and the help-centre search for policy questions. Measure this on your golden set: tool-choice accuracy is a number you can track.

## Try it

1. Write down every tool your agent has today, with its name and description.
2. Rewrite each description to say when to use it and when not to.
3. Tighten one schema with a required field, an enum or a pattern.
4. Cut one tool's output down to the fields the model actually uses.
5. Run ten questions and count how often the right tool was chosen, before and after.

## Common mistakes

- Vague names such as `query` or `run`.
- One tool per API endpoint instead of one per task.
- Free-text inputs where an enum or pattern would do.
- Returning huge JSON blobs.
- Errors that say only "failed".
- Write tools that act immediately without approval.

## Key terms

- **Task-shaped tool**: a tool that does one whole job the model needs, not one raw API call.
- **Input schema**: the JSON Schema that describes and limits a tool's arguments.
- **Tool-choice accuracy**: how often the agent picks the right tool for a case.
- **Write tool**: a tool that changes data or sends something, usually needing limits or approval.
