import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.34"
TITLE = "Operating agents in production: step limits, approvals and replay"
notes = r'''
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
'''
lines = [
 ("t1","title","The helpdesk becomes an agent. It can look up a user's plan, check sync status and, with approval, send an email. In testing, it's impressive."),
 ("t2","title","In production, one run loops for forty steps calling the same tool, and another sends an email nobody approved. Agents bring every LLMOps concern, multiplied by a loop."),
 ("b1","bounds","An agent calls a model, which may call a tool, whose result goes back to the model, until the model decides it's done. Nothing in that loop guarantees it ends."),
 ("b2","bounds","So cost, latency and risk are unbounded unless you bound them. Set a maximum number of steps, which stops loops and repeated tool calls."),
 ("b3","bounds","A maximum number of tokens, because the context grows every step. A maximum time, to keep the wait within your SLO. And a maximum spend, as the last line of defence."),
 ("b4","bounds","When a limit is hit, stop cleanly. Return what you have, explain what happened, offer a human, and record which limit stopped the run."),
 ("c1","code","In code, the loop runs at most the step limit, and after each model call it adds up the usage."),
 ("c2","code","If any budget is exceeded, it stops cleanly and records why. If the model asks for a tool that needs approval, it hands the call to a human instead of running it."),
 ("c3","code","When the loop runs out of steps, it stops with a clear reason too: return what you have, explain, and offer a human."),
 ("t3","tools","What an agent can damage is set by its tools, not by its prompt. Give each tool a scoped, short-lived credential for exactly its job."),
 ("t4","tools","Use allow lists, so the agent can call only the tools listed for this task, and make tools read-only by default."),
 ("t5","tools","Require human approval for anything irreversible or external, such as emails, refunds or deletions, and show the approver exactly what will happen."),
 ("m1","tools","MCP servers deserve a special mention. They make adding tools easy, but each is third-party code with access to your data. Pin them, review them and scope them like any dependency."),
 ("m2","tools","In the helpdesk, the plan and sync tools are read-only and scoped to the one user asking. The email tool always waits for a support agent to approve the exact message."),
 ("r1","replay","Next, trace every step: each model call, each tool call with its arguments and result, and the reason the run stopped."),
 ("r2","replay","Then a failed run can be replayed step by step, and turned into an eval case that checks the trajectory, not just the final answer."),
 ("r3","replay","Alert on the signs of trouble: runs hitting limits, repeated identical tool calls, rising tool errors and approvals piling up."),
 ("d1","durable","Long tasks need one more property. If the process restarts, the task should resume from its last completed step, not start over and repeat its side effects."),
 ("d2","durable","Durable execution engines store each step's result for this. At minimum, make tool calls idempotent, so repeating one never sends a second email or a second refund."),
 ("d3","durable","Back to the forty step loop. With these controls it stops at step eight with a polite handover, an alert fires, and the trace shows the status tool returning an error the agent kept retrying. That run becomes an eval case and a bug fix."),
 ("q1","quiz","Quick question. An agent run is stuck calling the same status tool again and again. Which control stops it automatically?"),
 ("q2","quiz","A step limit, backed by token and spend limits. The run stops cleanly, the reason is recorded, and an alert on repeated tool calls tells you to fix the cause."),
 ("x1","recap","So, bound every agent run with limits on steps, tokens, time and spend."),
 ("x2","recap","Scope tools with least privilege, allow lists and read-only defaults, require approval for risky actions, and treat MCP servers as dependencies."),
 ("x3","recap","Trace every step so runs can be replayed and evaluated, and make long tasks durable and tool calls idempotent."),
 ("o1","outro","Next, we'll bring it all together in a capstone: an LLMOps readiness review for your own service."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Every LLMOps concern, multiplied by a loop"]},
 {"id":"bounds","template":"bullets","title":"Bound every run",
  "items":["Maximum **steps**","Maximum **tokens**","Maximum **time**","Maximum **spend**"],
  "cues":[("b2","steps"),("b3","tokens"),("b3","time"),("b3","spend")]},
 {"id":"code","template":"code","title":"A bounded agent loop","language":"python",
  "code":"def run_agent(task, tools, usage):\n    for step in range(LIMITS[\"max_steps\"]):\n        reply = call_model(task, tools)\n        usage.add(reply)\n\n        if usage.over(LIMITS):\n            return stop(task, \"budget_exceeded\")\n        if reply.tool_call is None:\n            return reply.answer\n        if reply.tool_call.name in NEEDS_APPROVAL:\n            return ask_human(task, reply.tool_call)\n        task.add_result(run_tool(reply.tool_call))\n\n    return stop(task, \"step_limit\")",
  "items":["Stop **cleanly**, record why"],
  "cues":[("c1","loop"),("c2","budget"),("c3","steps")]},
 {"id":"tools","template":"bullets","title":"Tools are the blast radius",
  "items":["**Scoped**, short-lived credentials","**Allow lists**, read-only by default","**Approval** for irreversible actions","**MCP servers** are dependencies"],
  "cues":[("t3","scoped"),("t4","allow"),("t5","approval"),("m1","MCP")]},
 {"id":"replay","template":"diagram","title":"Trace, replay, evaluate",
  "items":["Agent run -> Trace: every step","Trace -> Replay","Replay -> Eval case: trajectory","Trace -> Alerts: loops, limits"],
  "cues":[("r1","trace"),("r2","replayed"),("r2","eval"),("r3","alert")]},
 {"id":"durable","template":"bullets","title":"Durable execution",
  "items":["**Resume** from the last step","**Idempotent** tool calls"],
  "cues":[("d1","resume"),("d2","idempotent")]},
 {"id":"quiz","template":"quiz","title":"An agent keeps calling the same status tool. Which control stops it automatically?",
  "items":["A longer system prompt","A step limit with token and spend limits","A larger, more capable model","A weekly cost review"],"answer":"B",
  "cues":[("q2","step")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["Limits on **steps**, tokens, time, spend","**Least privilege**, approvals, MCP as dependencies","**Trace** and **replay**; durable runs"],
  "cues":[("x1","limits"),("x2","least"),("x3","trace")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: the capstone readiness review"]},
]
yt = {"summary":"Agents call models and tools in loops, so cost, latency and risk are unbounded unless you bound them. This lesson covers step, token, time and spend limits, least-privilege tools with approval gates, treating MCP servers as dependencies, tracing and replaying agent runs to evaluate trajectories, and durable execution with idempotent tool calls.",
      "hashtags":["LLMOps","AIAgents"],
      "tags":["AI agents in production","agent step limits","human approval gate","MCP server security","agent tracing replay","trajectory evaluation","durable execution","agent operations","LLMOps"]}
build(KEY, notes, "Limits, least privilege, approvals and replay", lines, scenes, yt, "llmops-agents-production")
