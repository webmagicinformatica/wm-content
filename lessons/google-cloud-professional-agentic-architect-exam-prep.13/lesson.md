# Tools in ADK: function tools, built-in tools and MCP toolsets

A customer writes "What's happening with ticket T-1001?" Your agent has one tool that looks up tickets and another that searches help articles. It searches the articles. Nothing is wrong with your code. The model picked a tool based on what it was told about each one. This page covers the three kinds of tools in the Agent Development Kit (ADK). It also shows how to describe and shape them, so the model calls the right one and can use what comes back.

## What a tool is

A tool is code the model can ask to run. The model never runs it itself. During a turn, the model returns a function call: the tool's name and the arguments. ADK runs the code and sends the result back to the model as a new event. The model then decides what to do next: call another tool, or answer. You saw these events in the ADK web UI when you built your first agent.

ADK gives you three main kinds of tools:

| Kind | What you provide | Typical use |
|---|---|---|
| Function tool | A Python function | Your own logic and systems |
| Built-in tool | Nothing; you add it to an agent | Google Search grounding, code execution |
| MCP toolset | Connection details for an MCP server | Tools that already exist as MCP servers |

## Function tools

A function tool is an ordinary Python function. When you put the function in an agent's `tools` list, ADK wraps it as a `FunctionTool`. It builds the tool's schema from three things:

- the **function name**, which becomes the tool name;
- the **type hints** on the arguments, which become the parameter types;
- the **docstring**, which becomes the description the model reads.

You don't write the schema by hand. That makes the function signature and the docstring the tool's contract.

A function can also take a parameter named `tool_context` of type `ToolContext`. ADK passes it in and hides it from the model. You use it to read and write session state, which comes up when we look at sessions and memory.

## Names and descriptions decide which tool runs

The model chooses a tool by reading every tool's name and description next to the user's message. Vague or overlapping descriptions make it guess. Write each docstring as an instruction:

- what the tool does, in one sentence;
- when to use it, with an example input;
- when not to use it, if another tool is close;
- what each argument means, and its format;
- what the result contains.

Prefer specific verb-and-noun names such as `get_ticket_status` over names like `lookup` or `helper`. Keep arguments few and simple (strings, numbers, booleans, lists), so the model can fill them in correctly.

## Built-in tools and their limits

Built-in tools come ready made:

