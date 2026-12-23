# Governing agents: oversight modes, constraints and tool-access controls

The bike shop's support agent can look up orders, check stock and book repairs. One day a customer writes a long, clever message, and the agent cancels three other customers' bookings to "make room". Nothing in the model was broken. The agent simply had a tool it didn't need, no limit on what it could do with it, and nobody watching. **Governing** an agent means deciding in advance how much it may do alone, what limits it works within, and which tools and data it can reach.

## Oversight modes

Think of oversight as a slider:

| Mode | How it works | Fits |
|---|---|---|
| **Human in the loop** | A person approves each significant action before it happens | Payments, bookings, deletions, anything hard to undo |
| **Human on the loop** | The agent acts; a person monitors and can stop or reverse it | Medium-risk tasks with good monitoring and undo |
| **Fully autonomous** | The agent acts with no person involved | Low-risk, reversible tasks, such as answering FAQs |

You don't pick one mode for the whole agent. You pick per action: the same agent can answer questions autonomously and still need approval to book a repair.

## Constraints

Constraints set the boundaries the agent works within. Some go in the **instructions**:

- **allowed topics**, and what to do with anything else: "Only help with orders, stock and repairs. Politely refuse anything else."
- what the agent must **never** do, such as promise refunds.

Instructions alone are not enough, because a clever prompt can talk a model out of them. So enforce the important limits in **configuration and code** too:

- a **maximum number of steps and tool calls** per turn;
- **time and spend limits** per conversation or per day;
- refusing **out-of-scope** requests in the app before they reach the agent, where that is possible.

Check the current documentation for which limits the Agent Service enforces for you and which you add in your own orchestration code.

## Tool-access controls

Tools are where an agent's actions turn into real effects, so control them tightly:

- **Least tools**: give each agent only the tools its job needs. A Q&A agent doesn't need a booking tool.
- **Allowed tools on MCP servers**: an MCP server may expose dozens of tools. List only the ones this agent may call with `allowed_tools`.
- **Approval for write actions**: set `require_approval` so a person approves calls that change data, while read-only calls can run freely.
- **Read-only connections**: connect to data with read-only roles or read-only API keys where the agent only needs to look things up.

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, MCPTool

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())

bookings = MCPTool(
    server_label="bookings",
    server_url="https://mcp.example.com/mcp",
    allowed_tools=["list_slots", "create_booking"],
    require_approval="always",
)

agent = project.agents.create_version(
    agent_name="bike-support",
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT"],
        instructions="Only help with orders, stock and repairs. Never cancel bookings.",
        tools=[bookings],
    ),
)
```

Here the agent can only see two of the server's tools, and every call needs approval. Approval can also be set per tool, so reads run freely and writes wait for a person; check the documentation for the exact format.

## Agent identity

Each agent can have its own **Microsoft Entra agent identity**. That means:

- access to data and APIs is **granted per agent**, with roles, just like a managed identity;
- every action is **audited per agent**, so logs show which agent did what;
- you can **disable** one agent's access without touching the others.

When an agent must act **as the user**, for example to read that user's own documents, use **on-behalf-of (OBO) identity passthrough**: the agent calls the tool with the user's delegated permissions, so it can never see more than the user can.

## Guardrails on tools

Prompt injection often arrives through tools: a web page, an email or a document containing hidden instructions. Add guardrail controls on **tool calls** and **tool responses**, including Prompt Shields for indirect attacks, so a poisoned tool result is caught before the agent acts on it.

## Knowing what agents exist

An organisation can't govern agents it doesn't know about. The **Microsoft Entra Agent Registry** and agent inventories list which agents exist, who owns them, and what they can reach. Review that list the way you review user accounts: remove agents nobody owns, and tools nobody uses.

## A worked example

After the incident, the shop's support agent is governed like this:

1. **Oversight**: answers run autonomously; bookings need human approval; it has no cancel tool at all.
2. **Constraints**: allowed topics in the instructions, and a cap on tool calls per turn in the app.
3. **Tools**: the MCP server limited to `list_slots` and `create_booking`, with approval on `create_booking`; stock data through a read-only connection.
4. **Identity**: its own agent identity with read-only roles on the orders database.
5. **Guardrails**: Prompt Shields on tool responses.

## Try it

1. In the Foundry portal, open an agent in `ai103-project` (after the agent labs, use `bike-support`) and list its tools.
2. For each tool, ask: does this agent need it? Is it read or write? Does it need approval?
3. If it has an MCP tool, check its allowed tools and approval setting.
4. Add one line to the instructions listing the topics the agent may help with, and test an off-topic question.
5. Clean up: keep the agent for later labs; undo the instruction change if you don't want it.

## Exam tips

- "A person must approve before each action" is **human in the loop**; "monitor and can stop" is **human on the loop**.
- "Limit which MCP server tools an agent can call" points to **allowed tools**; "approve write actions" points to **require approval**.
- Instructions are not a security boundary; enforce key limits in **configuration and code**.
- "Agent acts with the user's own permissions" points to **on-behalf-of (OBO) passthrough**.
- "Audit and control access per agent" points to a **Microsoft Entra agent identity**.

## Key terms

- **Human in the loop**: a person approves each action before it happens.
- **Human on the loop**: a person monitors and can intervene.
- **Allowed tools**: the subset of an MCP server's tools an agent may call.
- **Agent identity**: a Microsoft Entra identity for one agent.
- **On-behalf-of (OBO)**: calling a service with a user's delegated permissions.
