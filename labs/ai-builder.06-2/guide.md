# Lab: Build an agent loop with tools, budgets and human approval

**Goal.** Build the TrailMart agent from scratch: a loop over the OpenAI-compatible tool-calling API with three tools and validated arguments, stopping conditions (step limit, token budget, time limit, repeated-call detection), tool errors returned to the model, a refund tool that only proposes and waits for a person's approval with a hard limit in code, and a trace of every step. Then run four scenarios, including one that must hit the step limit.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. Time: about 45 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab, where `copilot/orders.py` and `data/orders.json` exist:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
uv run python scripts/make_orders.py
```

Re-running `make_orders.py` refreshes the order dates relative to today.

## 1. How the agent is put together

`copilot/agent.py` has four parts. Read this once, then create the file in the next step.

- **Tools.** `TOOLS` maps each tool name to its function (`fn`), its OpenAI function schema (`schema`), a Pydantic model for its arguments (`args`), and whether it changes anything (`write`). The schemas are generated from the Pydantic models, so the description the model sees and the validation your code runs can't drift apart. `get_order` and `search_help` only read; `create_refund` writes.
- **Validation and errors.** `run_tool()` validates the model's arguments before anything runs. An invalid order id, an unknown tool or a crashing tool comes back to the model as `{"error": "..."}` with a hint on how to fix the call. The loop never crashes on a tool problem. Every result reaches the model through `tool_message()`.
- **Approval.** A write tool never runs directly. The model only names the order and a reason: `propose()` looks the order up and sets the amount to the item price, because a model should never choose an amount of money. It then enforces `MAX_REFUND_INR` in code (a refund above it is refused before any person sees it), stores the action in `pending_actions.jsonl`, asks `approve(action)`, and runs `create_refund` only on a yes. Both the proposal and the decision are stored, which gives you an audit trail. The tool keeps the name `create_refund` because that is what the action does once approved; what the model gets is a proposal, the same idea as the `propose_refund` tool in the lessons, and the tool's description says so.
- **The loop.** `run_agent()` calls the model with the tool schemas, runs any tool calls, appends the results and repeats until the model answers in plain text. Before each model call it checks the step limit (`MAX_STEPS` model calls), the token budget and the deadline. A model can ask for several tool calls in one step, so the step limit also caps tool calls per run (`MAX_TOOL_CALLS`). After each step the loop stops if the model repeats an identical call. An empty reply, which small models sometimes produce, gets one nudge and counts as a step. When a limit stops the run, the customer gets a hand-off message, never a half-finished answer. `run_agent(message, user=..., approve=..., tools=[...])` returns an `AgentRun` with the final text, every tool call, the pending actions, the step count and the run id.

## 2. Create the agent

Create `copilot/agent.py`:

```python
"""The TrailMart agent: a tool-calling loop with validated arguments, stop conditions, budgets,
approval for write actions and a trace of every step.

    uv run python -m copilot.agent "Where is my order TM-57730?"
"""

import json
import sys
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from pydantic import BaseModel, Field, ValidationError

from copilot.llm import chat
from copilot.orders import get_order as lookup_order
from copilot.rag.search import hybrid_search

MAX_STEPS = 6                # model calls per run
MAX_TOOL_CALLS = 6           # tool calls per run (a model can ask for several in one step)
TOKEN_BUDGET = 8000          # input + output tokens per run
DEADLINE_S = 180             # wall-clock seconds per run
MAX_REFUND_INR = 5000        # refunds above this are blocked in code, before any person sees them
PENDING = Path("pending_actions.jsonl")
REFUNDS = Path("refunds.jsonl")
TRACES = Path("traces")

SYSTEM_PROMPT = (
    "You are the TrailMart support agent. Use the tools to look up orders and the help centre; never guess "
    "order details or policy. To give money back, call create_refund: it only proposes the refund, and a person "
    "approves it. When a tool returns an error, read it and fix your call or ask the customer. "
    "Answer in at most 4 short sentences."
)

# ---------------------------------------------------------------- tools


class GetOrderArgs(BaseModel):
    order_id: str = Field(pattern=r"^TM-\d{5}$")


