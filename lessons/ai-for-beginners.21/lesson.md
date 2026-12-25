# Build your own MCP server in Python

Your team keeps leave balances in a small system, and people keep asking an AI assistant, "How many leave days do I have left?" The assistant can't see that system. You could build a separate tool integration for each AI app your colleagues use. Or you could build one small **MCP server**, and every app that speaks the Model Context Protocol can use it. That takes about twenty lines of Python.

## What you build

The **Model Context Protocol (MCP)** is an open standard for connecting AI apps to tools and data. An MCP **server** offers three kinds of things:

| Kind | What it is | Example |
|---|---|---|
| **Tools** | Functions the AI can call | `get_leave_balance(employee_id)` |
| **Resources** | Data the AI app can read | The text of the leave policy |
| **Prompts** | Ready-made templates a user can pick | "Draft a leave request" |

An MCP **client** is the AI app that connects to your server: a desktop assistant such as Claude Desktop, an IDE, or a coding agent. The client lists your tools, and the model asks for them through tool calling, just as in plain tool calling, except that the tools now live in your server.

## The official Python SDK

The official Python SDK is the `mcp` package. Its high-level server class is `MCPServer` (in version 1 of the SDK, and in many older tutorials, the same class was called `FastMCP`). You create a server, then decorate ordinary Python functions:

- `@mcp.tool()` turns a function into a tool. Its **name**, **type hints** and **docstring** become the tool's name, input schema and description. No JSON Schema by hand.
- `@mcp.resource("policy://leave")` turns a function into a resource with that address.

## The server

Set up a project with `uv` (a fast Python project tool) and add the SDK with its command-line extras:

```bash
uv init mcp-hello
cd mcp-hello
uv add "mcp[cli]"
```

Then write `server.py`:

```python
from mcp.server import MCPServer

mcp = MCPServer("leave-helper")

BALANCES = {"E001": 12, "E002": 4}


@mcp.tool()
def get_leave_balance(employee_id: str) -> str:
    """Return the number of annual leave days left for an employee id such as E001."""
    if employee_id not in BALANCES:
        return f"Unknown employee id: {employee_id}"
    return f"{employee_id} has {BALANCES[employee_id]} days of annual leave left."


@mcp.resource("policy://leave")
def leave_policy() -> str:
    """The short leave policy text."""
    return "Annual leave must be approved by your manager before you book travel."


if __name__ == "__main__":
    mcp.run()
```

The tool checks its input: an unknown id returns a clear message instead of failing. Both the tool and the resource only read data.

## Transports: how clients connect

- **stdio**: the client app starts your server as a program on the same computer and talks to it through standard input and output. This is the default; `mcp.run()` uses it. Use it for local servers.
- **Streamable HTTP**: your server runs as a web service that clients reach over the network. Start it with `mcp.run(transport="streamable-http")`. Use it when other people or machines need to connect.

The older HTTP with Server-Sent Events transport is deprecated; use Streamable HTTP for new network servers.

## Test with the MCP Inspector

Before any AI is involved, test the server with the **MCP Inspector**, a web page that connects to your server like a client would:

```bash
npx @modelcontextprotocol/inspector uv run server.py
```

Or, with the CLI extras installed:

```bash
uv run mcp dev server.py
```

In the Inspector, connect, open the Tools tab, list the tools, and call `get_leave_balance` with `E001`. You see the raw result: "E001 has 12 days of annual leave left." Try `E999` and you should see your clear error. Open the Resources tab and read `policy://leave`. If something is wrong here, it will be wrong in the AI app too, and it is much easier to see here.

## Connect it to an AI app

Each MCP client has a config file where you list servers. For Claude Desktop it is `claude_desktop_config.json`, opened from its developer settings:

```json
{
  "mcpServers": {
    "leave-helper": {
      "command": "uv",
      "args": ["--directory", "/path/to/mcp-hello", "run", "server.py"]
    }
  }
}
```

Replace `/path/to/mcp-hello` with the full path to your project folder, then restart the app. Ask "How many leave days does E001 have left?" and the app asks your permission to call the tool. IDEs and coding agents use a similar entry in their own MCP settings; check each app's current documentation for where it goes.

## Keep it safe

- **Expose only what is needed**: one narrow job per tool.
- **Validate inputs**, as the unknown-id check does.
- **Read-only by default**: a tool that changes data should be a separate, deliberate choice, with the client asking a person to approve it.
- Never put keys or passwords in the server code; read them from environment variables.

## Try it

1. Create a GitHub repository named `mcp-hello` and open it in a Codespace (or use your own computer with Python and Node.js).
2. Run the `uv` commands above and create `server.py`.
3. Start the Inspector, call the tool with `E001` and `E999`, and read the resource.
4. Add a second read-only tool, such as a word counter, and test it in the Inspector.
5. Clean up: stop the Codespace, and delete it and the repository if you don't want to keep them.

## Common mistakes

- Testing only through the AI app, where errors are hard to see.
- Vague docstrings, so the model doesn't know when to call the tool.
- A relative path in the client config, so the app can't start the server.
- Printing debug text to standard output in a stdio server, which breaks the connection. Log to standard error instead.

## Key terms

- **MCP server**: a program that offers tools, resources and prompts over the Model Context Protocol.
- **MCP client**: the AI app that connects to servers.
- **Tool**, **resource**, **prompt**: something to call, something to read, a ready-made template.
- **stdio** and **Streamable HTTP**: the local and network transports.
- **MCP Inspector**: a testing tool that connects to a server and shows raw results.
