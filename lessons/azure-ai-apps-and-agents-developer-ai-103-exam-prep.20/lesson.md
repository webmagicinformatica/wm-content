# Multi-agent patterns and semiautonomous workflows with approvals

The bike shop's support flow now has a **triage** agent and a **tech-support** agent, and tech-support can call `issue_refund`. Someone suggests adding five more agents and letting them run the whole shop. Before you add agents, ask two questions: does this job really need more than one agent, and which actions should a person approve before they happen?

## When several agents help, and when they don't

Multiple agents help when:

- **skills differ**: a billing specialist and a repair technician need different instructions, tools and knowledge;
- **permissions differ**: only one agent should be able to refund, so the others can't, even if they are tricked;
- **work can run in parallel**: several checks or research tasks at the same time.

They don't help when one agent with good tools can do the job. Every extra agent adds latency, tokens, more places for errors and more to test. Start with one agent and split only when one of the reasons above applies.

## Orchestration patterns

| Pattern | How it works | Fits |
|---|---|---|
| **Sequential** | Agents work in a fixed order, each on the previous output | Draft, check, publish pipelines |
| **Concurrent** | Fan out to several agents at once, then aggregate | Independent checks or research |
| **Handoff** | An agent passes the conversation to a specialist | Triage to billing or tech support |
| **Group chat** | Agents take turns in a shared conversation with a manager | Debate, review, brainstorming |
| **Magentic** | A planner builds a plan and assigns tasks, adjusting as it goes | Open-ended, multi-step goals |

## Connecting agents

- **An agent as a tool** of another: the main agent calls a specialist like a function and keeps control of the conversation.
- **A2A endpoints**: agents call each other's endpoints across teams or platforms.
- **A framework workflow**: Microsoft Agent Framework workflows connect agents as executors joined by edges, with the patterns above, checkpoints and human-in-the-loop requests built in.

## Safeguards for semiautonomous flows

A **semiautonomous** flow runs on its own most of the time and asks a person at defined points. Give it limits that code enforces, not just instructions:

- **Step and time limits**: a maximum number of turns or tool calls, and a timeout for the whole run.
- **Budget caps**: a token or cost ceiling per run.
- **Validated tool inputs**: check every argument before a tool acts, for example that a refund amount is positive and not more than the order total.
- **Guardrails on tool responses**: catch indirect prompt injection in content that tools return.
- **Stop conditions**: clear rules for when the flow ends or escalates to a person.

## Approval flow controls

Three places to put an approval:

- **Human-in-the-loop requests in a workflow**: Agent Framework pauses and returns a request to your app. In the support flow, `issue_refund` is decorated with `@tool(approval_mode="always_require")`, so the framework never runs it on the model's say-so.
- **MCP approvals**: `require_approval` on an MCP tool returns an `mcp_approval_request` that your app answers.
- **Approval steps in Azure Logic Apps**: for business processes, an approval email or Teams message before the next action.

For long waits, save a **checkpoint** before the approval, so the workflow can **resume** after a restart once the person answers.

```python
result = await agent.run(text, session=session)
while result.user_input_requests:
    replies = []
    for req in result.user_input_requests:
        ok = ask_reviewer(req.function_call.name, req.function_call.arguments)
        replies.append(Message("user", [req.to_function_approval_response(ok)]))
    result = await agent.run(replies, session=session)
```

If the reviewer rejects, the function never runs and the agent replies without it.

## Autonomous or semiautonomous?

Decide action by action, by **risk** and **reversibility**:

| Action | Risk if wrong | Reversible? | Decision |
|---|---|---|---|
| Look up order status | Low | Nothing to undo | Autonomous |
| Draft a reply for review | Low | Yes | Autonomous |
| Send an email to a customer | Medium | No | Approval, or autonomous with strict templates |
| Issue a refund | High | Hard | **Always approve** |

## Try it

1. Complete the two-agent handoff lab with `triage`, `tech-support` and `issue_refund`.
2. Send a refund request, read the approval request, and approve it.
3. Send it again and reject it; confirm the refund function didn't run.
4. Add a check in `issue_refund` that rejects amounts over 100, and test it.
5. Clean up: `deactivate && rm -rf ~/handoff ~/maf` when you're finished.

## Exam tips

- "Only one agent may perform refunds" is a reason for **separate agents with separate permissions**.
- "Pass the customer to a specialist" is **handoff**; "planner assigns tasks" is **magentic**; "run checks at the same time" is **concurrent**.
- "A person must approve before the tool runs" points to **human-in-the-loop** approval: `approval_mode="always_require"` in Agent Framework, or `require_approval` on an MCP tool.
- "Resume after approval or a restart" points to **checkpoints**.
- Decide autonomy by **risk and reversibility** of each action.

## Key terms

- **Orchestration pattern**: a standard way of arranging agents, such as sequential or handoff.
- **Semiautonomous**: running on its own except at defined approval points.
- **Human-in-the-loop request**: a pause that asks a person for input or approval.
- **Stop condition**: a rule that ends or escalates a run.
- **Reversibility**: how easily an action can be undone.
