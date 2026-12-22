# Business uses of AI agents, and when a simple workflow is better

A customer writes to an online shop: "Please return order 1042." Another writes: "My laptop arrived with a cracked screen, the charger is missing, and I travel on Friday. What can you do?" Both are support requests. The first has a known answer and a fixed set of steps. The second needs someone to work out the problem, look things up in several places and decide what to do next. That difference tells you when an AI agent earns its place, and when a simpler design is the better choice.

## What an agent adds

An **AI agent** is a system in which a foundation model works toward a goal. It chooses which steps to take and which tools to call, looks at the results, and then decides again. Compared with a single prompt or a fixed script, an agent adds three things:

- **Planning**: it breaks a goal into steps itself, instead of following steps someone wrote in advance.
- **Multi-step tool use**: it can call several tools in one task, for example a knowledge base, an order system and a ticketing tool. It uses the output of one call to choose the next.
- **Adapting to the situation**: when a result is unexpected, such as a missing record, it can try another route or ask the user a follow-up question.

The trade-off is that you don't know in advance exactly which steps the agent will take.

## Where agents fit well

Agents suit work where requests vary, the path depends on what you find along the way, and a person would normally have to think rather than follow a checklist.

| Use case | What the agent does |
|---|---|
| IT help desk | Reads the problem, searches the help-desk knowledge base, checks device details, suggests a fix or opens a ticket |
| Order status and returns | Finds the order, checks the returns policy, explains the options for unusual cases |
| Research assistant | Searches several sources, compares what it finds, writes a summary with references |
| Claims triage | Reads a claim and its documents, flags missing information, routes the claim to the right team |

In each case the agent does the gathering and the first-pass reasoning. People still own the important decisions.

## When a fixed workflow or a single prompt is better

A **deterministic workflow** runs the same steps in the same order every time. It is easier to test, explain and audit. Prefer it when:

- **The steps are fixed and known.** If you can draw the whole flowchart, write it as code.
- **Compliance is strict.** Regulated processes need the same checks every time, with a clear record of why.
- **Surprises are not acceptable.** Payments, deleting an account, or anything hard to undo should not depend on a model choosing its own path.

If the task is a single step, such as summarising an email or classifying a ticket, one well-written prompt is enough. No loop is needed.

You can also combine the two. A fixed workflow handles routine cases and hands unusual ones to an agent, or an agent calls a fixed workflow as one of its tools.

## The price of an agent: cost, latency and control

Each pass round the agent loop is usually another model call. One task can involve planning, several tool calls and a final answer, so it uses many more tokens than one prompt. That means:

- **Higher cost**, because you pay for input and output tokens on every call.
- **Higher latency**, because each call adds waiting time for the user.

Agents also need controls:

- **Guardrails** filter what the agent accepts and says, for example denied topics and masked personal data. Amazon Bedrock Guardrails can be attached to an Amazon Bedrock agent.
- **Approval steps** make a person confirm a risky action, such as issuing a refund, before the agent acts. Check the current Amazon Bedrock Agents documentation for the confirmation options it offers.
- **Least-privilege tools**: give the agent only the tools and permissions its task needs.

## Measuring an agent

Two metrics tell you whether an agent is worth running:

- **Task completion rate**: the share of tasks the agent finishes correctly without a person having to take over.
- **Cost per task**: the total model and tool cost, divided by the number of tasks completed.

Set a baseline before launch, for example today's cost per ticket handled by people, and compare against it. A capable agent that costs more per task than the current process may not be worth running. User satisfaction and handling time are useful to report alongside these two.

## Worked example: returns at Asha's shop

Asha's online shop gets two kinds of return request.

1. **Routine**: "Return order 1042." The steps never change: look up the order, check it is inside the return window, create a return label, email the customer. This is a fixed workflow. It is fast, cheap and the same every time, and it needs no model at all.
2. **Unusual**: a damaged item, a missing part and an urgent deadline. The steps depend on what is found. An agent looks up the order, checks the returns policy in a knowledge base, checks whether a replacement is available and proposes options. It replies to the customer or hands off to a person when it can't resolve the case. A person approves any refund above an amount the shop sets.

A simple rule routes each request first, so only the unusual ones reach the agent. The shop tracks task completion rate and cost per task on the agent path.

## Try it

1. Write down five requests that a team or a business you know receives.
2. For each one, ask: are the steps always the same? Is it a single step? Does the path depend on what you find?
3. Label each request "single prompt", "fixed workflow" or "agent".
4. For each "agent" request, note one action that should need human approval.
5. If you have built a help-desk agent in Amazon Bedrock, ask it one question and open the trace. Count the model calls and tool calls behind that single answer. This uses only a few tokens.
6. Nothing to clean up: this exercise creates no new resources.

## Exam tips

- Clue words such as "multi-step", "decide which tool" or "each case is different" point to an agent. "Same steps every time", "audit" or "regulated" point to a deterministic workflow.
- If a task is one step, such as summarise or classify, the expected answer is usually a single prompt, not an agent.
- More autonomy means more model calls: expect higher token cost and higher latency.
- For risky actions such as refunds or account changes, look for answers that add human approval and guardrails.
- To judge an agent, use task completion rate and cost per task, compared with a baseline.

## Key terms

- **AI agent**: a model-driven system that plans steps, calls tools and adapts toward a goal.
- **Deterministic workflow**: a fixed sequence of steps that runs the same way every time.
- **Tool**: a function, API or data source an agent can call, such as a knowledge base or an order system.
- **Approval step**: a point where a person must confirm before an action happens.
- **Task completion rate**: the share of tasks finished correctly without a person taking over.
- **Cost per task**: total model and tool cost divided by completed tasks.