- **Google Search grounding** (`google_search`) lets the model search the web for fresh facts and ground its answer in the results.
- **Code execution** (`BuiltInCodeExecutor`, set as the agent's `code_executor`) lets the model write and run code. This helps with exact calculations and data handling.

These tools rely on features of Gemini models, not on code you host. The ADK documentation lists limitations on how they combine with other tools in the same agent. The rules have changed across releases, so check the current documentation before you design around them. A common pattern is to give the built-in tool its own small agent, then wrap that agent with `AgentTool`. Your main agent can then call it like any other tool. Grounding with Google Search also has its own display requirements and terms; check the current documentation.

## MCP toolsets

The Model Context Protocol (MCP) is an open standard for exposing tools to agents. Many tools already exist as MCP servers. An `McpToolset` connects to one server, lists its tools and adds each of them to your agent.

- **Local servers** run as a process on the same machine and talk over standard input and output (stdio). Use `StdioConnectionParams`.
- **Remote servers** run elsewhere and talk over HTTP. Use `StreamableHTTPConnectionParams` with the server's URL.

Use `tool_filter` to expose only the tools the agent needs. Fewer tools means fewer wrong choices and less that can go wrong.

```python
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

docs_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp/help-docs"],
        ),
    ),
    tool_filter=["list_directory", "read_text_file"],
)
```

This starts the open-source filesystem MCP server with `npx` (Node.js, which Cloud Shell includes) and allows only two of its tools. Create the folder first with `mkdir -p /tmp/help-docs`. Then add `docs_tools` to the agent's `tools` list next to your functions. Class and module names in ADK have changed between versions, so check the current ADK documentation if an import fails.

## Results and errors the model can act on

What a tool returns is what the model reasons about next.

- Return a **dictionary**. ADK recommends it. If you return something else, ADK wraps it in a dictionary under a `result` key.
- Include a **status** field such as `"success"` or `"error"`.
- On failure, add an **error message** that says what to do next, for example "No ticket T-9999. Ask the customer to check the id."
- Catch expected problems inside the tool. An unhandled exception gives the model nothing useful to work with.
- Keep results small. Return the fields the model needs, not a whole database row.

## Worked example: two tools for a support desk

```python
from google.adk.agents import Agent

TICKETS = {"T-1001": "open", "T-1002": "resolved"}

ARTICLES = {
    "password": "To reset your password, open Settings, then Security, and choose Reset password.",
    "invoice": "Invoices are under Billing, where you can download each one.",
}


def get_ticket_status(ticket_id: str) -> dict:
    """Look up the current status of one support ticket.

    Use this when the customer gives a ticket id such as T-1001.
    Do not use it for general how-to questions.

    Args:
        ticket_id: The ticket id, for example "T-1001".

    Returns:
        A dict with "status" and either "ticket_status" or "error_message".
    """
    status = TICKETS.get(ticket_id.strip().upper())
    if status is None:
        return {"status": "error",
                "error_message": f"No ticket {ticket_id}. Ask the customer to check the id."}
    return {"status": "success", "ticket_status": status}


def search_help_articles(query: str) -> dict:
    """Search the help centre for how-to answers.

    Use this for general questions, such as how to reset a password.
    Do not use it for questions about a specific ticket.

    Args:
        query: A few keywords from the customer's question.

    Returns:
        A dict with "status" and either "articles" or "error_message".
    """
    hits = [text for key, text in ARTICLES.items() if key in query.lower()]
    if not hits:
        return {"status": "error",
                "error_message": "No matching article. Offer to open a ticket."}
    return {"status": "success", "articles": hits}


root_agent = Agent(
    name="support_desk",
    model="gemini-2.5-flash",  # use a current Gemini model name
    instruction="You help customers with support tickets and how-to questions. "
                "Use the tools and never guess a ticket status.",
    tools=[get_ticket_status, search_help_articles],
)
```

If that model name is no longer available, replace it with a current Gemini model from Model Garden. Ask "What is the status of T-1001?" and the events show a call to `get_ticket_status`. Ask "How do I reset my password?" and the model calls `search_help_articles`. Ask about T-9999 and the tool returns an error with a next step. The agent then asks the customer to check the id instead of inventing a status.

## Try it

1. Open Cloud Shell in your lab project. Go to the folder that holds the agent folder from your first ADK agent, and activate its virtual environment.
2. Replace the contents of the agent's `agent.py` with the worked example. Keep the rest of the folder (`__init__.py` and any `.env` file) as it was.
3. Run `adk web` from the parent folder. Open **Web Preview > Change port**, enter `8000` and open the preview.
4. Ask about T-1001, then how to reset a password, then about T-9999. Open each tool call in the events panel and check the arguments and the result.
5. Change the docstring of `search_help_articles` to `"""Look things up."""`, restart `adk web` and ask about T-1001 again. Note whether the model still picks the right tool, then restore the docstring.
6. Clean up: stop `adk web` with Ctrl+C. Nothing was created in your project. The only cost was a few small model calls; check the current pricing page for rates.

## Exam tips

- If an agent calls the wrong tool, fix the tool names and docstrings before you change the model or the instruction.
- ADK builds a function tool's schema from the function name, type hints and docstring. There is no separate schema to write.
- Built-in tools such as Google Search grounding and code execution have restrictions on combining with other tools. Wrapping a built-in tool's agent with `AgentTool` is the usual workaround.
- `McpToolset` connects to local (stdio) or remote (HTTP) MCP servers, and `tool_filter` limits which of the server's tools the agent sees.
- Tools should return dictionaries with a status and an actionable error message, not raise unhandled exceptions.

## Key terms

- **Function tool**: a Python function an agent can call; ADK wraps it as a `FunctionTool`.
- **Built-in tool**: a ready-made capability such as Google Search grounding or code execution.
- **McpToolset**: an ADK toolset that connects to an MCP server and exposes its tools to an agent.
- **tool_filter**: an `McpToolset` option listing the only server tools the agent may use.
- **AgentTool**: a wrapper that lets one agent call another agent as a tool.
- **Structured result**: a dictionary with a status and clear fields or error messages that the model can act on.
