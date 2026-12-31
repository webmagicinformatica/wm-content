# Lab: Build an MCP server for TrailMart and a skill that uses it

**Goal.** Expose TrailMart's order lookup and help-centre search through the Model Context Protocol, so any MCP-capable app can use them. You build a server with the official Python SDK (two tools, one resource, one prompt), test every feature in the MCP Inspector over stdio and then over Streamable HTTP, connect your agent to the server as an MCP client so it discovers its tools, and write an Agent Skill for returns that loads with progressive disclosure.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. The MCP Inspector runs with `npx` (Node.js is already installed in a Codespace). No API key or paid service. Time: about 45 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab, where `copilot/agent.py` runs the agent loop:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
uv run python scripts/make_orders.py
```

## 1. Add the MCP SDK and write the server

1. Add the official MCP Python SDK:

```bash
uv add "mcp[cli]"
uv run python -c "import importlib.metadata as m; print(m.version('mcp'))"
```

This lab uses version 2 of the SDK (the command prints 2.x), which supports the 2026-07-28 protocol revision. In version 2 the high-level server class is `MCPServer`, imported from `mcp.server`. Older tutorials call it `FastMCP` and import it from `mcp.server.fastmcp`; that import fails on version 2.

2. Create the folder `mcp_server` with an empty `mcp_server/__init__.py`, then create `mcp_server/server.py`:

```python
"""TrailMart MCP server: order lookup and help-centre search as tools, the returns policy as a
resource, and a reply template as a prompt.

    uv run python -m mcp_server.server              # stdio (a client starts it as a subprocess)
    uv run python -m mcp_server.server --http       # Streamable HTTP on http://127.0.0.1:8000/mcp
"""

import sys
from pathlib import Path

from mcp.server import MCPServer

from copilot.orders import get_order as lookup_order
from copilot.rag.search import hybrid_search

mcp = MCPServer("trailmart", instructions="Order lookup and help-centre search for TrailMart, an outdoor-gear shop.")


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up one TrailMart order by its id, like TM-48213. Returns status, delivery date, item, category and price."""
    try:
        order = lookup_order(order_id)
    except ValueError as e:
        return {"error": str(e)}
    if order is None:
        return {"error": f"No order {order_id}. Check the id with the customer."}
    item = order["items"][0]
    return {"order_id": order["order_id"], "status": order["status"], "delivered_on": order["delivered_on"],
            "eta": order.get("eta"), "item": item["name"], "category": item["category"],
            "price_inr": item["price_inr"], "sale": item["sale"]}


@mcp.tool()
def search_help(query: str) -> dict:
    """Search the TrailMart help centre (returns, delivery, warranty, care, payments). Returns up to 3 passages with ids."""
    chunks = hybrid_search(query, k=3)
    return {"passages": [{"id": c["id"], "text": c["text"][:400]} for c in chunks]}


@mcp.resource("policy://returns", mime_type="text/markdown")
def returns_policy() -> str:
    """The full TrailMart returns and refunds page."""
    return Path("data/helpcenter/returns.md").read_text(encoding="utf-8")


@mcp.prompt()
def draft_reply(order_id: str, issue: str, tone: str = "friendly") -> str:
    """A template for a support reply about one order."""
    return (f"Write a {tone}, short reply (at most 4 sentences) to a TrailMart customer about order {order_id}. "
            f"Their issue: {issue}. First call get_order and search_help; use only what they return, "
            "and include the order id in the reply.")


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run("streamable-http", host="127.0.0.1", port=8000)
    else:
        mcp.run()
```

The decorators do the protocol work. Type hints become each tool's input schema, and docstrings become the descriptions a model reads when choosing a tool, so write them for the model. The resource has a fixed URI, `policy://returns`, which the app (not the model) decides to read. The prompt is a template a person picks, with arguments.

## 2. Test it in the MCP Inspector, then over Streamable HTTP

The Inspector is a browser tool, and how it reaches its own back end has changed between versions, so this guide pins version 2.20.0 (the current one when it was written). If the Inspector won't connect in your browser, skip to step 3: `scripts/mcp_check.py` tests the same tools, resource and prompt from Python.

1. Start the Inspector with your server over stdio:

```bash
npx -y @modelcontextprotocol/inspector@2.20.0 uv run python -m mcp_server.server
```

The first run downloads the Inspector. The terminal then prints `MCP Inspector Web is up and running at:` followed by a URL on port 6274 that ends in `MCP_INSPECTOR_API_TOKEN=...`. In this version the page and its back end share port 6274; older versions printed `MCP_PROXY_AUTH_TOKEN` and used a separate proxy on port 6277, which you would also have to forward and enter in the Inspector's settings. That is why the version is pinned. A message that secrets are stored in a file because no keychain is available is normal in a Codespace. Codespaces forwards the port: open the **Ports** tab, select the globe icon next to port 6274, and add the `?MCP_INSPECTOR_API_TOKEN=...` part from the terminal to the address. The token stops other people from using your Inspector.

2. In the Inspector, the connection is already set to the stdio command you gave (`uv` with the arguments `run python -m mcp_server.server`). Select **Connect**, then test every feature:
   - **Tools**: list the tools. `get_order` and `search_help` appear with their descriptions. Select `get_order`, enter `TM-48213` and run it: you get the tent order as JSON. Run it again with `48213`: you get a helpful error, not a crash.
   - Run `search_help` with `return window for tents`: three passages with ids.
   - **Resources**: list them, select `policy://returns` and read the returns page.
   - **Prompts**: list them, select `draft_reply`, fill in `order_id` and `issue`, and get the prompt.

   The Inspector's layout changes between versions; if a label differs, look for the same three areas: tools, resources and prompts. Stop the Inspector with Ctrl+C in the terminal.

3. Run the same server over Streamable HTTP, the transport for remote servers. In one terminal:

```bash
uv run python -m mcp_server.server --http
```

4. Open a second terminal (the **+** in the terminal panel), and check the server from a Python client. Create `scripts/mcp_check.py`:

```python
"""Connect to the TrailMart MCP server as a client, list what it offers and call each feature once.

    uv run python scripts/mcp_check.py                              # starts the server over stdio
    uv run python scripts/mcp_check.py http://127.0.0.1:8000/mcp    # a server already running over HTTP
