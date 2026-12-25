# Lab: Build an MCP server and test it with the Inspector

## Goal

You will build a small MCP server in Python with the official MCP SDK. It offers two read-only tools (a leave-balance lookup and a word counter) and one resource (the leave policy). You will test it with the MCP Inspector, add an input check so a wrong employee id gets a clear error, and push the code to GitHub.

## Where and cost

- **Where:** a GitHub Codespace on your own new repository `mcp-hello`, in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing within GitHub's free monthly Codespaces allowance for personal accounts. A running Codespace uses that allowance, so stop it when you finish (see Clean up). Check GitHub's current billing page for the allowance.
- **Data:** the employees and balances are made up. No AI model and no API key are used in this lab.

## Before you start

- A free GitHub account, signed in.
- No local install is needed. The Codespace comes with Python and Node.js; you will add uv, a fast Python package and project manager, if it is missing.

## 1. Create the repository and open a Codespace

1. On GitHub, select **+** (top right) > **New repository**.
2. **Repository name:** `mcp-hello`. Choose **Public** or **Private**. Tick **Add a README file**. Select **Create repository**.
3. On the repository page, select **Code > Codespaces > Create codespace on main**. A browser editor (VS Code) opens after a minute or two.
4. Open the terminal (**Terminal > New Terminal** from the menu, or it may already be open at the bottom) and check the tools:

```bash
python3 --version
node --version
uv --version || pip install uv
```

You should see a Python version (3.11 or newer), a Node.js version, and a uv version, or pip installing uv. If `uv --version` still fails after the install, close the terminal and open a new one.

5. Set up the project and add the MCP SDK with its command-line tools:

```bash
uv init --bare
uv add "mcp[cli]"
echo ".venv/" > .gitignore
uv run python -c "import mcp; print('MCP SDK ready')"
```

`uv init --bare` creates `pyproject.toml`, the project's description. `uv add` installs the `mcp` package into a private environment in `.venv` and records it in `pyproject.toml` and `uv.lock`. The last line prints `MCP SDK ready`.

## 2. Write the server

1. In the Explorer on the left, create a file named `server.py` (right-click in the file list > **New File**).
2. Paste this first version. It has no input checks yet: you will add them in part 4.

```python
"""mcp-hello: a small, read-only MCP server for Northwind Leaf (made-up data)."""

from mcp.server import MCPServer

mcp = MCPServer("mcp-hello")

# Made-up leave balances, in days.
LEAVE_BALANCES = {
    "NL-001": {"name": "Asha Rao", "annual": 12, "sick": 6},
    "NL-002": {"name": "Ben Okafor", "annual": 4, "sick": 8},
    "NL-003": {"name": "Chen Li", "annual": 18, "sick": 2},
}

LEAVE_POLICY = """Northwind Leaf leave policy (summary, made-up)
- Annual leave: 20 days a year, booked at least 5 working days ahead.
- Sick leave: 10 days a year; a doctor's note is needed after 3 days in a row.
- Unused annual leave: up to 5 days carry over to the next year.
"""


@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    """Look up the remaining leave days for one Northwind Leaf employee.

    Args:
        employee_id: The employee id, for example NL-001.
    """
    record = LEAVE_BALANCES[employee_id]
    return {"employee_id": employee_id, **record}


@mcp.tool()
def count_words(text: str) -> dict:
    """Count the words and characters in a piece of text.

    Args:
        text: The text to count.
    """
    return {"words": len(text.split()), "characters": len(text)}


@mcp.resource("policy://leave")
def leave_policy() -> str:
    """The Northwind Leaf leave policy summary."""
    return LEAVE_POLICY


if __name__ == "__main__":
    mcp.run()
```

What each part does:

- `MCPServer("mcp-hello")` creates the server. (Older versions of the SDK called this class `FastMCP`.)
- `@mcp.tool()` turns a function into a **tool** an AI app can call. The function name, type hints and docstring become the tool's name, input schema and description.
- `@mcp.resource("policy://leave")` publishes read-only data that an app can read by that address.
- `mcp.run()` starts the server over **stdio**: the app that uses it starts it as a program and talks to it through standard input and output.

Both tools only read data. Nothing in this server can change, send or delete anything.

## 3. Test the server with the MCP Inspector

The MCP Inspector is a test tool that connects to your server like an AI app would, so you can list and call its tools yourself.

1. In the terminal, run these three lines. The first two let the Inspector accept your Codespace's forwarded address; the third starts the Inspector with your server.

```bash
export ALLOWED_ORIGINS="https://${CODESPACE_NAME}-6274.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN},http://127.0.0.1:6274,http://localhost:6274"
export MCP_INSPECTOR_ALLOWED_HOSTS="${CODESPACE_NAME}-6274.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
uv run mcp dev server.py
```

The first run downloads the Inspector with npx (answer `y` if asked to install it). Then it prints a line like `MCP Inspector Web is up and running at: http://127.0.0.1:6274?MCP_INSPECTOR_API_TOKEN=...`. The long value after `MCP_INSPECTOR_API_TOKEN=` is a session token: the Inspector page only works with it.

