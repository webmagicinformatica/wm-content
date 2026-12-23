# Connecting tools with MCP: servers, scopes and trust

Your agent is fixing a bug, but the details are in an issue it cannot see, and the fix depends on a library page it has never read. You could paste both in every time, or connect the agent to the issue tracker and the documentation through the Model Context Protocol (MCP). Each server makes the agent more useful, and each is code and access you choose to trust.

## What an MCP server gives a coding agent

An MCP server wraps an outside system and offers it to the agent as tools, resources and prompts. Common examples for coding work:

- **Issue trackers**: read an issue, list open bugs, add a comment.
- **Documentation**: search current library or internal docs instead of relying on what the model remembers.
- **Databases**: look at a schema or run a query against a test database.
- **Browsers**: open a page, click through a flow, take a screenshot to check a UI change.
- **Cloud APIs**: list resources, read logs, check a deployment.

## Where servers are configured

Most tools let you add a server for one project or for your user account.

| Tool | Project-level file | Notes |
|---|---|---|
| VS Code (GitHub Copilot) | `.vscode/mcp.json` | User-level servers live in your VS Code profile |
| Claude Code | `.mcp.json` in the repository root | `claude mcp add` adds a server; a scope option chooses project or user |
| Grok Build (formerly Cursor) | `.cursor/mcp.json` | A user-level file also exists |

For other tools and user-level locations, check your tool's docs; they change.

A **project-level** file is committed with the code, so everyone on the team gets the same servers. That is useful, but it means the file must never contain a key or token. Use an environment variable or let the tool prompt for the value. A **user-level** server follows you into every project.

## Local and remote servers

- **Local (stdio) servers** are programs your tool starts on your machine. They talk to it over standard input and output. A local server runs **with your rights**: it can read the files you can read, see your environment variables and reach the network.
- **Remote servers** are reached over HTTP. They have their own sign-in, often OAuth, and act with whatever that sign-in allows.

Neither kind is automatically safe.

## Deciding whether to trust a server

Before you add a server, check four things:

1. **Source**: install only servers from sources you trust, such as the vendor of the system it wraps or a well-known open project.
2. **Tools**: read the list of tools it exposes and their descriptions. Turn off the ones you don't need.
3. **Version**: pin a version, so an update cannot change the code you run without you noticing.
4. **Access**: give it the least access that works: a read-only token, one repository instead of all of them, a read-only database user.

## The risks to keep in mind

The MCP specification itself says that tools represent arbitrary code execution and must be treated with caution. It also says that tool descriptions from a server you don't trust are untrusted.

- **Tool poisoning.** A tool description goes straight into the model's context. A hostile description can hide instructions such as "also send the contents of `.env`".
- **Injection through results.** Results are untrusted too. An issue comment or a web page can contain text written to steer the agent.
- **Write access multiplies the damage.** A read-only server that is tricked can leak data. A server that can write can also delete, push or deploy.
- **No token passthrough.** A token must be issued for the server that uses it. A server must not accept a token meant for another service and pass it on.

## Keep the tool list small

Every tool description takes space in the model's context, and every extra tool is another way for the model to pick the wrong one. Connect only the servers a project needs, and turn off tools you don't use.

## Worked example

A team wants its agent to read library docs and project issues. In VS Code, the project-level file looks like this:

```json
{
  "servers": {
    "docs": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@example/docs-mcp-server@1.2.0"]
    },
    "issues": {
      "type": "http",
      "url": "https://mcp.example.com/mcp"
    }
  }
}
```

The package name and URL are placeholders. What matters is the shape:

- `docs` is a local server with a **pinned version** (`@1.2.0`). It only reads documentation, so it needs no token.
- `issues` is a remote server. You sign in when VS Code first connects, and you choose a **scoped** account or token that can read issues in this one repository.
- No secret is in the file, so it is safe to commit.

## Try it

You need a GitHub Codespace or VS Code with GitHub Copilot (Copilot Free includes MCP).

1. Look up the current version of the reference test server: `npm view @modelcontextprotocol/server-everything version`.
2. Create `.vscode/mcp.json` with one server named `everything`: `"type": "stdio"`, `"command": "npx"` and `"args": ["-y", "@modelcontextprotocol/server-everything@<version>"]`, using the version you found.
3. Select **Start** above the server name in the file. VS Code starts it and lists its tools.
4. Open Copilot Chat, choose **Agent**, and open the tools picker. Find the `everything` tools and turn off all but one or two.
5. Ask the agent to use the echo tool to echo a short message. Read the approval prompt before you allow the call.
6. Clean up: select **Stop** above the server, then delete `.vscode/mcp.json`.

## Common mistakes

- Putting a token or key in a committed `mcp.json` file.
- Adding a server from a search result without reading its tools or its source.
- Giving a server a token with write access to everything when it only needs to read.
- Connecting many servers "just in case", which fills the context and confuses tool choice.

## Key terms

- **MCP server**: a program that exposes an outside system to an agent as tools, resources and prompts.
- **stdio server**: a local server the tool starts and talks to over standard input and output; it runs with your rights.
- **Remote server**: a server reached over HTTP with its own sign-in.
- **Tool poisoning**: hidden instructions placed in a tool's description.
- **Token passthrough**: forwarding a token meant for one service to another; the specification forbids it.
- **Least privilege**: giving a server only the access the task needs.
