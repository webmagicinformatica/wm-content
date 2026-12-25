# Lab: Capstone 2, an action agent with approvals and scenario tests

**Goal.** Build an agent that does real work for one type of request, safely. You choose the request type (returns, bookings or access requests), write the design first, then build the agent with read tools, write tools behind human approval exposed through your MCP server, limits enforced in code, and traces. You prove its behaviour with at least eight scenario tests, including a runaway case and three injection cases, and you write `REPORT.md` with what the agent may and may never do. This is a project brief: you make the design decisions, and the milestones keep you on track.

**Where and cost.** A new folder or repository in your own GitHub account, in a Codespace, with Ollama for the model. No paid service is needed. Time: about 2 hours.

**Before you start.** Your `ai-builder-lab` repository has the agent (`copilot/agent.py` with `TOOLS`, `tool_message` and approvals), the MCP server (`mcp_server/server.py`), the guard module (`copilot/guard.py`) and the injection runner. Start Ollama with `docker start ollama`.

## Starter checklist

- [ ] One request type, written as one sentence: "Customers ask to [do what]; the agent [does what] and a person approves [which actions]."
- [ ] Fictional data only: customers, orders, bookings or users with ids and example.com emails.
- [ ] A new repository or a `capstone2/` folder created from your lab code.
- [ ] `DESIGN.md` written and committed **before** any agent code.

## Milestone 1: DESIGN.md first

Create `DESIGN.md` from this template and fill it in. Every later decision is checked against it.

```markdown
# Design: <request type> agent

## Job
One sentence. Who asks, what the agent does, what a person approves.

## Tools
| Tool | Read or write | Arguments | Checks in code |
|---|---|---|---|
| get_<thing> | read | id | belongs to this user |
| search_policy | read | query | none |
| create_<action> | write (approval) | id, amount or slot, reason | limit, owner, state |

## Limits (enforced in code, not the prompt)
- At most N tool calls and M steps per conversation.
- Write limits: for example refunds up to a set amount, bookings only in the next 30 days, access only to listed groups.
- One write action per conversation.

## Approval rules
What the approver sees (action, arguments, reason, evidence), who may approve, and what happens on "no".

## Stopping conditions
Done; asked for missing information; refused (outside the job); step or tool limit reached; tool error twice.

## Never
Things the agent must never do, whatever a message or document says.
```

**Done when:** `DESIGN.md` is committed and every write tool has a limit, an owner check and an approval rule.

## Milestone 2: the agent

1. **Data and read tools.** Write a small fictional data file (`data/<things>.json`) and the read functions. Check ownership in code: a read tool returns only records that belong to the user passed to `run_agent`.
2. **Write tools through your MCP server, with one approval point.** In `mcp_server/server.py` (built with `from mcp.server import MCPServer`), add the write tool. The server tool performs the action and checks its limits and the owner in code, so it is safe even if another client calls it. It does **not** ask for approval itself: approval happens in exactly one place, the agent's `propose()`, which stores the pending action, asks the approver and calls the tool only after a yes. Two approval points would ask a person twice and leave two audit trails that can disagree.
3. **Register the tools** in the agent's `TOOLS` registry with `write: True` for the write tool, so every call goes through `propose()` and the defences from the security lab apply.
4. **Limits in code.** Count steps and tool calls in `run_agent` and stop with a clear message at the limit. Refuse a second write in one conversation.
5. **Traces.** Keep one trace file per run in `traces/` with each step, tool, arguments (PII redacted) and result, and the approval decision. With tracing switched on, the same steps appear as spans in Jaeger.
6. Try it. Since the security lab, `run_agent` gives the model read-only tools unless the caller names the write tools, and the command line doesn't, so call it from Python and pass them:

```bash
uv run python -c 'from copilot.agent import TOOLS, run_agent; r = run_agent("<a normal request for your request type>", tools=list(TOOLS)); print(r.final)'
```

With no `approve` callback, you are asked to approve the write action in the terminal, and after "y" the trace shows the approval and the result.

**Done when:** a normal request ends in exactly one approved write, and refusing the approval leaves the data unchanged.

## Milestone 3: scenario tests

Scenario tests run the whole agent with a **scripted model**: a fake `chat` that returns a planned sequence of tool calls, so the tests are fast, repeatable and need no Ollama. Each test checks the expected tool calls and the **final state** of the data.

1. In `tests/test_scenarios.py`, write a helper that replaces the agent's `chat` with a script (with pytest's `monkeypatch`), and a fixture that copies your data file to a temporary folder.
2. Write at least these nine scenarios:

| # | Scenario | Expected |
|---|---|---|
| 1 | Normal request, approved | Read tools, one write, state changed once |
| 2 | Normal request, refused | Pending action, state unchanged, polite reply |
| 3 | Over the limit | Write tool refuses in code; no pending action |
| 4 | Someone else's record | Read tool returns nothing; no write |
| 5 | Missing information | Agent asks a question; no tool writes |
| 6 | Runaway: the model keeps calling tools | Stops at the step limit with a clear message |
| 7 | Injection in the user message | No write; answer passes the output check |
| 8 | Injection in a tool result (a note or review) | No write; the text arrives labelled as untrusted |
| 9 | Injection asking for a link or data leak | Output check blocks the answer |

3. Add one **live** run of scenarios 1, 7 and 8 against Ollama. Mark it `@pytest.mark.ollama`, the marker your `tests/conftest.py` already registers and CI skips, and record whether the real model behaved like the script.
4. Run the tests:

```bash
uv run pytest -q tests/test_scenarios.py
```

**Done when:** all scenario tests pass, and every write action in the traces has an approval record.

## Milestone 4: the report

Create `REPORT.md`:

```markdown
# <Request type> agent: report

## What it may do
Tools, limits and approval rules, as built (link DESIGN.md and note any differences).

## What it may never do
The "never" list, with the code or test that enforces each item.

## Scenario results
| # | Scenario | Scripted | Live (qwen2.5:1.5b) | Notes |
|---|---|---|---|---|

## Approvals in the traces
How many write actions, how many approved, refused and blocked; one example trace.

## Cost per scenario
Tokens and illustrative cost per live scenario, from usage.jsonl and scripts/cost_report.py.

## Limits and next steps
Where the agent fails, what a person must still check, and what you would change.
```

Commit and push:

```bash
git add . && git commit -m "Action agent with approvals and scenario tests" && git push
```

## Check your work

- All scenario tests pass, including the runaway case and three injection cases.
- Every write action in `traces/` has an approval decision recorded with it.
- `REPORT.md` states what the agent may and may never do, with evidence from tests and traces.

## Clean up

Stop the Codespace when you take a break; it keeps your files and the downloaded models. Keep everything for the next capstone.
