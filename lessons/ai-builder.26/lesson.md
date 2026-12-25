# Workflow patterns: orchestrator-workers and evaluator-optimizer

A customer writes one long, angry message: the tent arrived with a broken pole, the delivery was two days late, and they were charged twice. That's three problems in one message, and you don't know in advance how many a message will contain or which ones. Routing picks one lane, so it isn't enough. Two more patterns help: **orchestrator-workers**, where a model plans the subtasks at run time, and **evaluator-optimizer**, where one call checks and improves another's work.

## Orchestrator-workers

An **orchestrator** is a model call that reads the input and decides which subtasks are needed. Each subtask goes to a **worker**: another model call, often with its own focused prompt and tools. When the workers finish, a final step combines their results into one reply.

For the angry message, the orchestrator might return:

```json
{"subtasks": [
  {"type": "damaged_item", "detail": "broken tent pole"},
  {"type": "late_delivery", "detail": "arrived two days late"},
  {"type": "billing", "detail": "charged twice"}
]}
```

Your code then runs one worker per subtask (in parallel where they are independent), and a final call writes one reply that covers all three.

The difference from sectioning is **who decides the split**. In sectioning, the parts are fixed in your code: always policy, order and stock. In orchestrator-workers, the parts **depend on the input** and are chosen at run time. That makes it useful for messages, documents or research questions whose structure you can't predict.

Keep the orchestrator's output **structured** and **validated**: a list of subtasks with types from an allowed list. Unknown types go to a person.

## Evaluator-optimizer

In **evaluator-optimizer**, one call **drafts** and another **critiques** the draft against clear criteria. If the critique finds problems, the draft is revised with that feedback, and the loop repeats until the draft passes or a limit is reached.

For a support reply, the evaluator might check three policy rules:

1. The reply states the return window from the policy (30 days in TrailMart's fictional policy).
2. It does not promise a refund before the item is inspected.
3. It includes the order id.

The evaluator returns a verdict and the rules that failed. The optimizer revises with that feedback. Concrete criteria matter: "make it better" gives the model nothing to check, and the loop can go on changing words forever without improving anything. Policy rules, required facts and tone rules give it something to check and you something to measure.

Some of these checks don't need a model at all. "Includes the order id" is a string check in code, and code checks are faster, cheaper and exact. Use the model evaluator for the rules code can't check.

## Set limits

Both patterns make more calls than a single prompt, and both can grow:

- a **maximum number of subtasks** for the orchestrator (for example 5), with anything beyond that sent to a person;
- a **maximum number of revision rounds** for evaluator-optimizer (for example 2 or 3), after which you send the best draft for human review instead of looping on;
- a **budget per request** in tokens or cost, checked before every call.

Log the number of subtasks and rounds for every request. If most drafts need the full number of rounds, the drafting prompt is the problem.

## Cost and when to use them

These patterns cost more calls and more time. Use them where your evaluation shows a **measured quality gain**: run the golden set with and without the evaluator loop, and compare pass rates, latency and cost. If one well-written prompt passes as often, keep the single prompt.

## The bridge to agents

The orchestrator already decides steps at run time, based on the input. An agent goes one step further: it decides each next step based on the results of the previous ones, in a loop. That's the topic that follows.

## Try it

1. Write one customer message that contains two or three separate problems.
2. Ask a model to list the subtasks as JSON with a `type` from an allowed list.
3. Write a draft reply, then ask a second call to check it against three concrete rules and list any that fail.
4. Revise once with the feedback, and compare the two drafts against the rules yourself.

## Common mistakes

- Using orchestrator-workers when the parts are always the same (sectioning is simpler).
- Evaluator criteria such as "improve the tone" with no concrete rule.
- No round limit, so a draft is revised again and again.
- Adding the loop without measuring whether answers actually got better.

## Key terms

- **Orchestrator**: a model call that plans subtasks at run time.
- **Worker**: a model call that handles one subtask.
- **Evaluator-optimizer**: a loop where one call critiques and another revises until the output passes or a limit is hit.
- **Revision round**: one critique-and-revise cycle.
