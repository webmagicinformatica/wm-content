# AgentCore Runtime, Memory and Gateway: hosting agents, remembering and connecting tools

A Ridgeway Gear customer chats on Monday about a tent, comes back on Friday and says "the one we talked about". Meanwhile the agent needs the live order system, which is a REST API owned by another team, and the help documents in a knowledge base. Three questions follow: where does the agent's code run, how does it remember the customer, and how does it reach those tools safely? Amazon Bedrock AgentCore answers them with three services: **Runtime**, **Memory** and **Gateway**.

## AgentCore Runtime: hosting

**AgentCore Runtime** is serverless hosting for code-defined agents and MCP servers. You bring code written with any framework (Strands Agents, LangGraph, CrewAI, LlamaIndex, the OpenAI Agents SDK, the Claude Agent SDK, Google ADK or your own) and Runtime runs it.

What you get:

- **Isolated sessions**: each session runs separately, so one user's data never mixes with another's.
- **Long-running work**: a session can keep working for hours, not just seconds.
- **Built-in identity**: callers are authenticated before your code runs.
- **Protocols**: HTTP, MCP (the Model Context Protocol) and A2A (agent-to-agent).

You deploy with the AgentCore CLI, either as a code bundle (CodeZip) or as a container build:

```bash
agentcore create --name RidgewayAgent --template agent-python-strands
agentcore deploy
agentcore status
```

The harness also runs on AgentCore. Runtime is what you use when you write the loop yourself.

## AgentCore Memory: remembering

Models are stateless; every call starts from nothing. **AgentCore Memory** stores what the agent should remember.

| Memory type | What it holds | Scope |
|---|---|---|
| Short-term | The events of one session: messages and tool results | Session ID |
| Long-term | Facts extracted by **strategies**: summaries, user preferences, semantic facts | Actor ID |

A **strategy** runs in the background and turns raw conversation into useful long-term records, for example "prefers lightweight tents" or "boot size 43".

Two IDs matter:

- the **session ID** identifies one conversation;
- the **actor ID** identifies the person (or system) the agent is talking to.

Because long-term memory is scoped by actor ID, a returning customer is recognised in a new session without your application resending the old history.

## AgentCore Gateway: connecting tools

**AgentCore Gateway** turns existing systems into one **MCP endpoint** of tools:

- REST APIs described by an OpenAPI specification,
- AWS Lambda functions,
- existing MCP servers,
- a Managed Knowledge Base, as a retrieval tool.

Gateway handles both directions of security: **inbound auth** (who may call the gateway) and **outbound credentials** (the API keys or OAuth tokens the gateway uses to call each tool). The agent never holds those secrets.

## Browser and Code Interpreter

Two more managed tools come ready to use: **Browser** for web tasks in a sandboxed browser, and **Code Interpreter** for running code safely, for example to calculate a refund across several items.

## Worked example: the Ridgeway Gear reference design

One request, step by step:

1. The customer's message reaches a Strands agent on **AgentCore Runtime**, with a session ID and the customer's actor ID.
2. The agent loads context from **AgentCore Memory**: this session's messages and long-term facts such as "boot size 43".
3. To check an order, it calls a tool through **AgentCore Gateway**, which calls the order API, a **Lambda** function, with its own credentials. When the order team rotates its API key, you update the gateway, not every agent.
4. For policy questions it calls the knowledge base, also through Gateway.
5. For a multi-item refund total it uses **Code Interpreter**.
6. It replies, and Memory records the new events for later.

## Cost

Each service is billed by consumption. For example, Runtime is billed by active CPU and memory time, not by idle hours. Memory, Gateway and the built-in tools each have their own units. Check the AgentCore pricing page before you estimate.

## Try it

1. Open the Amazon Bedrock AgentCore console in us-east-1 and find the Runtime, Memory and Gateway pages.
2. For the Ridgeway Gear agent, write down which Memory strategy would capture boot size, and which Gateway target type the order API would be.
3. Sketch the six-step request above for an agent at your own work.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Using a new actor ID for every session, so long-term memory never finds the returning customer.
- Putting API keys for tools into agent code instead of Gateway outbound credentials.
- Resending the full chat history on every call when Memory could hold it.
- Assuming Runtime bills like a server running all day; check how active time is measured.

## Key terms

- **AgentCore Runtime**: serverless hosting for agents and MCP servers with isolated sessions.
- **AgentCore Memory**: short-term session events and long-term facts built by strategies.
- **Actor ID**: identifies who the agent is talking to; scopes long-term memory.
- **AgentCore Gateway**: one MCP endpoint in front of APIs, Lambda functions, MCP servers and knowledge bases.
- **A2A**: an agent-to-agent protocol supported by Runtime.