"""

import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main(target) -> None:
    async with Client(target) as client:
        tools = await client.list_tools()
        print("tools:    ", [t.name for t in tools.tools])
        resources = await client.list_resources()
        print("resources:", [str(r.uri) for r in resources.resources])
        prompts = await client.list_prompts()
        print("prompts:  ", [p.name for p in prompts.prompts])

        result = await client.call_tool("get_order", {"order_id": "TM-48213"})
        print("\nget_order(TM-48213) ->", result.content[0].text)
        result = await client.call_tool("get_order", {"order_id": "48213"})
        print("get_order(48213)    ->", result.content[0].text)
        policy = await client.read_resource("policy://returns")
        print("\npolicy://returns starts:", policy.contents[0].text[:80].replace("\n", " "), "...")
        prompt = await client.get_prompt("draft_reply", {"order_id": "TM-48213", "issue": "tent pole snapped"})
        print("draft_reply ->", prompt.messages[0].content.text[:100], "...")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = StdioServerParameters(command="uv", args=["run", "python", "-m", "mcp_server.server"])
    asyncio.run(main(target))
```

```bash
cd /workspaces/ai-builder-lab
uv run python scripts/mcp_check.py http://127.0.0.1:8000/mcp
```

```text
tools:     ['get_order', 'search_help']
resources: ['policy://returns']
prompts:   ['draft_reply']

get_order(TM-48213) -> {"order_id":"TM-48213","status":"delivered","delivered_on":"2026-12-15","eta":null,"item":"Trailhead 2 Tent","category":"tents","price_inr":4500,"sale":false}
get_order(48213)    -> {"error":"Order id must look like TM-12345 (TM, a dash, five digits); got '48213'."}

policy://returns starts: # Returns  ## Return window You can return most items within 30 days of delivery ...
draft_reply -> Write a friendly, short reply (at most 4 sentences) to a TrailMart customer about order TM-48213. Th ...
```

Without an argument, the same script starts the server itself over stdio: `uv run python scripts/mcp_check.py`. You can also connect the Inspector to the HTTP server by choosing the Streamable HTTP transport with the URL `http://127.0.0.1:8000/mcp`. Stop the HTTP server with Ctrl+C when you are done.

This server has no authentication, so it listens only on `127.0.0.1`. Before you expose an MCP server on a network, put it behind OAuth and give each client the narrowest permissions it needs.

## 3. Connect the agent to the server

Your agent has its tools written into `copilot/agent.py`. As an MCP client, it can instead discover them at start-up: list the server's tools, turn each into an entry in the agent's `TOOLS` table (name, description, input schema), and call them through the client. The agent loop itself doesn't change.

1. Create `copilot/mcp_tools.py`:

```python
"""Use the tools of any MCP server in the agent: list them, turn each into an entry for agent.TOOLS,
and call them through an MCP client.

    uv run python -m copilot.mcp_agent "Where is my order TM-57730?"
