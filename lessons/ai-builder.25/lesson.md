# Workflow patterns: chaining, routing and parallel calls

A support inbox gets refund requests, delivery questions and product questions all mixed together. One giant prompt that handles everything gets long, slow and hard to fix: a change for refunds breaks delivery answers. Three simple patterns split the work into smaller model calls that your code controls: **chaining**, **routing** and **parallelisation**.

## Chaining

A **chain** runs fixed steps in sequence, with a check between them. For example: extract the order id from the message, check it matches the format `TM-` plus five digits, then look up the order, then draft a reply with the order details. If a check fails, the chain stops or takes a fallback path instead of passing a bad value along. This is the same chaining you use for prompts, applied to the whole request.

## Routing

**Routing** classifies the input first, then sends it to a specialised handler:

- a **returns** prompt with the returns policy and the refund tools;
- a **delivery** prompt with the order and courier tools;
- a **product** prompt with the help-centre search;
- an **other** lane that hands over to a person.

Each lane has a shorter, more focused prompt, its own tools and even its own model. A refund lane might use a larger model because mistakes cost money, while product questions use a small fast one.

The router itself is a classification task, and **a small model can often do it**. Ask for structured output (a JSON object with a `lane` field limited to the allowed values), validate it, and send anything unexpected to "other". Measure the router on your golden set like any other step: a wrong route sends the question to a lane that can't answer it.

## Parallelisation by sectioning

Some tasks split into **independent parts** that don't need each other's results. To decide whether a return is allowed, you might:

1. check the **policy** window for the item category,
2. check the **order** status and delivery date,
3. check **stock** for an exchange.

Run the three checks **at the same time** and combine the results in code. The total time is roughly the slowest check, not the sum of all three. Each check also gets a small, focused prompt, which is easier to get right.

## Parallelisation by voting

**Voting** asks the same question several times, or with several different prompts, and takes the majority. Use it for risky yes/no decisions, such as "does this message contain a threat?" or "is this refund request within policy?" Three votes cost three calls, so keep voting for the decisions where an error is expensive, and decide in advance what happens on a split vote (for example, send to a person).

## Running calls in parallel with asyncio

In Python, `asyncio` runs several network calls at once:

```python
import asyncio

async def check_return(order_id: str, category: str) -> dict:
    results = await asyncio.gather(
        check_policy(category),
        check_order(order_id),
        check_stock(category),
        return_exceptions=True,
    )
    names = ["policy", "order", "stock"]
    out = {}
    for name, r in zip(names, results):
        out[name] = {"ok": False, "error": str(r)} if isinstance(r, Exception) else r
    return out
```

`return_exceptions=True` matters: without it, `gather` raises the first exception, and the results of the other checks are lost to your code (the other checks aren't cancelled; they keep running in the background). **Handle partial failures** explicitly: if the stock check fails, you can still answer about the refund, and say that exchange stock is unknown. Set a timeout for each call so one slow check doesn't hold up the reply.

## Why these patterns are easy to test

In every pattern here the **paths are in your code**. You can test the router on its own with a list of labelled messages, test each lane with its own golden cases, and test the combination logic with fake check results. When something goes wrong, the trace shows which step failed.

## Try it

1. Write 15 short support messages and label each with the right lane: returns, delivery, product or other.
2. Ask a small model to classify each one into exactly one of those values, as JSON.
3. Count how many it got right, and read the mistakes.
4. Write a function that runs two independent checks with `asyncio.gather` and prints how long the pair took compared with running them one after the other.

## Common mistakes

- One giant prompt for every kind of question.
- A router without an "other" lane, so unexpected messages are forced into the wrong one.
- Parallel calls without `return_exceptions` or timeouts, so one failure breaks the whole reply.
- Voting on every decision, which multiplies cost for little gain.

## Key terms

- **Chaining**: fixed steps in sequence with checks between them.
- **Routing**: classifying the input and sending it to a specialised handler.
- **Sectioning**: splitting a task into independent parts that run at the same time.
- **Voting**: asking several times and taking the majority answer.
