# Workflows vs agents: when you need an agent, and when you don't

Someone in a planning meeting says: "Let's build an agent for customer support." It sounds modern. But most of what a support team does follows known steps, and a model that decides its own steps in a loop is slower, costs more and is harder to test than code that follows those steps. The useful question is not "agent or not" but "how much freedom does this task need?"

## Two ways to use a model

- A **workflow** follows code paths you wrote. The model is called at fixed steps: classify this email, extract these fields, draft this reply. Your code decides what happens next.
- An **agent** lets the model decide the next step. It gets a goal and a set of tools, and in a loop it chooses which tool to call, reads the result and decides again, until it thinks the task is done.

Both use the same models and the same tools. The difference is **who decides the control flow**: your code, or the model.

## The trade-off

| | Workflow | Agent |
|---|---|---|
| Steps | Known in advance | Chosen at run time |
| Cost and speed | Fewer calls, predictable | More calls, variable |
| Testing | Each path can be tested | Needs scenario tests |
| Explaining a result | Follow the code | Read the trace |
| Good for | Repeatable processes | Open-ended investigation |

Workflows are cheaper, faster, easier to test and easier to explain to an auditor or a customer. Agents earn their cost when the steps really can't be known in advance: the next action depends on what the last tool returned.

## A spectrum, not a switch

Think of three points on a line:

1. **A single call**: one prompt, one answer. "Classify this email as returns, delivery, product or other."
2. **A workflow**: several calls and tools in a fixed order. "Process a return": check the policy window, look up the order, check the item category, draft a reply, ask for approval.
3. **An agent**: the model picks the steps. "Investigate a lost parcel": look up the order, check the courier status, maybe search past tickets, maybe look up a second order the customer mentions, then decide what to offer.

Start at the left. Use the simplest thing that works: a single call first, then a workflow, and an agent only when your evaluation shows that the fixed steps can't handle the cases you care about.

## What agents add: risks

Giving the model control adds failure modes:

- **Loops**: the agent calls the same tool again and again.
- **Wrong tool calls**: the right tool with wrong arguments, or the wrong tool entirely.
- **High cost**: every step is another model call with a growing context.
- **Unexpected actions**: the agent does something reasonable-looking that nobody planned for, such as emailing a customer.

So agents need **limits** (steps, tokens, time) and **approvals** for risky actions, enforced in your code. Those are the subject of the lessons on the agent loop and on human approval.

## Most real systems mix both

In production you rarely see a pure agent. Common shapes are:

- **A workflow with one agentic step**: the return process is fixed, but one step lets the model investigate an unusual case with read-only tools.
- **An agent whose tools are workflows**: the agent chooses between "process return" and "track parcel", and each of those is a tested, fixed workflow.

Both keep the freedom where it is needed and the predictability everywhere else.

## What comes next

The following topics build this up in order: workflow patterns (chaining, routing, parallel calls, orchestrator-workers and evaluator-optimizer), then the agent loop from scratch, making it safe, designing tools, memory and human approval.

## Try it

1. List five tasks your assistant should handle.
2. For each one, write down whether the steps are known in advance.
3. Place each task on the spectrum: single call, workflow or agent.
4. For any task you placed at "agent", write the one decision that can't be made in code. If you can't name it, move the task left.

## Common mistakes

- Building an agent because it sounds advanced, when a workflow would do.
- Letting an agent take write actions without limits or approval.
- Comparing an agent and a workflow by a demo instead of on the golden set.
- Forgetting that every extra agent step adds cost and latency.

## Key terms

- **Workflow**: model calls at fixed steps in code paths you wrote.
- **Agent**: a model that chooses its next step and tool in a loop.
- **Control flow**: the order in which steps run, and who decides it.
- **Agentic step**: one step of a workflow where the model may choose its own actions.