"""

import asyncio
import json

from mcp import Client, StdioServerParameters

TRAILMART = StdioServerParameters(command="uv", args=["run", "python", "-m", "mcp_server.server"])


async def _list(target) -> list:
    async with Client(target) as client:
        return (await client.list_tools()).tools


async def _call(target, name: str, args: dict) -> dict:
    async with Client(target) as client:
        result = await client.call_tool(name, args)
    text = "\n".join(c.text for c in result.content if getattr(c, "text", None))
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {"text": text}
    if result.is_error:
        return {"error": data if isinstance(data, str) else text}
    return data


def load_mcp_tools(target=TRAILMART) -> dict[str, dict]:
    """One agent.TOOLS entry per MCP tool. MCP tools are treated as read-only here (write=False);
    a server that offers write tools needs them marked write=True so they go through approval."""
    registry = {}
    for tool in asyncio.run(_list(target)):
        def fn(_name=tool.name, **args):
            return asyncio.run(_call(target, _name, args))
        registry[tool.name] = {
            "fn": fn,
            "write": False,
            "schema": {"type": "function", "function": {
                "name": tool.name, "description": tool.description or "", "parameters": tool.input_schema}},
        }
    return registry
```

Each call opens a short stdio session, which is simple and fast enough here; a long-running app would keep one session open.

2. Create `copilot/mcp_agent.py`. It loads the MCP tools into the agent and runs it (the `--skills` option is used in the next step):

```python
"""Run the agent with its tools discovered from the TrailMart MCP server, optionally with skills.

    uv run python -m copilot.mcp_agent "Where is my order TM-57730?"
    uv run python -m copilot.mcp_agent --skills "I want to return my tent, order TM-48213. It's unused."
