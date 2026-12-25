# Context engineering: what goes into the context window, and in what order

A customer has been chatting with the support assistant for twenty minutes. The assistant now receives, on every turn: a long system prompt, eight tool definitions, ten help pages, every earlier message, and the full JSON of three order look-ups. The customer asks, "So can I return the blue one?" The answer comes back slowly, costs more than the last ten turns together, and talks about the wrong item. The model saw everything, and that was the problem.

## What the context window holds

The **context window** is everything the model sees on one call. On a typical call it holds:

- the **system prompt** (role, rules, format, examples);
- **tool definitions** (names, descriptions, parameter schemas);
- **retrieved documents** (help pages, policy text);
- the **conversation history** (earlier user and assistant turns);
- **tool results** (an order look-up, a search result);
- the **user's current message**.

Each model has a maximum context length, but fitting into it is not the goal. Every token costs money and time, and the important part can get buried among less relevant text, so the model may overlook it.

## Context engineering

**Context engineering** is choosing the smallest set of high-signal information the model needs *for this step*, and assembling it in a sensible order. For each piece, ask: would the answer be worse without it? If not, leave it out.

## Order matters

1. **Stable material first**: instructions, tool definitions, fixed reference text. This also lets prompt caching reuse the beginning of the prompt across calls.
2. **Material for this request next**: retrieved passages, relevant tool results, a summary of the conversation.
3. **The specific task and the question last**: the model reads the long documents first and then meets the question that uses them, rather than reading the question and then losing it under pages of text.

## Managing history

Conversation history grows on every turn and is resent every time. Manage it deliberately:

- **Keep recent turns verbatim**, for example the last four, so the model follows the thread.
- **Summarise older turns** into a few lines: what the customer wants, the order involved, what was already tried.
- **Drop tool results once they have been used**: the full JSON of an order look-up from ten turns ago can become one line ("Order TM-48213: delivered 3 December, two items").

## Just-in-time context

Instead of preloading everything that might be useful, let the model **fetch details when it needs them**, through tools or retrieval: a `get_order` tool instead of pasting all the customer's orders, a search over the help centre instead of pasting every page. The model's context then holds what this step needs, not what some step might need.

## Label every piece

Wrap each piece with a short label: its **source**, its **date** and its **type**.

```text
<document id="returns#2" title="Returns policy" section="Time limits" updated="2026-11-02">
You can return unused items within 30 days of delivery...
</document>
```

Labels let the model cite what it used ("see returns#2"), let it prefer the newer of two conflicting texts, and let you debug: when an answer is wrong, you can see exactly what the model was given. Log the assembled context (or at least the ids of what went in) for every call.

## Worked example: assembling one turn

The customer's 12th message: "So can I return the blue one?"

| Block | Before | After |
|---|---|---|
| System prompt | Full | Full (stable, first, cached) |
| Tool definitions | 8 tools | The 3 tools this assistant uses |
| History | 11 full turns | Summary of turns 1 to 7, turns 8 to 11 verbatim |
| Tool results | 3 full order JSONs | One line about order TM-48213 |
| Help pages | 10 pages | 3 returns passages, labelled with ids |
| Question | Last | Rewritten to "Can I return the blue rain jacket from order TM-48213?", last |

The context is a fraction of its earlier size, the answer is faster and cheaper, and it is about the right item, because the summary kept the fact that "the blue one" is the rain jacket.

## Try it

1. Take a long conversation with any assistant you use, or write one with eight turns.
2. List every block that would be in the context window on the last turn, with a rough size for each.
3. Mark each block: needed now, summarise, or drop.
4. Write the new context in order: stable first, request material next, question last, every piece labelled. Nothing to clean up.

## Common mistakes

- Filling the context because there is room, instead of because the step needs it.
- Putting the question first and the long documents after it.
- Keeping every tool result for the whole conversation.
- Unlabelled documents, so the model can't cite and you can't debug.
- A date or user name at the very top, which breaks prompt caching.

## Key terms

- **Context window**: everything the model receives on one call, up to its maximum length.
- **Context engineering**: choosing and ordering the information the model needs for one step.
- **Just-in-time context**: fetching details through tools or retrieval only when needed.
- **History summary**: a short replacement for older conversation turns.
