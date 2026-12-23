# MCP servers for DevOps: the Azure DevOps MCP server and the GitHub MCP server

You ask Copilot Chat, "Which bugs are assigned to me this sprint, and did last night's pipeline pass?" Without a connection to Azure Boards and Azure Pipelines it can only guess. With the right MCP servers it can look the answers up, and even open a pull request that links back to the work item. The skill is to connect it with as little access as the task needs.

## The Model Context Protocol in one picture

The **Model Context Protocol (MCP)** is an open standard for connecting AI tools to data and actions:

- A **client**, such as VS Code with Copilot Chat in agent mode, or Copilot cloud agent, decides which tool to call.
- An **MCP server** exposes **tools**, such as "get work item" or "list pipeline runs", and calls the real service on your behalf.
- The **service**, such as Azure Boards, a GitHub repository or Azure Pipelines, does the work with your permissions.

A server can be **remote** (hosted, reached over HTTP) or **local** (started on your machine, talking over standard input and output).

## The Azure DevOps MCP server

**Remote** (generally available since August 2026, and the recommended option):

- URL: `https://mcp.dev.azure.com/<organization>`, type `http`.
- Sign-in is **Microsoft Entra ID** only, so the Azure DevOps organization must be connected to Microsoft Entra ID.
- Headers narrow what it exposes: `X-MCP-Toolsets` picks toolsets such as `repos`, `wit` (work items), `pipelines`, `wiki`, `work`, `testplan` and `advsec`; `X-MCP-Readonly: true` removes write tools.
- It never gives more access than your own Azure DevOps permissions.

**Local**, for clients or organizations the remote server doesn't support:

```bash
npx -y @azure-devops/mcp my-org -d core work-items repositories pipelines
```

It needs Node.js 20 or later. The `-d` option loads only the listed domains; always include `core`. Leave out `-d` to load them all.

## The GitHub MCP server

- **Remote**: `https://api.githubcopilot.com/mcp/`, with OAuth sign-in or a personal access token. Add `/readonly` to the URL, or send `X-MCP-Readonly`, for read-only tools.
- **Local**: the container image `ghcr.io/github/github-mcp-server` in Docker, with a token in `GITHUB_PERSONAL_ACCESS_TOKEN`.
- **Toolsets** group the tools: `repos`, `issues`, `pull_requests`, `actions`, `code_security` and more. Choose them with `X-MCP-Toolsets` or the local `--toolsets` flag.
- **Lockdown mode** hides issue and pull request content written by people without push access in public repositories. GitHub describes it as a best-effort content filter, **not a security boundary**.

## Configuring VS Code

In VS Code, add servers to `.vscode/mcp.json` in the repository:

```json
{
  "servers": {
    "ado-remote-mcp": {
      "type": "http",
      "url": "https://mcp.dev.azure.com/my-org",
      "headers": {
        "X-MCP-Toolsets": "wit,repos,pipelines",
        "X-MCP-Readonly": "true"
      }
    },
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/readonly"
    }
  }
}
```

Start each server from the file, sign in when asked (Microsoft Entra ID for Azure DevOps, GitHub for GitHub), then open Copilot Chat in **agent mode**. The tools appear in the tools list, where you can turn individual tools off.

## Configuring Copilot cloud agent

For **Copilot cloud agent**, add servers in the repository's **Settings > Copilot > MCP servers** as JSON under `mcpServers`. Each entry gives a type (`local`, `stdio`, `http` or `sse`), the command or URL, and a `tools` list. Secrets the configuration needs must be agent secrets whose names start with **`COPILOT_MCP_`**. The cloud agent calls these tools **without asking**, so allow only the tools it needs, preferably read-only ones. A GitHub MCP server, read-only and scoped to the current repository, is already on by default.

For Copilot Business and Enterprise, the organization policy **MCP servers in Copilot** is **off by default**. An administrator must enable it before members can use MCP servers.

## Integration through MCP

With both servers connected, you can ask Copilot to:

- read Azure Boards work item 214, make the change on a branch, and open a GitHub pull request whose description includes `AB#214`, which links the pull request back to the work item when the Azure Boards app is connected to the repository;
- summarise the failed pipeline runs since yesterday and suggest which commit broke the build.

Three safety rules:

- **Treat tool output as untrusted.** A work item, wiki page or comment can contain text written to trick the AI, called prompt injection.
- **Grant the fewest toolsets** and prefer read-only.
- **Review every write**: approve tool calls that change data, and review pull requests as usual.

## Try it

1. In VS Code, create `.vscode/mcp.json` with the read-only GitHub server above and start it.
2. Open Copilot Chat in agent mode and ask it to list the open issues in your test repository.
3. If your Azure DevOps organization is connected to Microsoft Entra ID, add the Azure DevOps server with `X-MCP-Readonly` and ask for your active work items.
4. Clean up: stop the servers and delete `.vscode/mcp.json` if you don't want to keep it.

## Exam tips

- Remote Azure DevOps MCP: `https://mcp.dev.azure.com/<organization>`, Microsoft Entra ID sign-in, Entra-connected organization.
- Narrow servers with `X-MCP-Toolsets` and `X-MCP-Readonly`.
- Cloud agent MCP secrets start with `COPILOT_MCP_`; the org policy is off by default.
- Lockdown mode isn't a security boundary; tool output is untrusted.

## Key terms

- **MCP**: an open protocol that lets AI clients call tools exposed by servers.
- **Toolset**: a named group of related tools on an MCP server.
- **Read-only mode**: a setting that exposes only tools that don't change data.
- **Prompt injection**: instructions hidden in data that try to steer an AI tool.