"""

import json
import sys

from copilot import agent
from copilot.mcp_tools import load_mcp_tools


def main(words: list[str]) -> None:
    use_skills = "--skills" in words
    words = [w for w in words if w != "--skills"]
    mcp_tools = load_mcp_tools()
    print("tools from the MCP server:", ", ".join(mcp_tools))
    agent.TOOLS.update(mcp_tools)  # replaces the local get_order and search_help
    names = list(mcp_tools) + ["create_refund"]
    if use_skills:  # only names and descriptions go in the prompt; load_skill fetches the full text when needed
        from copilot import skills  # you write this file in the next step

        found = skills.discover()
        agent.SYSTEM_PROMPT += "\n\n" + skills.skills_summary(found)
        agent.TOOLS["load_skill"] = skills.load_skill_tool(found)
        agent.TOOLS["run_checklist"] = skills.checklist_tool()
        names += ["load_skill", "run_checklist"]
    r = agent.run_agent(" ".join(words) or "Where is my order TM-57730?", tools=names)
    for c in r.tool_calls:
        print(f"tool {c['name']}({json.dumps(c['args'])}) -> {json.dumps(c['result'], ensure_ascii=False)[:160]}")
    print(f"\n{r.final}\n\n[steps {r.steps} | stopped by {r.stopped_by} | trace traces/{r.run_id}.jsonl]")


if __name__ == "__main__":
    main(sys.argv[1:])
```

3. Ask an order question through the server:

```bash
uv run python -m copilot.mcp_agent "Where is my order TM-57730?"
```

```text
tools from the MCP server: get_order, search_help
tool get_order({"order_id": "TM-57730"}) -> {"order_id": "TM-57730", "status": "shipped", "delivered_on": null, "eta": "2026-12-27", "item": "Trail Backpack 40 L", "category": "backpacks", "price_inr": 39

Your order TM-57730 is currently in the "shipped" status. It is expected to be delivered on December 27, 2026.

[steps 2 | stopped by answer | trace traces/20261225-023658-258deb.jsonl]
```

The first line lists the tools discovered from the server. `create_refund` stays a local write tool with its approval step: the MCP tools are treated as read-only.

## 4. Write a skill and load it with progressive disclosure

An Agent Skill is a folder with a `SKILL.md` file: front matter with a `name` and a `description`, then the instructions, plus any scripts they use. Only the name and description sit in the agent's prompt all the time. The body is loaded when a request matches the description. That is progressive disclosure: many skills cost only a line each until one is needed.

1. Create the folders `skills/trailmart-returns/scripts`. Create `skills/trailmart-returns/SKILL.md`:

```markdown
---
name: trailmart-returns
description: Decide and explain TrailMart returns and refunds for one order. Use when a customer wants to return or exchange an item, asks for a refund, or reports a damaged or wrong item.
---

# TrailMart returns

Follow these steps for every return request.

1. Get the order with `get_order`. If the customer gave no order id, ask for it (it looks like TM-12345). Never guess one.
2. Run the checklist with the order id and the item's condition: call the `run_checklist` tool, or on the command line
   `python skills/trailmart-returns/scripts/checklist.py TM-48213 unused`
   Conditions: unused, used, damaged, wrong_item. The script prints the decision; don't override it.
3. Find the policy passage with `search_help` and cite its id in the reply, like [returns#1].
4. Write the reply in at most 4 short sentences:
   - return_allowed: say the return is accepted, how to start it in My Orders, and that the refund follows inspection.
   - return_free_pickup: apologise, and say pickup is free for damaged or wrong items.
   - exchange_only: sale items can be exchanged, not refunded.
   - outside_window or not_returnable: explain the rule kindly, and mention the warranty if the item is a tent or backpack.
   - warranty_claim: a tent or backpack damaged after the 30-day window; explain how to claim under the 2-year warranty (email support@example.com with the order id and photos).
5. To refund, call `create_refund` with the order id and a short reason; the system uses the item price. A person approves every refund; tell the customer it is being reviewed, never that the money has been sent.

Never promise a refund before inspection. For anything this skill does not cover, hand the case to a colleague.
```

2. Create the checklist script `skills/trailmart-returns/scripts/checklist.py`. It uses only the standard library, so any agent that can run a script can use it:

```python
"""The returns checklist as code: prints one decision for an order and the item's condition.
Self-contained (standard library only), so any agent that can run a script can use it.

    uv run python skills/trailmart-returns/scripts/checklist.py TM-48213 unused
