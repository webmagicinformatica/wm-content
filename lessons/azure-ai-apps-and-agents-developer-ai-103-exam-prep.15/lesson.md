# Workflows and multistep reasoning pipelines: chaining, routing and tool-augmented flows

The bike shop gets two hundred emails a day. Some ask about orders, some report faults, some want refunds, and a few are spam. One giant prompt that reads an email, classifies it, looks up the order, checks the policy and drafts a reply works in a demo and fails in production: when the answer is wrong, you can't tell which part went wrong. A **workflow** splits the job into small steps, each with one purpose, and puts ordinary code between them.

## Prompt chaining

**Chaining** runs steps in a fixed order, each using the previous step's output:

1. **Extract**: pull the order number, product and request from the email as structured JSON.
2. **Classify**: decide the request type from the extracted fields.
3. **Draft**: write a reply using the extracted facts and the right policy.

Between steps, add **checks** in code: is the order number in the right format? Is the request type one of the allowed values? If a check fails, stop or retry that step, instead of passing bad data down the chain. Each step has a short prompt you can test and improve on its own.

## Routing

A **router** is a cheap first step that decides where each request goes. A small model, or even a keyword rule, labels the email, and your code sends it to the right prompt, model or tool:

- order questions go to a flow that calls the order system;
- technical faults go to a larger model with the repair guides;
- spam is dropped without spending more tokens.

Routing saves money because the expensive model only sees the requests that need it.

## Tool-augmented flows

In a **tool-augmented** step the model calls a tool in the middle of its work: a search over your documents, a calculator, or an API such as the order system. You expose tools with function calling, the model asks for a call, your code runs it and returns the result, and the model continues. Tools give the model facts and exact arithmetic it can't produce reliably on its own.

## Parallel steps and evaluator-optimizer loops

- **Parallel and aggregate**: run independent steps at the same time, for example checking a reply for tone, policy accuracy and safety in three separate calls, then combine the results. It is faster than running them one after another, and each check stays simple.
- **Evaluator-optimizer loop**: one step drafts, another step evaluates the draft against clear criteria, and the draft is revised until it passes or a maximum number of rounds is reached. Always set that maximum.

## Deterministic code around the model

The model is the least predictable part of the flow, so the code around it should be strict:

| Concern | What the code does |
|---|---|
| Validation | Check every model output against a schema or rule before the next step |
| Retries | Retry a failed step a limited number of times, with backoff for rate limits |
| Timeouts | Give each call a time limit, so one slow step doesn't hang the flow |
| Fallbacks | Use a simpler answer, another model, or a human when a step keeps failing |
| Logging | Record each step's input, output, tokens and time for tracing |

## A worked example

```python
def handle(email):
    label = classify(email)                  # small model, one word
    if label == "SPAM":
        return None
    facts = extract(email)                   # structured output, validated
    if label == "ORDER":
        facts["status"] = get_order_status(facts["order_id"])   # tool step
    draft = write_reply(email, facts)        # larger model
    for _ in range(2):                       # evaluator-optimizer, max 2 rounds
        verdict = review(draft, facts)
        if verdict["ok"]:
            break
        draft = write_reply(email, facts, feedback=verdict["notes"])
    return draft
```

Each function wraps one `responses.create` call or one ordinary function, so you can test, trace and evaluate each step on its own.

## Where to build it

- **Plain Python with the Responses API** for short, linear flows like the one above. You own the control flow and it is easy to read.
- **Microsoft Agent Framework workflows** when the flow has many steps or several agents, needs to survive restarts with checkpoints, or needs a human approval in the middle. Workflows are graphs of executors joined by edges, with built-in patterns such as sequential, concurrent and handoff. Foundry's visual workflows retired on 1 December 2026; Agent Framework is the code-first replacement.
- **Azure Logic Apps** when the AI step is part of a wider business process, such as reading a shared mailbox, calling a model, and updating a ticket in another system, with a visual designer and many connectors.

## Try it

1. Take `rag.py` from the RAG lab and add a router step in front of `answer()`: ask your `gpt-5.4-mini` deployment to reply with one word, `POLICY` or `OTHER`.
2. Send `POLICY` questions to `answer()`, and return a fixed reply for `OTHER`.
3. Add a check: if the label is not one of the two words, treat it as `OTHER`.
4. Try three questions, including an off-topic one, and confirm only policy questions reach the search step.
5. Nothing new was created in Azure, so there is nothing to clean up.

## Exam tips

- "Break a complex task into reliable steps" points to **prompt chaining** with checks between steps.
- "Send cheap requests to a cheap model" points to **routing**.
- "Draft, critique and revise" points to an **evaluator-optimizer loop** with a round limit.
- "Multi-agent or long-running flow with checkpoints and approvals" points to **Microsoft Agent Framework** workflows; "business process with connectors" points to **Azure Logic Apps**.
- Foundry's **visual workflows are retired**: don't pick them in a scenario answer.

## Key terms

- **Prompt chaining**: running model steps in sequence, each using the previous step's output.
- **Router**: a first step that classifies a request and sends it to the right path.
- **Tool-augmented flow**: a flow in which the model calls tools mid-task.
- **Evaluator-optimizer loop**: a draft-review-revise cycle with a stop condition.
- **Fallback**: the planned alternative when a step fails.
