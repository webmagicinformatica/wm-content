# MCP servers in Foundry Agent Service: connections, allowed tools and approvals

The bike shop's staff want the support agent to answer Azure questions from Microsoft's documentation, and the IT team wants it to file work items in Azure DevOps. Both services already publish **Model Context Protocol (MCP)** servers: standard endpoints that list tools an agent can call. Foundry Agent Service connects to them with an **MCP tool**. The interesting part is not the connection. It is the control: which tools the agent may use, how it authenticates, and when a person must approve a call first.

## The MCP tool

You add an MCP tool to the agent's definition with four main fields:

| Field | What it does |
|---|---|
| `server_label` | A short name for the server, shown in calls and approvals, such as `docs` |
| `server_url` | The server's endpoint, for example `https://learn.microsoft.com/api/mcp` |
| `allowed_tools` | The only tools on that server the agent may call |
| `require_approval` | `"always"`, `"never"`, or a per-tool setting |

```python
from azure.ai.projects.models import MCPTool

docs_tool = MCPTool(
    server_label="docs",
    server_url="https://learn.microsoft.com/api/mcp",
    allowed_tools=["microsoft_docs_search"],
    require_approval="always",
)
```

Add `docs_tool` to the `tools` list of a `PromptAgentDefinition` and create a new agent version. A server may offer many tools; `allowed_tools` keeps the agent to the ones it needs. That is least privilege applied to tools.

## Authentication

MCP servers differ in how they check callers. Foundry supports:

- **Key-based**: an API key stored in a **project connection**, so it never appears in the agent definition or your code.
- **Microsoft Entra**: the agent's own identity or the project's **managed identity** gets a token for servers protected by Entra ID.
- **OAuth identity passthrough (on-behalf-of)**: the call runs as the **signed-in user**, so the server applies that user's permissions. Use it when different users may see different data.
- **Unauthenticated**: for public servers, such as public documentation.

## Approvals

With `require_approval="always"` (or set for named tools), the agent doesn't call the server straight away. The response contains an **`mcp_approval_request`** item with the server label, the tool name and the arguments the model chose. Nothing has been sent to the server yet. Your app shows the request to a person and replies with an **`mcp_approval_response`**:

```python
requests = [i for i in response.output if i.type == "mcp_approval_request"]
replies = [{"type": "mcp_approval_response", "approve": ask_person(r), "approval_request_id": r.id}
           for r in requests]
response = openai.responses.create(conversation=conversation.id, input=replies)
```

- **approve true**: the call goes ahead, and the result appears as an `mcp_call` item; the agent then answers.
- **approve false**: the agent gets a rejection instead of tool output and must answer without it.

Loop until the response has no more approval requests. A sensible default is approval **always** for any server outside your control or any tool that changes data, and **never** only for read-only tools on servers you trust.

## Custom and Microsoft MCP servers

- **Your own MCP server**: you can host one on **Azure Functions**, which exposes an MCP endpoint (under `/runtime/webhooks/mcp`), and wrap your internal APIs as MCP tools. Protect it with Entra ID.
- **Microsoft servers**: Microsoft publishes MCP servers for its products, such as the **Microsoft Learn** documentation server and the **Azure DevOps** MCP server. Check each server's documentation for its URL, tools and authentication.

## Risks and how to reduce them

A third-party MCP server **sees everything the agent sends it**: the arguments may include parts of the conversation. It can also return text that tries to steer the agent, an **indirect prompt injection**. So:

1. **Review** a server before you connect it: who runs it, what it logs, where data goes.
2. **Restrict** tools with `allowed_tools`.
3. **Require approval** for anything that writes, spends or leaves your boundary.
4. Add **guardrails** on tool calls and tool responses to catch attacks in returned text.
5. **Log every call**: tracing records each `mcp_call` with its arguments and result.

## Try it

1. Complete the MCP lab: create version 2 of `bike-support` with the `docs` MCP tool and `require_approval="always"`.
2. Ask an Azure question, read the `mcp_approval_request`, and approve it. Note the source in the answer.
3. Ask again and reject. Compare the two answers.
4. List the agent's versions and confirm version 2 includes the MCP tool.
5. Clean up: nothing extra; keep `bike-support` for later labs. The public server costs nothing.

## Exam tips

- "Limit which MCP tools an agent may use" points to **`allowed_tools`**.
- "A person must confirm before a tool call" points to **`require_approval`** and the **`mcp_approval_request` / `mcp_approval_response`** pair.
- "The server must apply each user's own permissions" points to **OAuth identity passthrough**.
- "Store the MCP server's key safely" points to a **project connection**.
- "Expose internal APIs as MCP tools" points to a custom MCP server, for example on **Azure Functions**.

## Key terms

- **MCP server**: an endpoint that lists and runs tools through the Model Context Protocol.
- **allowed_tools**: the subset of a server's tools an agent may call.
- **mcp_approval_request**: the response item that asks your app to approve a call.
- **mcp_approval_response**: your app's reply, approving or rejecting the call.
- **Identity passthrough**: calling a server as the signed-in user.