2. Codespaces forwards port **6274** (the Inspector page) to a private web address. Open the **Ports** tab next to the terminal, find port 6274, and select the globe icon (**Open in Browser**). A notification with **Open in Browser** may also appear.
3. The page needs the token. In the new tab's address bar, add `?MCP_INSPECTOR_API_TOKEN=` followed by the token from the terminal to the end of the address, and press Enter. You can also hold Ctrl (Cmd on a Mac) and click the `127.0.0.1:6274` link in the terminal: Codespaces opens it through the forwarded address with the token included.
4. In the Inspector, connect to the server if it is not connected yet (the `mcp-hello` server is already set up by `mcp dev`). Then:
   - Open **Tools** and list them. You should see `get_leave_balance` and `count_words`, each with its description.
   - Select `get_leave_balance`, enter `employee_id`: `NL-002`, and run it. The result is `{"employee_id":"NL-002","name":"Ben Okafor","annual":4,"sick":8}`.
   - Select `count_words`, enter `text`: `Please approve my leave for Friday.`, and run it. The result is `{"words":6,"characters":35}`.
   - Open **Resources** and list them. You should see `leave_policy` with the address `policy://leave`. Read it to see the policy text.
   - Back in **Tools**, run `get_leave_balance` with `NL-999`. You get a generic error (with the current SDK it only says `Error executing tool get_leave_balance`). That tells a user nothing useful. You will fix it next.
5. Stop the Inspector in the terminal with **Ctrl+C**.

The Inspector's screens change between versions; if a button has a different name, look for the same idea (tools, resources, run). If the page stays blank or reports a blocked origin or host, use the command-line Inspector below. It is the same Inspector and needs no browser.

```bash
npx -y @modelcontextprotocol/inspector --cli uv run server.py --method tools/list
npx -y @modelcontextprotocol/inspector --cli uv run server.py --method tools/call --tool-name get_leave_balance --tool-arg employee_id=NL-002
npx -y @modelcontextprotocol/inspector --cli uv run server.py --method tools/call --tool-name count_words --tool-arg "text=Please approve my leave for Friday."
npx -y @modelcontextprotocol/inspector --cli uv run server.py --method resources/list
npx -y @modelcontextprotocol/inspector --cli uv run server.py --method resources/read --uri policy://leave
```

Each command prints JSON with the same results as above. If npx reports that your Node.js version is not supported, run `nvm install --lts`, then try again.

## 4. Add input checks, test again, then commit and push

1. Replace the top import line and the two tool functions in `server.py` with this version. `ToolError` is the SDK's way to send a clear error message back to the app. A plain Python error is hidden behind a generic message, so callers never see what went wrong.

```python
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
```

```python
@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    """Look up the remaining leave days for one Northwind Leaf employee.

    Args:
        employee_id: The employee id, for example NL-001.
    """
    clean_id = employee_id.strip().upper()
    if clean_id not in LEAVE_BALANCES:
        raise ToolError(
            f"Unknown employee id '{employee_id}'. Use an id like NL-001, NL-002 or NL-003."
        )
    return {"employee_id": clean_id, **LEAVE_BALANCES[clean_id]}


@mcp.tool()
def count_words(text: str) -> dict:
    """Count the words and characters in a piece of text.

    Args:
        text: The text to count.
    """
    if len(text) > 10_000:
        raise ToolError("Text is too long. Send at most 10,000 characters.")
    return {"words": len(text.split()), "characters": len(text)}
```

The id check also accepts `nl-002` or ` NL-002 ` by cleaning the input first. The length check keeps a caller from sending huge text.

2. Start the Inspector again with `uv run mcp dev server.py` (the two `export` lines still apply in the same terminal) and open it as before. Run `get_leave_balance` with `NL-999`. The result is now an error that says: `Error executing tool get_leave_balance: Unknown employee id 'NL-999'. Use an id like NL-001, NL-002 or NL-003.` Run it with `nl-001` too: it returns Asha Rao's balance. Stop the Inspector with **Ctrl+C**.

   With the command-line Inspector, the same check is:

```bash
npx -y @modelcontextprotocol/inspector --cli uv run server.py --method tools/call --tool-name get_leave_balance --tool-arg employee_id=NL-999
```

   The JSON shows `"isError": true` and your message.

3. Commit and push:

```bash
git add .gitignore pyproject.toml uv.lock server.py
git commit -m "MCP server with two read-only tools and a resource"
git push
```

You can also use the **Source Control** view on the left: type the message, select **Commit**, then **Sync Changes**. Refresh the repository page on GitHub to see `server.py`.

## Check your work

- The Inspector lists both tools (`get_leave_balance`, `count_words`) and the resource `policy://leave`.
- `get_leave_balance` with `NL-002` returns Ben Okafor's balance, and `count_words` returns 6 words and 35 characters for the sample sentence.
- `get_leave_balance` with `NL-999` returns your clear "Unknown employee id" error.
- `server.py`, `pyproject.toml` and `uv.lock` are on GitHub, and `.venv` is not.

## Clean up

Stop the Codespace: on `github.com/codespaces`, select the three dots next to it and choose **Stop codespace**. Delete it and the repository if you don't want to keep them: delete the Codespace from the same menu, and the repository under **Settings > General > Danger Zone > Delete this repository**. You can reuse this server in a capstone project, so you may prefer to keep the repository.
