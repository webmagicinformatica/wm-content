# Operating agents in production: step limits, approvals and replay

The Nimbus Notes team turns the helpdesk into an agent: it can look up a user's plan, check sync status and, with approval, send a follow-up email. In testing it is impressive. In production, one request about a sync error loops for forty steps, calling the same status tool again and again, and costs more than a thousand ordinary questions. Another run sends a confusing email nobody approved. Agents bring every LLMOps concern you have met so far, multiplied by a loop.

## Why agents need bounds

An **agent** calls a model, which may call a tool, whose result goes back to the model, and so on until the model decides it is done. Nothing in that loop guarantees it ends. So cost, latency and risk are **unbounded unless you bound them**. Set hard limits per task:

| Limit | Why |
|---|---|
| Maximum steps | Stops loops and repeated tool calls |
| Maximum tokens | Stops growing context from blowing up cost |
| Maximum time | Keeps the user's wait within the SLO |
| Maximum spend | A last line of defence for cost |

When a limit is hit, stop cleanly: return what you have, explain, offer a human, and record why it stopped.

```python
LIMITS = {"max_steps": 8, "max_tokens": 20_000, "max_seconds": 60, "max_usd": 0.05}

def run_agent(task, tools, usage):
    for step in range(LIMITS["max_steps"]):
        reply = call_model(task, tools)
        usage.add(reply)
        if usage.over(LIMITS):
            return stop(task, "budget_exceeded")
        if reply.tool_call is None:
            return reply.answer
        if reply.tool_call.name in NEEDS_APPROVAL:
            return ask_human(task, reply.tool_call)
        task.add_result(run_tool(reply.tool_call))
    return stop(task, "step_limit")
```

## Tools are the blast radius

What an agent can damage is set by its tools, not by its prompt:

- **least-privilege credentials**: each tool gets a scoped, short-lived credential for exactly its job (read this user's plan, not every user's billing);
- **allow lists**: the agent can call only the tools listed for this task;
- **read-only by default**: write tools are the exception and are reviewed separately;
- **human approval** for anything irreversible or external: sending email, refunds, deleting data, posting publicly. Show the approver exactly what will happen.

## MCP servers are dependencies

The Model Context Protocol (MCP) makes it easy to give an agent new tools by connecting an MCP server. An MCP server is third-party code with access to your data and credentials. Treat it like any dependency: pin the version, review what it does and what it can reach, run it with scoped credentials, and keep an inventory of which agents use which servers.

## Trace every step, replay any run

An agent run is a tree of model calls and tool calls. Trace every step: each model call (with the GenAI attributes), each tool call with its arguments and result, and the reason the run stopped. With that:

- a failed run can be **replayed** step by step to see where it went wrong;
- the run can be turned into an **eval case**, including the expected trajectory.

Evaluate **trajectories** as well as outcomes: did the agent call the right tools, with sensible arguments, in a reasonable number of steps? Then alert on the signs of trouble:

- runs hitting step or budget limits;
- repeated identical tool calls (a loop);
- rising tool error rates;
- approval requests piling up.

## Durable execution

Some agent tasks take minutes or hours and wait for approvals. If the process restarts, the task should **resume** from its last completed step, not start again and repeat side effects. Durable execution engines and workflow frameworks store each step's result so a run can continue after a crash or a deploy. At minimum, make tool calls **idempotent**, so repeating one doesn't send a second email or a second refund.

## Worked example

The helpdesk agent gets: 8 steps, 20,000 tokens, 60 seconds and an illustrative spend cap per task; read-only tools for plan and sync status; and a `send_email` tool that always asks a support agent for approval. The forty-step loop now stops at step 8 with "I couldn't resolve this; a support agent will follow up", and an alert fires when more than a few runs an hour hit the step limit. The trace shows the status tool returning an error the agent kept retrying, which becomes an eval case and a bug fix.

## Try it

1. Pick an agent or tool-using feature and write its four limits.
2. List its tools, mark each read-only or write, and decide which need approval.
3. Check that every tool call appears in your traces with its arguments and result.
4. Write one alert for loops and one for budget hits.

## Common mistakes

- No step or spend limit, so one bad run costs more than a day of traffic.
- Tools sharing one broad credential.
- Approval prompts that don't show what will actually happen.
- Treating MCP servers as configuration rather than code.
- Restarting long tasks from scratch and repeating side effects.

## Key terms

- **Agent**: a system where a model chooses and calls tools in a loop.
- **Trajectory**: the sequence of steps and tool calls in an agent run.
- **Approval gate**: a human check before an irreversible or external action.
- **MCP server**: a component that exposes tools to agents through the Model Context Protocol.
- **Durable execution**: storing step results so a run can resume after a failure.
- **Idempotent**: safe to repeat without a second effect.
