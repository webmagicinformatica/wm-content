# MCP servers on AWS: stateless Lambda servers, ECS servers and AgentCore Gateway

A company has three agent teams, and each one needs the same tools: order lookup, a document converter that runs for minutes, and the existing ticketing API. Each team has written its own integration for each tool, with its own authentication. The Model Context Protocol (MCP) fixes the integration side: build each tool once as an MCP server, and any MCP client can use it. The design question that remains is **where each server should run**. On AWS there are three common answers, and the exam expects you to match them to the tool.

## MCP roles, briefly

- **Host**: the AI application, such as an agent or an IDE assistant.
- **Client**: the part of the host that holds one connection to one server.
- **Server**: exposes capabilities of one system: **tools** (actions), **resources** (data for context) and **prompts** (templates).

Remote servers use the **Streamable HTTP** transport: the client sends JSON-RPC messages over HTTP to one endpoint, and the server can reply with a single response or a stream.

## Option 1: a stateless MCP server on AWS Lambda

For light tools that answer quickly, such as looking up an order or converting a currency, run the server **stateless**: every request carries everything needed, and the server keeps no session between requests. That fits AWS Lambda well:

- it scales with traffic and costs nothing when idle;
- each request is independent, so any function instance can serve it;
- put Amazon API Gateway or a Lambda function URL in front, with authentication.

Limits to remember: a Lambda invocation has a maximum duration, cold starts add latency, and there is no long-lived connection. Check the current AWS Lambda quotas.

## Option 2: an MCP server on Amazon ECS or AWS Fargate

Choose containers for **complex, long-running or stateful** tools:

- a task that runs longer than a Lambda invocation allows, such as converting a large document;
- a server that keeps sessions, caches or open connections to a database;
- heavy dependencies, such as a headless browser or large libraries.

Run the server as an Amazon ECS service on AWS Fargate behind an Application Load Balancer. You manage scaling, health checks and patching of the image.

## Option 3: Amazon Bedrock AgentCore Gateway

When the tool already exists as an **API or a Lambda function**, you may not need to write an MCP server at all. **AgentCore Gateway** is a managed MCP endpoint: you register targets, such as an OpenAPI specification or a Lambda function, and agents see them as MCP tools. Gateway handles inbound authentication, outbound credentials, and **semantic tool search** across many tools. (AgentCore Runtime can also host MCP servers you write, if you want managed hosting for your own code.)

| Need | Choose |
|---|---|
| Light, fast, stateless tool | MCP server on AWS Lambda |
| Long-running, stateful or heavy tool | MCP server on Amazon ECS with AWS Fargate |
| Existing APIs or Lambda functions as tools, managed | AgentCore Gateway |

## Clients and authentication

Agents should connect through an **MCP client library**, such as the MCP SDKs or the `MCPClient` in Strands Agents, rather than custom HTTP code. Every agent then discovers tools, calls them and handles errors the same way.

Authenticate every remote server:

- **OAuth** tokens for servers that users or other organisations call; the MCP specification defines an OAuth-based authorisation flow;
- **IAM** (signed requests) for servers inside your AWS accounts, for example an API Gateway endpoint with IAM authorisation.

## Versioning and tool overload

- **Version tool schemas.** Adding an optional parameter is safe. Renaming or removing one breaks clients, so publish a new tool name (such as `get_order_v2`), keep the old one for a while, and announce its removal.
- **Avoid tool overload.** Every tool definition costs tokens, and dozens of similar tools confuse the model. Group tools into focused servers, give each agent only the servers it needs, and use **tool search** where the tool list is large.

## Worked example: a stateless server and a client

```python
# server.py
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("orders", stateless_http=True, json_response=True)


@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Look up the delivery status of one order by its ID, such as A100."""
    return {"order_id": order_id, "status": "shipped"}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

```python
# client.py
from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

orders = MCPClient(lambda: streamablehttp_client("http://localhost:8000/mcp"))
with orders:
    agent = Agent(model=BedrockModel(model_id="<inference-profile-id>"), tools=orders.list_tools_sync())
    agent("Where is order A100?")
```

`stateless_http=True` makes each request independent, the shape that suits Lambda. Run the server locally with `python3 server.py` (it listens on port 8000 at `/mcp`), then run the client in a second terminal: the agent discovers `get_order_status` and answers that the order has shipped. To deploy the same server to Lambda you need an HTTP adapter or a template from AWS samples; check the current documentation.

## Try it

1. In AWS CloudShell, create a virtual environment and run `pip install mcp strands-agents`.
2. Save both files, start `python3 server.py &`, then run `python3 client.py`.
3. Add a second tool to the server, restart it and ask a question that needs it.
4. Clean up: stop the server with `kill %1` and delete the virtual environment and files.

## Exam tips

- "Lightweight, stateless tool with spiky traffic" points to an **MCP server on AWS Lambda**.
- "Long-running, stateful or heavy-dependency tool" points to **Amazon ECS or AWS Fargate**.
- "Expose existing APIs or Lambda functions as MCP tools without writing servers" points to **AgentCore Gateway**.
- Use MCP **client libraries** for consistent access; secure remote servers with **OAuth** or **IAM**.
- Too many tools: focused servers and **tool search**.

## Key terms

- **Stateless server**: keeps no session; each request is complete on its own.
- **Streamable HTTP**: the MCP transport for remote servers.
- **Tool overload**: so many tool definitions that the model chooses badly and tokens are wasted.
- **Schema versioning**: changing tool definitions without breaking existing clients.