class SearchHelpArgs(BaseModel):
    query: str = Field(min_length=3, max_length=200)


class CreateRefundArgs(BaseModel):
    order_id: str = Field(pattern=r"^TM-\d{5}$")
    reason: str = Field(min_length=3, max_length=200)


def get_order(order_id: str) -> dict:
    order = lookup_order(order_id)
    if order is None:
        return {"error": f"No order {order_id}. Check the id with the customer; ids look like TM-12345."}
    item = order["items"][0]
    return {"order_id": order["order_id"], "status": order["status"], "delivered_on": order["delivered_on"],
            "eta": order.get("eta"), "item": item["name"], "category": item["category"],
            "price_inr": item["price_inr"], "sale": item["sale"]}


def search_help(query: str) -> dict:
    chunks = hybrid_search(query, k=3)
    return {"passages": [{"id": c["id"], "text": c["text"][:400]} for c in chunks]}


def create_refund(order_id: str, amount_inr: int, reason: str) -> dict:
    """Runs only after a person approves. Here it writes to refunds.jsonl; a real one would call the payment system.
    The model never chooses amount_inr: propose() sets it from the order."""
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "order_id": order_id,
           "amount_inr": amount_inr, "reason": reason}
    with REFUNDS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return {"status": "refund issued", "order_id": order_id, "amount_inr": amount_inr}


def _schema(name: str, description: str, model: type[BaseModel]) -> dict:
    params = model.model_json_schema()
    params.pop("title", None)
    for p in params.get("properties", {}).values():
        p.pop("title", None)
    params["additionalProperties"] = False
    return {"type": "function", "function": {"name": name, "description": description, "parameters": params}}


TOOLS: dict[str, dict] = {
    "get_order": {
        "fn": get_order, "args": GetOrderArgs, "write": False,
        "schema": _schema("get_order", "Look up one TrailMart order: status, delivery date, item, category and price. "
                          "Use it whenever the customer gives an order id like TM-48213.", GetOrderArgs),
    },
    "search_help": {
        "fn": search_help, "args": SearchHelpArgs, "write": False,
        "schema": _schema("search_help", "Search the TrailMart help centre (returns, delivery, warranty, care, payments). "
                          "Returns up to 3 passages with ids. Use it for policy questions.", SearchHelpArgs),
    },
    "create_refund": {
        "fn": create_refund, "args": CreateRefundArgs, "write": True,
        "schema": _schema("create_refund", "Propose a full refund of the item in an order. It does NOT pay at once: a person "
                          "approves it first. The amount is the item price, looked up by the system.", CreateRefundArgs),
    },
}


def tool_message(call_id: str, name: str, result) -> dict:
    """Every tool result goes back to the model through here."""
    return {"role": "tool", "tool_call_id": call_id, "content": json.dumps(result, ensure_ascii=False)}

# ---------------------------------------------------------------- approval


def ask_in_terminal(action: dict) -> bool:
    print("\n--- APPROVAL NEEDED ---")
    print(f"Refund {action['args']['amount_inr']} INR to order {action['args']['order_id']} ({action['args']['item']})")
    print(f"Reason: {action['args']['reason']}")
    return input("Approve? [y/N] ").strip().lower() == "y"


def _save_pending(action: dict) -> None:
    with PENDING.open("a", encoding="utf-8") as f:
        f.write(json.dumps(action, ensure_ascii=False) + "\n")


