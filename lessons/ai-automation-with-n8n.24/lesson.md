# MCP in n8n: use MCP servers and publish your own tools

Your team's project tracker offers an MCP server, and you'd like your n8n agent to look up tasks in it. At the same time, a colleague uses an AI desktop assistant all day and asks: "Can it look up customer requests from our n8n desk?" Both wishes use the same standard, the **Model Context Protocol (MCP)**, in opposite directions.

MCP is an open standard for connecting AI applications to outside tools and data. An **MCP server** offers tools. An **MCP client** connects to a server, lists its tools and calls them. n8n can play both parts.

| Direction | n8n part | What it does |
|---|---|---|
| n8n uses an outside server | **MCP Client Tool** (or a registry server in the tools panel) | Gives your AI Agent the tools of an MCP server |
| Outside apps use n8n | **MCP Server Trigger** | Turns tools you connect in n8n into an MCP server with its own URL |

## Use an MCP server: the MCP Client Tool

The **MCP Client Tool** is a tool sub-node. Connect it to an AI Agent's **Tool** connector and set:

- **Endpoint**: the URL of the MCP server you want to use. Older node versions label this field **SSE Endpoint**.
- **Authentication**: Bearer, generic header, multiple headers, OAuth2, or None. The secret lives in an n8n credential, never in the URL or a prompt.
- **Tools to Include**: **All**, **Selected** (only the tools you pick) or **All Except** (everything but the tools you exclude).

Pick only the tools the task needs. Every tool you include adds its description to the agent's context, and more tools make the agent's choice harder.

### Registry servers in one step

For popular services you may not need the MCP Client Tool at all. Open the agent's tools panel (**Tool +**), search for the service or open the **MCP Servers** section, select the server and sign in when asked. n8n creates the credential for you. You still choose the **Tools to include**. The list of registry servers changes often, so browse the current list in the panel. Use the MCP Client Tool for servers that aren't in the registry.

### MCP server or a built-in node?

A built-in node used as a tool, such as Data table or Gmail, does one operation, and you can fix its settings so the model only fills the fields you leave open. An MCP server gives the agent every tool you include, and the agent chooses the tool and all its arguments. Use a node when you know the action; use an MCP server when the agent needs a range of actions.

## Publish your own tools: the MCP Server Trigger

The **MCP Server Trigger** turns n8n into an MCP server. Unlike other triggers, it doesn't pass data to the next node. You connect **tool** nodes to it: a Data table tool, an HTTP Request tool, or the **Call n8n Workflow Tool** to offer a whole workflow you built. Any MCP client can then list those tools and call them: an AI desktop assistant, a coding tool, or an n8n agent elsewhere.

Its settings:

- **MCP URL**: like a webhook, it has a **test URL**, which works while you listen in the editor, and a **production URL**, which works once you publish the workflow. Production calls appear in the workflow's **Executions** tab.
- **Authentication**: **None**, **Bearer auth**, **Header auth**, or **n8n User Auth (OAuth2)**, where the caller signs in with their own n8n account.
- **Path**: a random path by default, so URLs don't clash. You can set your own.
- **Instructions**: optional guidance sent to clients when they connect, such as which tool to use first.

The server speaks streamable HTTP and Server-Sent Events (SSE), not local stdio. A client that only runs local servers needs a small gateway; the node's documentation shows one.

## Instance-level MCP access

There is also a wider option. In **Instance settings > Instance-level MCP**, an owner or admin can turn on MCP access for the whole n8n instance. Compatible AI apps then connect once, and can find and run the workflows you mark as **Available in MCP** in each workflow's settings. Workflows stay closed unless you enable them one by one. Newer versions also offer custom MCP servers in a project's **MCP** tab, in preview. These options change quickly, so check the current documentation before you rely on one.

## Keep it safe

- **Expose only what you mean to.** Each tool on an MCP Server Trigger is a door into your data. Start with read-only tools, such as getting rows, before anything that writes or sends.
- **Protect the URL.** Never publish a server with Authentication set to None. Use a bearer token or header credential with a long random value, keep it in a credential, and share it only with the apps that need it.
- **Unpublish what you don't use.** An unpublished workflow's production URL stops answering.
- **Treat outside results as untrusted input.** Text that comes back from someone else's MCP server goes straight into your agent's context. It can carry hidden instructions. Install servers only from sources you trust, prefer read-only tools, and keep a person in the loop for anything that writes, sends or spends.

## Worked example

Asha's support team keeps requests in the `requests` data table. She builds a workflow called `Desk MCP`:

1. An MCP Server Trigger with Authentication set to Bearer auth and a new credential holding a long random token.
2. One tool connected to it: a Data table tool that gets rows from `requests`, described as "Find customer requests by status or category". It can only read.
3. She publishes the workflow and copies the production URL.

Her colleague adds that URL and the token to an AI desktop assistant and asks: "List the new requests." The assistant lists the server's tools, calls the find tool, and the `Desk MCP` workflow shows a production execution for the call. Nothing in the server can change a row.

## Try it

1. Open a workflow with an AI Agent and select **Tool +**. Open the **MCP Servers** section and browse the registry. Don't connect anything you don't use.
2. In a new workflow, add an MCP Server Trigger. Read its test and production URLs and its Authentication options.
3. Connect a read-only Data table tool to it and read how the tool's description is written.
4. Clean up: delete the test workflow. Nothing was published.

## Common mistakes

- Publishing an MCP Server Trigger with Authentication set to None.
- Using the test URL in another app. It only works while you listen in the editor.
- Including every tool of a big MCP server when the agent needs two.
- Connecting write tools first. Start read-only.
- Trusting whatever an outside server returns as if it were your own data.

## Key terms

- **MCP (Model Context Protocol)**: an open standard for connecting AI applications to outside tools and data.
- **MCP server**: a service that offers tools to AI applications.
- **MCP client**: the part of an AI application that connects to a server and calls its tools.
- **MCP Client Tool**: the n8n tool sub-node that gives an AI Agent the tools of an MCP server.
- **MCP Server Trigger**: the n8n trigger that turns connected tools into an MCP server with its own URL.
- **Bearer token**: a secret value a client sends with each request to prove it may connect.
