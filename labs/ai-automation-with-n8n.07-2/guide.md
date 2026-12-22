# Lab: Offer a workflow tool through an MCP server

**Goal:** Turn part of your request desk into an MCP server. You build a `Desk MCP` workflow with an MCP Server Trigger and one read-only Data table tool, protect it with a bearer token and publish it. Then you test it the way an outside AI app would: from an AI Agent in `AI sandbox` that connects through the MCP Client Tool.

**Where and cost:** Your own n8n: self-hosted in Docker on your computer, or the n8n Cloud free trial, in your browser. It takes about 15 minutes. The MCP server itself costs nothing. The test agent uses your chat model credential from the earlier labs, so a free-tier Google Gemini key is enough; a paid key costs very little for a few test messages.

## Before you start

- Continue from the policy lab. You need the `requests` data table with a few rows, some with the status `new`, and the `AI sandbox` workflow with your chat model credential.
- Prepare a long random token. Use your password manager's generator (40 or more characters), or run this in a terminal on macOS or Linux:

```bash
openssl rand -hex 32
```

It prints 64 random letters and digits. Copy it; you paste it into an n8n credential, and nowhere else.

## Step 1: Build the MCP server workflow

1. Create a new workflow and name it `Desk MCP`.
2. Add an **MCP Server Trigger** as the first node.
3. Set **Authentication** to `Bearer Auth`. In the credential field, choose **Create new credential**, paste your token into **Bearer Token**, name the credential `Desk MCP token` and save it.
4. Leave **Path** at its random value.
5. On the trigger's **Tool** connector, add a **Data table** tool. Set:
   - **Resource**: `Row`
   - **Operation**: `Get`
   - **Data table**: `requests`
   - **Return All**: off, **Limit**: `50`
   - **Description**: `Get customer requests from the support desk's requests table, with name, topic, message, status and category. Read-only.`
6. Don't add any other tool. This server can only read.

## Step 2: Publish and copy the production URL

1. Select **Publish** (or press Shift+P).
2. Open the MCP Server Trigger. At the top of the panel, switch the URL from **Test URL** to **Production URL** and copy it.
   - On n8n Cloud it starts with your instance address, such as `https://<your-instance>.app.n8n.cloud/mcp/` followed by the path.
   - On self-hosted Docker it starts with `http://localhost:5678/mcp/`. That works for this lab, because the test agent runs inside the same n8n, where `localhost:5678` is n8n itself.

## Step 3: Connect a test agent with the MCP Client Tool

1. Open `AI sandbox`. Leave the existing chain as it is.
2. Add a **Chat Trigger**, and after it an **AI Agent**. On the agent's **Chat Model** connector, add your chat model sub-node with your credential.
3. In the AI Agent, set the system message:

```text
You help the support team look up customer requests. Use the desk tools and answer only from what they return. If they return nothing, say so.
```

4. On the agent's **Tool** connector, add an **MCP Client Tool**. Set:
   - **Endpoint**: paste the production URL. Some versions label this field **SSE Endpoint**. If the node shows a **Server Transport** option, choose `HTTP Streamable`.
   - **Authentication**: `Bearer Auth`, credential `Desk MCP token`.
   - **Tools to Include**: `All`. The server offers only one tool.
5. Select **Open chat** and send: `List the new requests`.

The agent should call the MCP Client Tool and list the requests whose status is `new`, with names and topics from your table.

**If the call fails on self-hosted n8n** with "The request was blocked because it resolves to a restricted IP address", your instance has SSRF protection turned on (it's off by default), and it blocks calls to `localhost`. For this lab, stop the container and start it again with one more option in your `docker run` command, `-e N8N_SSRF_ALLOWED_HOSTNAMES=localhost`, or skip the MCP Client Tool test and check the server from another MCP client. Remove the option when you finish.

## Step 4: See the call on the server side

1. Open `Desk MCP` and select the **Executions** tab.
2. Open the newest execution. It's a production execution, and the Data table tool shows the rows it returned to the agent.

## Check your work

You are done when:

- The test agent in `AI sandbox` answers "List the new requests" through the MCP Client Tool.
- The `Desk MCP` workflow shows a production execution for that call.

## Clean up

1. Open `Desk MCP`, open the menu next to **Publish** and choose **Unpublish** (or press Ctrl+U, Cmd+U on a Mac). The production URL stops answering.
2. If you won't use the server again, go to **Credentials** and delete `Desk MCP token`.
3. If you added `N8N_SSRF_ALLOWED_HOSTNAMES` for this lab, start the container again without it.