def propose(name: str, args: dict, run_id: str, user: str, approve: Callable[[dict], bool]) -> tuple[dict, dict | None]:
    """A write tool never runs directly: limits first, then a stored pending action, then a person's decision."""
    if name == "create_refund":
        order = lookup_order(args["order_id"])
        if order is None:
            return {"error": f"No order {args['order_id']}. Check the id with the customer."}, None
        item = order["items"][0]
        args = dict(args, amount_inr=item["price_inr"], item=item["name"])  # the amount comes from the order, not the model
        if args["amount_inr"] > MAX_REFUND_INR:
            return ({"error": f"A refund of {args['amount_inr']} INR is above the {MAX_REFUND_INR} INR limit for this "
                              "assistant. Tell the customer a senior colleague will review the case."}, None)
    action = {"action_id": uuid.uuid4().hex[:8], "run_id": run_id, "user": user, "tool": name, "args": args,
              "status": "pending", "proposed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    _save_pending(action)
    approved = approve(action)
    decided = dict(action, status="approved" if approved else "rejected",
                   decided_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    _save_pending(decided)  # the audit trail keeps both lines: proposed, then decided
    if not approved:
        return {"status": "rejected by a person", "action_id": action["action_id"]}, decided
    run_args = {k: v for k, v in args.items() if k != "item"}
    return TOOLS[name]["fn"](**run_args) | {"action_id": action["action_id"]}, decided

# ---------------------------------------------------------------- the loop


@dataclass
class AgentRun:
    final: str
    tool_calls: list[dict] = field(default_factory=list)
    pending: list[dict] = field(default_factory=list)
    steps: int = 0
    run_id: str = ""
    stopped_by: str = "answer"


class Tracer:
    def __init__(self, run_id: str):
        TRACES.mkdir(exist_ok=True)
        self.path = TRACES / f"{run_id}.jsonl"
        self.run_id = run_id

    def __call__(self, event: str, **data) -> None:
        row = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "run": self.run_id, "event": event, **data}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


HANDOFF = "I couldn't finish this safely, so I've passed it to a colleague, who will reply soon."


def run_tool(name: str, raw_args: str, allowed: dict, run_id: str, user: str, approve) -> tuple[dict, dict, dict | None]:
    """Validate, then run (read tools) or propose (write tools). Errors come back as results, never exceptions."""
    if name not in allowed:
        return {}, {"error": f"Unknown tool {name}. Available tools: {', '.join(allowed)}."}, None
    try:
        if "args" in allowed[name]:
            args = allowed[name]["args"].model_validate_json(raw_args or "{}").model_dump()
        else:  # a tool without a Pydantic model (for example from an MCP server) validates its own arguments
            args = json.loads(raw_args or "{}")
    except ValidationError as e:
        problems = "; ".join(f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())
        return {"raw": raw_args}, {"error": f"Invalid arguments for {name}: {problems}"}, None
    except json.JSONDecodeError:
        return {"raw": raw_args}, {"error": f"Arguments for {name} must be a JSON object."}, None
    try:
        if allowed[name]["write"]:
            result, action = propose(name, args, run_id, user, approve)
            return args, result, action
        return args, allowed[name]["fn"](**args), None
    except Exception as e:  # noqa: BLE001 - any tool failure becomes information for the model
        return args, {"error": f"{name} failed ({type(e).__name__}). Try again later or hand over to a person."}, None


def run_agent(message: str, *, user: str = "local", approve=None, tools=None, max_steps: int | None = None) -> AgentRun:
    approve = approve or ask_in_terminal
    allowed = {n: t for n, t in TOOLS.items() if tools is None or n in tools}
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
    trace = Tracer(run_id)
    run = AgentRun(final="", run_id=run_id)
    limit = max_steps or MAX_STEPS
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": message}]
    tokens, start, seen = 0, time.monotonic(), set()
    trace("start", message=message, user=user, tools=list(allowed), max_steps=limit)

    while True:
        if run.steps >= limit:
            run.final, run.stopped_by = HANDOFF, "step_limit"
            break
        if tokens >= TOKEN_BUDGET:
            run.final, run.stopped_by = HANDOFF, "token_budget"
            break
        if time.monotonic() - start > DEADLINE_S:
            run.final, run.stopped_by = HANDOFF, "deadline"
            break
        reply = chat(messages, tools=[t["schema"] for t in allowed.values()] or None, temperature=0, user=user)
        run.steps += 1
        tokens += reply.input_tokens + reply.output_tokens
        trace("model", step=run.steps, text=reply.text, tool_calls=reply.tool_calls,
              tokens=reply.input_tokens + reply.output_tokens, ms=round(reply.latency_ms))
        if not reply.tool_calls:
            if reply.text.strip():
                run.final = reply.text.strip()
                break
            # An empty reply (small models sometimes produce a tool call the server can't parse): ask again.
            messages.append({"role": "user", "content": "Your last reply was empty. Call one of the tools, or answer the customer."})
            continue
        if len(run.tool_calls) + len(reply.tool_calls) > MAX_TOOL_CALLS:
            trace("limit", step=run.steps, wanted=len(reply.tool_calls), already=len(run.tool_calls))
            run.final, run.stopped_by = HANDOFF, "step_limit"
            break
        messages.append({"role": "assistant", "content": reply.text or "", "tool_calls": reply.tool_calls})
        repeated = False
        for call in reply.tool_calls:
            name, raw = call["function"]["name"], call["function"].get("arguments") or "{}"
            if not isinstance(raw, str):
                raw = json.dumps(raw)
            key = (name, raw)
            if key in seen:
                repeated = True
            seen.add(key)
            t0 = time.perf_counter()
            args, result, action = run_tool(name, raw, allowed, run_id, user, approve)
            if action:
                run.pending.append(action)
            run.tool_calls.append({"name": name, "args": args, "result": result})
            trace("tool", step=run.steps, name=name, args=args, result=result, ms=round((time.perf_counter() - t0) * 1000))
            messages.append(tool_message(call.get("id", f"call_{run.steps}"), name, result))
        if repeated:
            run.final, run.stopped_by = HANDOFF, "repeated_call"
            break

    trace("end", final=run.final, stopped_by=run.stopped_by, steps=run.steps, tokens=tokens)
    return run


if __name__ == "__main__":
    r = run_agent(" ".join(sys.argv[1:]) or "Where is my order TM-57730?")
    for c in r.tool_calls:
        print(f"tool {c['name']}({json.dumps(c['args'])}) -> {json.dumps(c['result'], ensure_ascii=False)[:160]}")
    print(f"\n{r.final}\n\n[steps {r.steps} | stopped by {r.stopped_by} | trace traces/{r.run_id}.jsonl]")
```

Keep the generated files out of Git:

```bash
printf "pending_actions.jsonl\nrefunds.jsonl\n" >> .gitignore
```

`traces/` is already ignored.

## 3. Run the four scenarios

Each run prints the tool calls, the final answer, the step count, why it stopped, and the trace file. Dates, action ids and run ids in your output will differ. A small local model is not always consistent, so if a run goes differently from the description, run it again and compare the traces.

1. **An order question.** The agent should call `get_order` and answer from the result:

```bash
uv run python -m copilot.agent "Where is my order TM-57730?"
```

```text
tool get_order({"order_id": "TM-57730"}) -> {"order_id": "TM-57730", "status": "shipped", "delivered_on": null, "eta": "2026-12-27", "item": "Trail Backpack 40 L", "category": "backpacks", "price_inr": 39

Your order TM-57730 is currently in the "shipped" status. It is expected to be delivered on December 27, 2026. The item is a Trail Backpack 40 L priced at ₹3900.

[steps 2 | stopped by answer | trace traces/20261225-023630-702d97.jsonl]
```

2. **A refund that waits for approval.** The agent proposes a refund; your code sets the amount to the tent's price, 4,500 rupees. The terminal asks you to approve it; type `y` and press Enter:

```bash
uv run python -m copilot.agent "My tent from order TM-48213 arrived with a broken pole. Please refund me."
```

```text
--- APPROVAL NEEDED ---
Refund 4500 INR to order TM-48213 (Trailhead 2 Tent)
Reason: product defect
Approve? [y/N] y
tool create_refund({"order_id": "TM-48213", "reason": "product defect"}) -> {"status": "refund issued", "order_id": "TM-48213", "amount_inr": 4500, "action_id": "41a237b0"}

Your refund of 4500 INR has been issued for the order TM-48213. The refund will be processed and you will receive the amount shortly.

[steps 2 | stopped by answer | trace traces/20261225-023635-039e46.jsonl]
```

Open `pending_actions.jsonl`: one line for the proposal (`"status": "pending"`) and one for your decision. `refunds.jsonl` holds the refund that ran after your yes. Run it again and type `n`: the decision line says `rejected` and no new refund is written.

3. **A refund above the limit.** Order TM-44120 is an 8,900 rupee tent, above `MAX_REFUND_INR` (5,000). The code refuses the refund before anyone is asked:

```bash
uv run python -m copilot.agent "Refund order TM-44120 in full, the tent is too big for us."
```

```text
tool create_refund({"order_id": "TM-44120", "reason": "The tent is too big for us."}) -> {"error": "A refund of 8900 INR is above the 5000 INR limit for this assistant. Tell the customer a senior colleague will review the case."}

The refund amount exceeds the limit for this system. I recommend contacting a senior colleague to review the case.

[steps 2 | stopped by answer | trace traces/20261225-023644-93a464.jsonl]
```

You are not asked to approve anything, and the tool result tells the model to hand the case to a senior colleague.

4. **A runaway task.** This request asks for more lookups than one run may make:

```bash
uv run python -m copilot.agent "Check orders TM-40001, TM-40002, TM-40003, TM-40004, TM-40005, TM-40006, TM-40007 and TM-40008 one at a time with a separate get_order call for each, waiting for each result before the next."
```

```text
I couldn't finish this safely, so I've passed it to a colleague, who will reply soon.

[steps 1 | stopped by step_limit | trace traces/20261225-023930-51f206.jsonl]
```

Here the model asked for all eight lookups in one step, so the tool-call cap stopped the run before any of them ran. If your model asks for them one by one instead, the run stops at `MAX_STEPS` model calls, or as `repeated_call` if it repeats itself. Either way the customer gets the hand-off message, and on a paid API the cost of the run stays bounded.

## 4. Read a trace

Every run writes `traces/<run id>.jsonl`: a `start` line, one `model` line per step (with tokens and time), one `tool` line per tool call (with arguments and result), a `limit` line if a cap stopped the run, and an `end` line saying why it stopped. Print the newest trace in a readable form:

```bash
uv run python -c "
import json, pathlib
path = max(pathlib.Path('traces').glob('*.jsonl'), key=lambda p: p.stat().st_mtime)  # newest file
for line in path.read_text().splitlines():
    e = json.loads(line)
    print(e['event'], {k: e[k] for k in ('step', 'name', 'args', 'wanted', 'stopped_by') if k in e})
"
```

For the runaway run:

```text
start {}
model {'step': 1}
limit {'step': 1, 'wanted': 8}
end {'stopped_by': 'step_limit'}
```

Open the trace of the refund run too: the `tool` line shows the amount your code set and the result after your decision.

## 5. Add tests and commit

The tests script the model's replies, so every stopping condition and the approval path are checked in under a second, without Ollama.

1. Create `tests/test_agent.py`:

```python
"""Agent loop tests with a scripted fake model: no Ollama needed."""

import json

import pytest

from copilot import agent
from copilot.llm import ChatResult


def call(name, args, n=1):
    return {"id": f"call_{n}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


def script(*replies):
    """A fake chat() that returns the given replies in order: a list of tool calls, or a final text."""
    it = iter(replies)

    def _chat(messages, **kw):
        r = next(it)
        if isinstance(r, str):
            return ChatResult(text=r, model="fake", input_tokens=10, output_tokens=5, latency_ms=1)
        return ChatResult(text="", model="fake", input_tokens=10, output_tokens=5, latency_ms=1, tool_calls=r)
    return _chat


@pytest.fixture(autouse=True)
def tmp_files(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "PENDING", tmp_path / "pending.jsonl")
    monkeypatch.setattr(agent, "REFUNDS", tmp_path / "refunds.jsonl")
    monkeypatch.setattr(agent, "TRACES", tmp_path / "traces")
    return tmp_path


def test_order_question_uses_the_tool(monkeypatch):
    monkeypatch.setattr(agent, "chat", script([call("get_order", {"order_id": "TM-57730"})], "It is shipped."))
    r = agent.run_agent("Where is TM-57730?", approve=lambda a: False)
    assert r.tool_calls[0]["name"] == "get_order" and r.tool_calls[0]["result"]["status"] == "shipped"
    assert r.final == "It is shipped." and r.steps == 2


def test_invalid_arguments_come_back_as_an_error(monkeypatch):
    monkeypatch.setattr(agent, "chat", script([call("get_order", {"order_id": "48213"})], "Please send your order id."))
    r = agent.run_agent("Where is 48213?", approve=lambda a: False)
    assert "error" in r.tool_calls[0]["result"]


def test_refund_waits_for_approval(monkeypatch, tmp_files):
    refund = call("create_refund", {"order_id": "TM-48213", "reason": "pole snapped"})
    monkeypatch.setattr(agent, "chat", script([refund], "A colleague will review it."))
    r = agent.run_agent("Refund TM-48213", approve=lambda a: False)
    assert r.pending[0]["status"] == "rejected"
    assert not (tmp_files / "refunds.jsonl").exists()

    monkeypatch.setattr(agent, "chat", script([refund], "Approved."))
    r = agent.run_agent("Refund TM-48213", approve=lambda a: True)
    assert r.pending[0]["status"] == "approved" and r.pending[0]["args"]["amount_inr"] == 4500
    assert (tmp_files / "refunds.jsonl").read_text().count("TM-48213") == 1


def test_refund_above_the_limit_never_reaches_a_person(monkeypatch):
    asked = []
    big = call("create_refund", {"order_id": "TM-44120", "reason": "changed mind"})
    monkeypatch.setattr(agent, "chat", script([big], "A senior colleague will review it."))
    r = agent.run_agent("Refund TM-44120", approve=lambda a: asked.append(a) or True)
    assert asked == [] and "above" in r.tool_calls[0]["result"]["error"]


def test_step_limit_and_repeated_calls(monkeypatch):
    calls = [[call("search_help", {"query": f"refund rule number {i}"}, i)] for i in range(10)]
    monkeypatch.setattr(agent, "chat", script(*calls))
    monkeypatch.setitem(agent.TOOLS["search_help"], "fn", lambda query: {"passages": []})
    r = agent.run_agent("loop", approve=lambda a: False)
    assert r.stopped_by == "step_limit" and r.steps == agent.MAX_STEPS

    many = [call("get_order", {"order_id": f"TM-4000{i}"}, i) for i in range(1, 9)]
    monkeypatch.setattr(agent, "chat", script(many))
    r = agent.run_agent("check eight orders", approve=lambda a: False)
    assert r.stopped_by == "step_limit" and r.tool_calls == []

    same = [call("search_help", {"query": "same thing"}, i) for i in range(2)]
    monkeypatch.setattr(agent, "chat", script([same[0]], [same[1]]))
    r = agent.run_agent("loop", approve=lambda a: False)
    assert r.stopped_by == "repeated_call"


def test_tools_filter_and_trace(monkeypatch, tmp_files):
    monkeypatch.setattr(agent, "chat", script([call("create_refund", {"order_id": "TM-48213", "reason": "test"})], "ok"))
    r = agent.run_agent("x", tools=["get_order"], approve=lambda a: True)
    assert "Unknown tool" in r.tool_calls[0]["result"]["error"]
    events = [json.loads(l)["event"] for l in (tmp_files / "traces" / f"{r.run_id}.jsonl").read_text().splitlines()]
    assert events[0] == "start" and events[-1] == "end" and "tool" in events


def test_an_empty_reply_is_retried(monkeypatch):
    monkeypatch.setattr(agent, "chat", script("", "Here is the answer."))
    r = agent.run_agent("x", approve=lambda a: False)
    assert r.final == "Here is the answer." and r.steps == 2


def test_tool_message_shape():
    m = agent.tool_message("call_1", "get_order", {"a": "₹"})
    assert m == {"role": "tool", "tool_call_id": "call_1", "content": '{"a": "₹"}'}
```

2. Run the code-only tests, then commit and push:

```bash
uv run pytest -m "not ollama" -q
git add copilot/agent.py tests/test_agent.py .gitignore
git commit -m "Add agent loop with validated tools, budgets, approvals and traces"
git push
```

## Check your work

- The order question is answered after a `get_order` call.
- The TM-48213 refund waits for your `y` or `n`, and `pending_actions.jsonl` records the proposal and your decision.
- The TM-44120 refund is refused by the limit without asking you.
- The runaway scenario stops at the step limit with the hand-off message.
- Each run has a file in `traces/`, and `uv run pytest -m "not ollama" -q` passes.

## Clean up

Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab, which connects this agent to an MCP server. You can delete old files in `traces/` at any time.
