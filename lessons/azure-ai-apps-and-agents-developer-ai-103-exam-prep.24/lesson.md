# Orchestrating several models: the model router, cascades and hybrid LLM and rules engines

The bike shop's support app sends every message to the same model: "what time do you open?" costs as much as a multi-step warranty dispute. Worse, the model once approved a refund on an order delivered four months ago. Two ideas fix both problems. **Use the right model for each request**, and **let deterministic rules, not the model, decide what must always hold**.

## The model router

The **model router** in Microsoft Foundry is a **single deployment** that looks at each prompt and sends it to one of several underlying chat models. Your app calls it like any other deployment, using its deployment name as the model.

- A **routing mode** sets the priority: **Balanced** (the default) picks the cheapest model within a small quality range of the best, **Quality** picks the best model whatever it costs, and **Cost** accepts a wider quality range to save more.
- Simple prompts tend to go to smaller, cheaper models; harder ones to larger or reasoning models.
- Each response's `model` field names the underlying model that answered, so you can see the routing in traces and evaluations.

Use it when your traffic is mixed and you don't want to write routing logic yourself. Check the current documentation for the models it can route to and the regions where it is available.

## Cascades

A **cascade** is routing you control. You try a **small model first** and **escalate** to a larger one only when the first answer fails a check:

1. The small model answers, with structured output that includes the fields you need.
2. Your code **validates** the answer: does it match the schema, cite a source, stay within limits, or report enough confidence?
3. If it fails, the same request goes to a larger or reasoning model.

Most requests stop at step one, so the average cost drops, while hard requests still get a strong model. The validation step is what makes a cascade safe: without it you only save money.

## Specialist models in one flow

One request can use several models, each doing the job it is best at:

| Step | Model type | Example |
|---|---|---|
| Retrieve | **Embedding model** | text-embedding-3-small turns the question into a vector for search |
| Classify | **Small model** | label the message as order, policy, repair or other |
| Plan | **Reasoning model** | work out the steps for a complex warranty case |
| Generate | **Image model** | draw a diagram for a repair guide |

Each model is picked for its job, so you don't pay reasoning-model prices just to label a message.

## Hybrid LLM and rules engines

Some things must **always** hold: a refund limit, an eligibility window, a compliance rule. A model can follow such rules most of the time. A rules engine, or plain code, follows them every time. A **hybrid** design splits the work:

- the **model** handles language and judgement: understanding the customer, extracting the order id, proposing a decision with a reason;
- **deterministic rules** check that proposal **before any action fires**, and either allow it, reject it, or send it to a person.

The rules don't need to understand language: they only check fields the model extracted, such as the order id and the amount.

## A worked example

The shop's agent reads a refund request and proposes a decision as structured output: `{"decision": "refund", "order_id": "A1002", "amount": 80, "reason": "..."}`. Before the refund tool runs, code checks it:

```python
from datetime import date

def check_refund(proposal, order):
    problems = []
    if (date.today() - order["delivered"]).days > 30:
        problems.append("outside the 30-day return window")
    if proposal["amount"] > order["total"]:
        problems.append("amount is more than the order total")
    if proposal["amount"] > 100:
        problems.append("needs a manager's approval")
    return problems
```

An empty list means the refund goes ahead. Otherwise the agent explains the problem to the customer or hands the case to staff. The four-month-old order is now rejected by the date rule, however convincing the customer's message is. The limits here are the shop's own illustrative values.

## Fallbacks and gateways

Models fail too: rate limits (HTTP 429), timeouts and regional outages.

- **Fallbacks**: on an error or a 429, retry after the `retry-after` time, then try another deployment of a similar model, possibly in another region.
- **An AI gateway** such as **Azure API Management** sits in front of several deployments. It can load-balance between them, enforce token limits per app or team, and record token use, so you meter cost in one place.

## Measure every route

Each route is a design decision, so measure it:

- **Evaluations**: run the same evaluation set through each route and compare quality scores.
- **Traces**: each model span records the model and its tokens, so you can compare cost and latency per route.

A cascade that saves money but drops groundedness is not a saving.

## Try it

1. Write ten support messages, from trivial to complex.
2. Send each to a small model and to a larger model, and note which answers differ in quality.
3. Write one validation rule that would have caught the small model's worst answer.
4. Write a `check_refund`-style rule function for a decision in your own app.
5. Nothing new was created in Azure, so there is nothing to clean up.

## Exam tips

- "One deployment that picks a model per prompt" points to the **model router**.
- "Try a cheap model first and escalate when a check fails" is a **cascade**.
- "A rule must always hold, whatever the model says" points to **deterministic rules** that check the model's output before action.
- "Spread load across deployments and meter tokens centrally" points to an **AI gateway** such as **Azure API Management**.
- Compare routes with **evaluations and traces**, not opinions.

## Key terms

- **Model router**: a Foundry deployment that routes each prompt to an underlying model.
- **Routing mode**: the router's priority: Balanced (default), Quality or Cost.
- **Cascade**: trying a smaller model first and escalating on failed validation.
- **Hybrid engine**: a model for language and judgement, rules for what must always hold.
- **AI gateway**: a proxy in front of model deployments for load balancing, limits and metering.
