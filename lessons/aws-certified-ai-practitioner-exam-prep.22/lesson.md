# Multi-agent systems: orchestration, communication, memory and tools

A customer writes to your support assistant: I was charged twice, and what does your refund policy say? That one message needs billing data, a policy document and perhaps a refund. One agent can try to do all of that. This page explains when it makes sense to split the work across several agents, and how those agents share work, memory and tools.

## Single agent or multi-agent

An **agent** is a model that plans, calls tools and acts toward a goal. A single agent works well when the job is narrow and the tool list is short.

As you add jobs, a single agent starts to struggle:

- **Too many tools.** With dozens of similar tools, the agent starts picking the wrong one.
- **Long instructions.** Rules written for one job start to confuse another.
- **Mixed responsibilities.** It becomes hard to test, change or explain one part without affecting the rest.

A **multi-agent system** splits the work. Each agent has a narrow job, its own instructions and only the tools it needs, a bit like specialists in a team. The trade-off is that more agents usually means more model calls, so more cost and more latency. Split the work only when one agent is clearly overloaded.

## Four common patterns

| Pattern | How it works | Good for |
|---|---|---|
| Supervisor (orchestrator) | One agent reads the request, routes parts to sub-agents and combines their answers | Requests that mix several kinds of work |
| Sequential hand-off | Agents work in a fixed order, like an assembly line, each passing its output on | Draft, then check, then format |
| Parallel workers | Several agents work on parts of the job at the same time; results are merged | Independent parts, to save time |
| Agents as tools | One agent calls another agent the way it calls any other tool | Reusing a specialist without knowing how it works inside |

The **supervisor** pattern is the most common. Patterns can be combined: a supervisor can send two questions to two workers in parallel.

## How agents communicate

Agents work together by passing **messages**. A supervisor sends a task with the context the sub-agent needs, and the sub-agent sends back a result.

For this to work, each agent needs a clear description, clear inputs and a predictable output. The calling agent uses the description to decide when to use it and knows what will come back.

When agents are built by different teams or with different frameworks, open **agent-to-agent protocols**, such as A2A, let them find each other and exchange tasks in a standard way. Check the current documentation of each protocol for details.

Do not mix this up with the **Model Context Protocol (MCP)**. MCP connects an agent to tools and data. Agent-to-agent protocols connect agents to other agents.

## Memory: short-term and long-term

| | Short-term memory | Long-term memory |
|---|---|---|
| Scope | The current session | Kept across sessions |
| Holds | The conversation so far and tool results | Useful facts and preferences |
| Lifetime | Ends with the session | Stored and brought back when it helps |

Short-term memory is limited by the model's context window. Long-term memory might hold a customer's preferred contact method or a problem they reported last week. In a multi-agent system, a **shared memory** lets every agent see the same facts, so no agent has to ask the user the same question again.

## Tools, orchestration and a human in the loop

- **Tools** are how agents act: calling an API, querying a database or searching a knowledge base. Give each agent only the tools its job needs (least privilege).
- **Workflow orchestration** is the logic that decides which agent runs when, passes results along, and handles failures and retries.
- **Human in the loop**: some actions are risky, such as issuing a refund or deleting data. For those, the agent prepares the action and a person approves it before anything happens.

## Worked example: one support request

The customer who was charged twice sends one message.

1. The request goes to a **supervisor agent**.
2. The supervisor sends the charge question to a **billing agent**, which looks up the billing records with its own tool.
3. At the same time, it sends the policy question to a **research agent**, which searches the knowledge base.
4. The order number the customer gave is kept in **shared memory**, so neither agent asks for it again.
5. The billing agent finds a duplicate charge and proposes a refund. Because refunds move money, the supervisor sends it for **human approval**.
6. The supervisor combines both answers into one reply.

Patterns at work: a supervisor, two workers running in parallel, shared memory and a human check.

## Try it

A design exercise on paper or in a text file. No AWS account is needed.

1. Pick a process, for example new-employee onboarding at an example company: create accounts, order a laptop, answer policy questions.
2. List every task and the tool each one needs (for example a directory API, an ordering system, a knowledge base).
3. Group the tasks into two or three specialist agents. Write a one-line description, inputs and output for each.
4. Choose a pattern: supervisor, sequential hand-off, parallel workers or agents as tools. Write one sentence on why.
5. Decide what belongs in short-term memory and what belongs in long-term memory.
6. Mark every action that needs human approval.
7. Clean up: nothing to clean up, because nothing was created.

## Exam tips

- A question about one agent coordinating several specialist agents describes the **supervisor (orchestrator)** pattern.
- Clue words: 'within the conversation' points to short-term memory; 'remember across sessions' or 'user preferences next time' points to long-term memory.
- MCP connects agents to **tools and data**; agent-to-agent protocols connect **agents to agents**.
- For risky or irreversible actions such as payments or deletions, the expected answer is a **human in the loop** approval step.
- Multi-agent is not automatically better: more agents mean more model calls, cost and latency.

## Key terms

- **Agent**: a model that plans, calls tools and acts toward a goal.
- **Multi-agent system**: several specialist agents that share the work of one task.
- **Supervisor (orchestrator)**: an agent that routes work to sub-agents and combines results.
- **Sequential hand-off**: agents working in a fixed order.
- **Parallel workers**: agents working on independent parts at the same time.
- **Agents as tools**: one agent calling another like any tool.
- **Agent-to-agent protocol**: an open standard for agents to discover each other and exchange tasks.
- **Short-term memory**: what an agent holds during one session.
- **Long-term memory**: facts and preferences kept across sessions.
- **Workflow orchestration**: the logic that sequences agents, passes results and handles failures.
- **Human in the loop**: a person approves risky actions before they happen.