"""

import json
import sys
from datetime import date

from pathlib import Path

ORDERS = Path("data/orders.json")  # run from the repository root
WINDOW_DAYS = 30
NOT_RETURNABLE = {"fuel"}
WARRANTY = {"tents": 730, "backpacks": 730}  # days of warranty against manufacturing defects


def decide(order: dict, condition: str) -> tuple[str, str]:
    item = order["items"][0]
    if order["status"] != "delivered":
        return "not_delivered", f"the order is {order['status']}"
    if item["category"] in NOT_RETURNABLE:
        return "not_returnable", "gas canisters and fuel can't be returned"
    days = (date.today() - date.fromisoformat(order["delivered_on"])).days
    if days > WINDOW_DAYS:  # the window comes first: late damage is a warranty case, not a free return
        if condition == "damaged" and days <= WARRANTY.get(item["category"], 0):
            return "warranty_claim", f"delivered {days} days ago, after the {WINDOW_DAYS}-day window; {item['category']} have a 2-year warranty"
        return "outside_window", f"delivered {days} days ago; the window is {WINDOW_DAYS} days"
    if condition in ("damaged", "wrong_item"):
        return "return_free_pickup", f"item reported {condition}"
    if item["sale"]:
        return "exchange_only", "sale items can be exchanged, not refunded"
    if condition == "used":
        return "not_returnable", "items must be unused and in their original packaging"
    return "return_allowed", f"delivered {days} days ago and {condition}"


if __name__ == "__main__":
    order_id, condition = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "unused")
    orders = json.loads(ORDERS.read_text(encoding="utf-8"))
    order = next((o for o in orders if o["order_id"] == order_id.strip().upper()), None)
    if order is None:
        print(json.dumps({"decision": "need_order_id", "why": f"no order {order_id}"}))
        sys.exit(1)
    decision, why = decide(order, condition)
    print(json.dumps({"order_id": order_id, "item": order["items"][0]["name"], "decision": decision, "why": why}))
```

Try it:

```bash
python skills/trailmart-returns/scripts/checklist.py TM-48213 unused
python skills/trailmart-returns/scripts/checklist.py TM-49001 unused
```

The first prints `return_allowed`, the second `exchange_only` (the fleece was a sale item). The script checks the 30-day window before the item's condition, so damage reported late is not a free return: `TM-50117 damaged` prints `outside_window` (boots, delivered 40 days ago), and a tent or backpack in the same situation gets `warranty_claim`, because those have a 2-year warranty.

3. Create the loader `copilot/skills.py`:

```python
"""Agent Skills with progressive disclosure.

At start-up only each skill's name and description (the SKILL.md front matter) go into the system
prompt. The full instructions are loaded when the model calls the load_skill tool for that skill.

    uv run python -m copilot.skills
"""

import json
import re
import subprocess
import sys
from pathlib import Path

SKILLS_DIR = Path("skills")
_FRONT = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.S)


def parse_skill(path: Path) -> dict:
    """Read one SKILL.md: {"name", "description", "body", "dir"}."""
    m = _FRONT.match(path.read_text(encoding="utf-8"))
    if not m:
        raise ValueError(f"{path}: SKILL.md must start with --- front matter ---")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    for key in ("name", "description"):
        if not meta.get(key):
            raise ValueError(f"{path}: front matter needs a {key}")
    return {"name": meta["name"], "description": meta["description"], "body": m.group(2).strip(), "dir": str(path.parent)}


def discover(folder: Path = SKILLS_DIR) -> dict[str, dict]:
    return {s["name"]: s for s in (parse_skill(p) for p in sorted(folder.glob("*/SKILL.md")))}


def skills_summary(skills: dict[str, dict]) -> str:
    """The short list that always sits in the system prompt: one line per skill."""
    lines = [f"- {s['name']}: {s['description']}" for s in skills.values()]
    return "Skills you can load with the load_skill tool when a request matches the description:\n" + "\n".join(lines)


def load_skill_tool(skills: dict[str, dict]) -> dict:
    """A read-only agent.TOOLS entry that returns one skill's full instructions."""
    def load_skill(name: str) -> dict:
        s = skills.get(name)
        if s is None:
            return {"error": f"No skill {name}. Available: {', '.join(skills)}."}
        return {"name": name, "instructions": s["body"], "folder": s["dir"],
                "note": "Follow these steps now, calling the tools they name. Don't show the steps to the customer."}

    return {"fn": load_skill, "write": False, "schema": {"type": "function", "function": {
        "name": "load_skill", "description": "Load the full instructions of one skill by name.",
        "parameters": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"],
                       "additionalProperties": False}}}}


