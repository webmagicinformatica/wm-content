# MCP beyond the basics: tools, resources and prompts in one server

Your support assistant needs order lookups. So does the internal chat bot, the coding agent your team uses, and a desktop assistant on the support lead's laptop. Writing the same integration four times, once per app, is slow and each copy drifts. The **Model Context Protocol (MCP)** solves this: you write one **server** for your order system, and any app that speaks MCP can use it.

## What MCP is

MCP is an **open standard** for connecting AI applications to the systems that hold context and actions. It was introduced by Anthropic and is now governed by the **Agentic AI Foundation**, under the Linux Foundation. Many assistants, IDEs and agent frameworks support it.

Three roles:

- the **host**: the AI application the user works in (a chat app, an IDE, your own agent);
- the **client**: the connector inside the host that keeps one connection to one server;
- the **server**: your program that exposes features from a system, such as orders or a help centre.

## Three server features

A server can offer three kinds of feature, and each one is controlled by a different party:

| Feature | What it is | Who decides to use it | TrailMart example |
|---|---|---|---|
| **Tools** | Actions the model can call, with a JSON Schema for arguments | The **model** | `get_order(order_id)`, `search_help(query)` |
| **Resources** | Read-only data the app can load, addressed by a URI | The **application** | `policy://returns`, the full returns policy |
| **Prompts** | Reusable templates with arguments | The **user** picks one | `draft_reply(order_id, tone)` |

Keeping them apart matters. A tool is something the model may decide to run. A resource is context the app attaches, for example when the user pins the returns policy to a conversation. A prompt is a ready-made instruction the user chooses from a menu.

## Transports

MCP messages are JSON-RPC, carried over a **transport**:

- **stdio**: the client starts the server as a local process and talks through standard input and output. Good for local tools and development. No network port is opened.
- **Streamable HTTP**: the server runs as a web service, usually behind HTTPS, and many clients connect to it. Good for remote, shared servers.

The older HTTP+SSE transport is **deprecated**; new servers use Streamable HTTP.

## The current specification

The current MCP specification is dated **2026-07-28**. Its main changes:

- requests are **stateless at the protocol layer**, which makes servers easier to run behind load balancers;
- a **feature lifecycle** and deprecation policy, so features are retired in a predictable way;
- an **extensions framework** for optional capabilities outside the core;
- **Roots, Sampling and Logging** are deprecated, along with the HTTP+SSE transport;
- stricter OAuth checks for remote servers.

Always check the specification's changelog before relying on a feature.

## Build with an official SDK

Official SDKs exist for Python, TypeScript and other languages. In Python, version 2 of the `mcp` package (which supports the 2026-07-28 revision) has the **MCPServer** class, where decorators turn ordinary functions into features, and type hints and docstrings become the schema and description. Older tutorials call it FastMCP; that name was replaced in version 2:

```python
from mcp.server import MCPServer

mcp = MCPServer("trailmart")

@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up one TrailMart order by id, like TM-48213."""
    return ORDERS.get(order_id, {"error": "No such order. Ids look like TM-12345."})

@mcp.resource("policy://returns")
def returns_policy() -> str:
    """The full TrailMart returns policy."""
    return open("data/helpcenter/returns.md").read()

@mcp.prompt()
def draft_reply(order_id: str, tone: str = "friendly") -> str:
    return f"Draft a {tone} reply about order {order_id}. Cite the returns policy."

if __name__ == "__main__":
    mcp.run()
```

`mcp.run()` serves over stdio by default; `mcp.run("streamable-http")` serves the same server over Streamable HTTP.

## Test with the MCP Inspector

Before connecting a real client, open your server in the **MCP Inspector**, a browser-based testing tool from the MCP project. It connects to your server, lists its tools, resources and prompts, and lets you call each one with arguments you type. You see exactly what a client sees, including schemas and errors. With Node.js installed, `npx @modelcontextprotocol/inspector` starts it.

## How a client uses the server

Under the 2026-07-28 revision the protocol layer is stateless: there is no session to set up first. Each request carries the protocol version and the client's capabilities. The client **lists** the tools, resources and prompts, passes the tool definitions to the model, and calls a tool when the model asks. Your agent loop doesn't change: the tools simply come from the server instead of being written into your code.

## Try it

1. Create a Python project and add the `mcp` package.
2. Write a server with one tool, one resource and one prompt, as above.
3. Open it in the MCP Inspector and call the tool with a valid and an invalid order id.
4. Read the resource and fill in the prompt's arguments.
5. Stop the server. Nothing else needs cleaning up.

## Common mistakes

- Making everything a tool, including read-only reference documents that should be resources.
- Using the deprecated HTTP+SSE transport for a new server.
- Vague tool descriptions: the model still chooses from names and descriptions.
- Connecting a real client before testing the server in the Inspector.

## Key terms

- **MCP host, client and server**: the AI app, its connector, and your program that exposes features.
- **Tool**: an action the model can call.
- **Resource**: read-only data addressed by a URI.
- **Prompt**: a reusable template the user picks.
- **Transport**: how messages travel: stdio or Streamable HTTP.
