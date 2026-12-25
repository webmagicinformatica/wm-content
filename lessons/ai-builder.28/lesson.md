# Making the agent loop safe: stopping, errors and budgets

Your agent works in the demo. Then a customer types an order id with a typo, the lookup throws an exception, and the whole request crashes. Another customer asks something the tools can't answer, and the agent calls the same search twenty times, spending tokens on every round. A minimal loop is not a safe loop. Here are the parts that make it safe to run: stop conditions, tool errors the model can learn from, argument checks, budgets and traces.

## Stop conditions

An agent loop needs more than one way to stop:

| Stop condition | Why |
|---|---|
| **Final answer** | The normal case: the model replies without a tool call |
| **Maximum steps** | Stops runaway loops, for example 6 model calls per request |
| **Token or cost budget** | Stops a long, expensive conversation even when each step looks fine |
| **Wall-clock deadline** | The user is waiting; after, say, 30 seconds a partial answer is better than none |
| **Repeated identical call** | The same tool with the same arguments twice in a row means the agent is stuck |

Every stop other than a final answer should end with a **clear message**, not silence: a partial answer, or a hand-off to a person ("I've passed this to our support team").

## Tool errors are information

When a tool fails, don't crash the loop. Return a **clear error message as the tool result**, and let the model decide what to do:

```python
def run_tool(name, args):
    try:
        return {"ok": True, "result": TOOLS[name](**args)}
    except OrderNotFound:
        return {"ok": False, "error": f"No order {args['order_id']}. Order ids look like TM-12345; ask the customer to check it."}
    except Exception as exc:
        return {"ok": False, "error": f"{name} failed: {type(exc).__name__}. Try again later or hand over to a person."}
```

A good error says **what went wrong and how to fix it**. Given "Order ids look like TM-12345", a model will often ask the customer for the right id, or correct an obvious typo, instead of giving up. A bare stack trace helps nobody and can leak internal details.

## Validate before you run

Check the arguments **before** a tool runs:

- Parse the JSON, and reject it if it doesn't match the schema (types, required fields, formats such as `^TM-\d{5}$`).
- Check **business rules** in code: may this user see this order? Is the refund amount within the limit?
- Refuse calls that break rules with an error result that explains why. The refusal is logged, and the model can tell the customer.

These checks belong in code, not in the prompt. A prompt can be ignored or overridden by a clever message; a check in code can't.

## Budgets

Set budgets **per request** (steps, tokens, time) and **per user** (tokens or actions per day). Check the budget **before** each model call, not after. When a budget is hit:

- stop the loop,
- return the best partial answer you have, or
- hand over to a person with a summary of what was tried.

Record which limit was hit. A spike in "step limit reached" is an early warning that a prompt or tool changed for the worse.

## Trace every step

For each step, write one record to a trace (for example one JSON line per event): the model's request, the tool name and arguments, the result or error, tokens used and time taken, plus a run id that ties them together. When a customer complains, the trace shows exactly what the agent saw and did. Traces also feed error analysis.

## Test with scenarios

Agents need **scenario tests**, not just answer checks. A scenario fixes the input and checks the behaviour:

- **Expected tool calls in order**: "Where is TM-48213?" → `get_order("TM-48213")`, then an answer.
- **Final state**: after a refund request, a pending action exists and no refund was made.
- **The runaway case**: a question no tool can answer must stop at the step limit with a hand-off message.
- **Error recovery**: a typo in the order id produces an error result and a request for the right id.

Use a fake model that returns scripted replies for fast unit tests, and run a few scenarios against the real model as part of your evaluation.

## Try it

1. Add a step counter and a maximum of 5 steps to your loop.
2. Make your order tool raise an error for unknown ids, and return the error as a tool result instead.
3. Ask about an order id with a typo and read the trace: does the model ask for the right id?
4. Add a check that stops the loop when the same tool is called twice with the same arguments.
5. Write a test that expects the step limit to stop a question no tool can answer.

## Common mistakes

- Only one stop condition: the final answer.
- Letting tool exceptions crash the loop, or returning raw stack traces to the model.
- Limits written only in the prompt.
- Budgets checked after the call that overspends.
- No test for the runaway case.

## Key terms

- **Stop condition**: a rule that ends the loop.
- **Tool error result**: an error message sent back as the tool's result so the model can recover.
- **Budget**: a limit on steps, tokens, cost or time, per request or per user.
- **Scenario test**: a test that checks an agent's tool calls and final state for a fixed input.
