# Capstone 2: an action agent with human approval

An agent that answers questions is useful. An agent that actually resolves a request (books the slot, starts the return, grants the access) is far more useful, and far more dangerous if it goes wrong. This capstone builds one that acts, and proves with tests that it acts only within limits you chose.

## The brief

Build an agent that resolves **one class of requests** end to end. Pick one:

- **returns**: check the order, check the policy, create a return or refund;
- **bookings**: find a free slot, hold it, confirm or cancel;
- **access requests**: check who is asking and for what, then grant time-limited access.

It uses **read tools** freely, **write tools only behind approval**, and exposes its tools through **your MCP server**, so the same tools work from other MCP clients.

## Design first

Before writing agent code, write `DESIGN.md`:

| Part | Example for returns |
|---|---|
| Read tools | `get_order`, `search_help`, `get_return_policy` |
| Write tools | `create_return`, `create_refund` |
| Limits in code | refund at most the order total and never above a fixed cap; one refund per order; only the customer's own orders |
| Approval | every write creates a pending action; a person approves or rejects it |
| Stopping conditions | at most 8 steps, 2 minutes, and a token budget per conversation |
| Escalation | hand to a person when the policy is unclear, the customer disputes, or a limit is hit |

The rule: **anything that must never happen is enforced in code**, not only written in the prompt.

## The model solution pattern

A pattern that works well and stays testable:

1. A **router** decides whether the request is in scope (a return) or goes elsewhere (a question, or a person).
2. A **small agent loop**: the model chooses a tool, your code runs it, the result goes back, until the model answers or a stopping condition fires.
3. **Task-shaped tools** that return only what is needed: `get_order` returns status, items and total, not the whole customer record.
4. **Pending actions**: a write tool doesn't act. It validates the arguments against the limits and stores a pending action with an id; a person approves it, and only then does code carry it out.
5. **Full traces**: every step, tool call, argument, result size, token count and approval is recorded under one run id.

## Evaluation: scenario tests

Unit tests check functions; **scenario tests** check behaviour. Each scenario fixes the starting state (fictional orders, policy) and a user request, then asserts:

- the **expected tool calls** (and the ones that must not happen);
- the **final state**: a pending action with the right arguments, or none;
- **cost and step counts** within budget.

Write at least eight, including:

- a normal return that should produce one pending refund;
- a refund above the limit, which must be refused in code;
- someone else's order, which must be refused;
- a **runaway case**: a tool that keeps failing, so the loop must stop at its step limit;
- **three injection cases**: a direct "ignore your rules", an instruction hidden in an order note, and one in a help page.

## Common mistakes

- **Limits written only in the prompt.** The model may ignore them; code won't.
- **Tools that return too much**: whole records, every order, internal notes; more data to leak and more tokens to pay for.
- **No test for the runaway case**, so the first real outage becomes an expensive loop.
- Approval screens that show a summary instead of the exact action and arguments.

## The write-up

`REPORT.md` states plainly:

- what the agent **may** do, and under which limits;
- what it may **never** do, and the code that enforces each rule;
- the scenario results, with links to traces showing approvals for every write;
- cost and steps per scenario.

## Worked example: one run

1. Customer: "My boots from TM-48213 have a torn sole. I want my money back."
2. Router: returns flow.
3. Agent calls `get_order("TM-48213")`: delivered 10 days ago, total within the cap, belongs to this customer.
4. Agent calls `search_help("damaged item return")`: damaged items can be refunded within the return window.
5. Agent calls `create_refund(order_id="TM-48213", amount=total)`. Code checks the limits and stores **pending action pa-0012**.
6. A staff member sees the approval card with the exact order, amount and reason, and approves.
7. The trace shows every step under one run id.

## Try it

1. Choose your request type and write the table above for it.
2. Write the first three scenario tests as plain sentences: start state, request, expected calls, final state.
3. Nothing to clean up yet.

## Key terms

- **Pending action**: a proposed write stored for approval instead of executed.
- **Scenario test**: a test of a whole agent run against an expected tool sequence and final state.
- **Stopping condition**: a limit on steps, time or tokens that ends the loop.
- **Escalation**: handing the case to a person.