def checklist_tool(skill_dir: str = "skills/trailmart-returns") -> dict:
    """A read-only agent.TOOLS entry that runs the skill's checklist script and returns its decision."""
    def run_checklist(order_id: str, condition: str) -> dict:
        if condition not in ("unused", "used", "damaged", "wrong_item"):
            return {"error": "condition must be one of: unused, used, damaged, wrong_item"}
        out = subprocess.run([sys.executable, f"{skill_dir}/scripts/checklist.py", order_id, condition],
                             capture_output=True, text=True, timeout=30)
        try:
            return json.loads(out.stdout)
        except json.JSONDecodeError:
            return {"error": f"checklist failed: {out.stderr.strip()[-200:]}"}

    return {"fn": run_checklist, "write": False, "schema": {"type": "function", "function": {
        "name": "run_checklist", "description": "Run the TrailMart returns checklist for one order. Returns the decision.",
        "parameters": {"type": "object", "properties": {
            "order_id": {"type": "string", "description": "Like TM-48213"},
            "condition": {"type": "string", "enum": ["unused", "used", "damaged", "wrong_item"]}},
            "required": ["order_id", "condition"], "additionalProperties": False}}}}


if __name__ == "__main__":
    found = discover()
    print(skills_summary(found))
    hidden = sum(len(s["body"]) for s in found.values())
    print(f"\n({hidden} characters of instructions stay out of the prompt until a skill is loaded)\n")
    print(json.dumps(load_skill_tool(found)["fn"]("trailmart-returns"), indent=2)[:300])
```

4. See what the agent's prompt contains before any skill is loaded:

```bash
uv run python -m copilot.skills
```

```text
Skills you can load with the load_skill tool when a request matches the description:
- trailmart-returns: Decide and explain TrailMart returns and refunds for one order. Use when a customer wants to return or exchange an item, asks for a refund, or reports a damaged or wrong item.

(1523 characters of instructions stay out of the prompt until a skill is loaded)

{
  "name": "trailmart-returns",
  "instructions": "# TrailMart returns\n\nFollow these steps for every return request.\n\n1. Get the order with `get_order`. If the customer gave no order id, ask for it (it looks like TM-12345). Never guess one.\n2. Run the checklist with the order id and the item's
```

Only the one-line description is in the prompt; the instructions stay out until loaded.

5. Run a returns task with skills enabled:

```bash
uv run python -m copilot.mcp_agent --skills "I want to return my tent, order TM-48213. It's unused."
```

```text
tools from the MCP server: get_order, search_help
tool load_skill({"name": "trailmart-returns"}) -> {"name": "trailmart-returns", "instructions": "# TrailMart returns\n\nFollow these steps for every return request.\n\n1. Get the order with `get_order`. If the 

The return of your tent, order TM-48213, is accepted. To start the return process, go to My Orders and select "Return this item". For any damaged or wrong items, pickup is free. For sale items, exchanges are available, not refunds. If the item is a tent or backpack, mention the warranty. ...

[steps 3 | stopped by answer | trace traces/20261225-023841-07f31a.jsonl]
```

Look for `load_skill` in the tool calls: the model read the one-line description, decided the request matched, and loaded the instructions only then. Ask an order question with `--skills` and the skill is not loaded.

Now read the answer critically. In this run the 1.5B model loaded the skill but then repeated parts of its steps to the customer instead of calling `get_order` and `run_checklist`. Progressive disclosure worked; following a multi-step skill is beyond a model this small. If your Codespace can run a larger model, set `LLM_MODEL` to it in `.env` and compare the traces. Either way, the checklist script makes the decision in code, so a person or a stronger model gets the same answer from it.

## 5. Commit

```bash
git add mcp_server copilot skills scripts/mcp_check.py pyproject.toml uv.lock
git commit -m "Add TrailMart MCP server, MCP client tools and the returns skill"
git push
```

## Check your work

- The Inspector (or `scripts/mcp_check.py`, if you skipped the Inspector) lists and calls both tools, reads `policy://returns` and gets the `draft_reply` prompt.
- `uv run python scripts/mcp_check.py http://127.0.0.1:8000/mcp` works against the server running over Streamable HTTP.
- `uv run python -m copilot.mcp_agent "Where is my order TM-57730?"` lists the tools discovered from the server and answers through `get_order`.
- `uv run python -m copilot.skills` shows only the skill's description, and the returns task with `--skills` calls `load_skill`.

## Clean up

Stop any server still running with Ctrl+C. Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab.
