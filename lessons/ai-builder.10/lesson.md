# Prompt chaining: split one big prompt into reliable steps

The support team asks for one feature: read a customer email, work out what it's about, find the order details, and draft a polite reply that follows policy. The first version is one long prompt that does all of it at once. It works on the demo emails. Then a draft reply quotes an order number the customer never wrote, and nobody can tell whether the model misread the email, misclassified it, or simply made the number up while writing.

When one prompt does four jobs, it fails in ways that are hard to see and hard to fix.

## What a chain is

A **prompt chain** splits a task into steps. Each step:

- has **one job**;
- takes a **clear input** (the email, or the previous step's output);
- returns a **structured output** (JSON validated against a schema, or a short, checkable text).

For a customer email, a typical chain is:

1. **Classify**: category and priority (structured).
2. **Extract**: order id, item and problem (structured).
3. **Draft**: a reply using the extracted facts and the policy text.
4. **Review**: check tone and policy before anyone sends it.

## Gates between steps

The power of a chain is what you put **between** the steps. A **gate** is a check, usually in plain code, that stops bad output from flowing on:

- Is the JSON valid against the schema?
- Does the order id match `TM-` and five digits, and does it appear in the email (or in the order system)?
- Is the category one this chain handles, or should it go to a human?
- Is the draft under the length limit, and does it avoid promises the policy doesn't make?

When a gate fails, the chain **stops with a clear message** (or takes a defined fallback, such as handing the email to a person). It never passes a guess to the next step.

## Benefits and costs

| Benefits | Costs |
|---|---|
| Each step can be **tested alone** with its own examples | **More calls**: more tokens in total |
| Each step can use a **different model**: a small, cheap one to classify, a larger one to draft | **More latency**: steps run one after another |
| Steps can be **cached** (the same email is classified once) | More code to maintain |
| A failure points to **one step** | |

## When to chain, and when not

Chain when the task has **distinct stages**, or when a **check between stages adds value**: extracting facts before writing about them, or validating an id before using it.

Don't chain simple tasks a single prompt does well. Translating one sentence, or answering a short FAQ question from one passage, gains nothing from three calls except cost and latency. Start with one prompt, measure it, and split it only where it fails.

## Log every step

For every run, log each step's **input, output, model, latency and gate result**, with one run id that ties them together. When the output is wrong, the log shows which step went wrong first: the classifier said `product` when the email was about delivery, or the extractor returned a number the email didn't contain.

## Worked example: one email, one failing gate

Email: "Hello, the stove I ordered last week (TM-4821) doesn't light. Can I get a replacement?"

```python
def handle_email(email: str) -> str:
    triage = classify(email)                       # step 1: structured
    if triage.category not in {"returns", "delivery", "product"}:
        raise ChainStopped(f"category {triage.category}: send to a human")

    details = extract(email)                       # step 2: structured
    if details.order_id and details.order_id not in email:
        raise ChainStopped("order id not found in the email")
    if details.order_id and not ORDER_ID.match(details.order_id):
        raise ChainStopped(f"order id {details.order_id} is not TM- and 5 digits")

    return draft_reply(email, triage, details)     # step 3: text
```

Step 1 returns `product`, `normal`. Step 2 extracts `TM-4821`. The second gate passes (the id is in the email), but the third fails: four digits, not five. The chain stops with "order id TM-4821 is not TM- and 5 digits", and the support agent asks the customer to check the number. No reply was drafted around a wrong order, and the log shows exactly where and why the chain stopped.

## Try it

1. Take a task you now do with one long prompt.
2. Write down its stages, and for each one the input and the output you want.
3. For each pair of steps, write one gate you could check in code.
4. Decide which steps could use a smaller model. Nothing to clean up.

## Common mistakes

- Passing free text between steps instead of structured output.
- Chains with no gates, which only spread a mistake across more calls.
- Chaining a simple task and paying three times for no gain.
- Logging only the final answer, so you can't find the step that failed.
- Letting a failed gate fall through to the next step with a default value that looks real.

## Key terms

- **Prompt chain**: a sequence of model calls, each with one job, where outputs feed later steps.
- **Gate**: a check between steps that stops or redirects bad output.
- **Run id**: one identifier that links all the steps of one chain run in the logs.
