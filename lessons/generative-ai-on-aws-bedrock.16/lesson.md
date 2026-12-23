# Agents on AWS in 2026: Bedrock Agents Classic, the AgentCore harness and code-defined agents

You open an older tutorial that says "go to Amazon Bedrock, choose Agents, and create an agent". You follow it in a new AWS account and the call fails with an `AccessDeniedException`. Nothing is wrong with your account. The way you build agents on AWS has changed, and this page explains what changed and where new agents are built today.

## What happened to Bedrock Agents

Amazon Bedrock Agents launched in 2023. It let you define an agent in the console: a model, instructions, action groups that called AWS Lambda functions, and attached knowledge bases.

It is now called **Bedrock Agents Classic**, and it is in maintenance mode:

- It has been closed to new accounts since **30 July 2026**. An account that has not used Bedrock Agents in the past 12 months gets `AccessDeniedException` on `CreateAgent` and `InvokeInlineAgent`.
- Accounts that used it in the past 12 months can keep running and changing their existing agents.
- There are no new features, and its list of supported models is frozen.
- There is no end-of-life date yet.
- Knowledge Bases and Guardrails are separate features and are not affected.

So if you work with an existing Classic agent, it still runs. For anything new, AWS points you to **Amazon Bedrock AgentCore**.

## Two ways to build a new agent with Amazon Bedrock AgentCore

AgentCore is a set of services for running agents securely at scale. It gives you two paths.

| | Managed harness | Code-defined agent |
|---|---|---|
| You write | Configuration: model, system prompt, tools | The agent loop in code |
| Who runs the loop | AgentCore | Your framework (Strands Agents, LangGraph, CrewAI, the OpenAI Agents SDK, the Claude Agent SDK or your own code) |
| Where it runs | AgentCore, one isolated session per conversation | AgentCore Runtime |
| Best for | Most help-desk and task agents | Custom orchestration, multi-agent routing, an existing codebase |

**The harness** turns an agent into configuration. You declare the model, the system prompt and the tools, and AgentCore runs the loop of "call the model, run the tool it asked for, send back the result". The harness itself is powered by Strands Agents.

**A code-defined agent** is one you write yourself with a framework, then host on AgentCore Runtime, which gives it isolated sessions, identity and scaling.

### Which one to choose

Start with the harness. Move to code when you need something configuration can't express:

- custom orchestration, such as a fixed sequence of steps or your own retry logic;
- several agents that route work to each other;
- an existing agent codebase you want to host as it is.

The choice is not final. You can export a harness to Strands Agents code later and continue from there.

## How Classic concepts map to AgentCore

If you know Classic, most ideas carry over with new names.

| Bedrock Agents Classic | Amazon Bedrock AgentCore |
|---|---|
| Action groups (Lambda or OpenAPI) | Tools behind AgentCore Gateway, exposed over MCP |
| Attached knowledge base | A retrieval tool through AgentCore Gateway |
| Return of control | Inline function tools that pause and hand control back to your application |
| Session memory | AgentCore Memory |

MCP, the Model Context Protocol, is the standard way for an agent to discover and call tools. AgentCore Gateway puts your APIs and Lambda functions behind one MCP endpoint.

## Migrating a Classic agent

You don't have to rebuild by hand. The AgentCore CLI can import a Classic agent's configuration into an AgentCore project, and AWS publishes an agent skill that guides a coding assistant through the migration. After importing, test the new agent on the same questions before you switch users over.

## One more new option

**Claude Managed Agents on Amazon Bedrock** entered preview in December 2026. It runs long-running Claude agents in your own account. It is a preview, so check the documentation for availability before you plan around it.

## Worked example: Ridgeway Gear

Ridgeway Gear wants a help-desk agent that looks up orders and answers policy questions from its knowledge base.

1. The team does not create a Classic agent: a new account can't, and Classic gets no new features.
2. The needs are simple: one model, a system prompt, an order-lookup tool and a retrieval tool. That fits the **harness**.
3. Later, if they need a refund flow with a fixed approval sequence, they can export the harness to Strands Agents code and host it on AgentCore Runtime.
4. Whichever path they take, they test the agent on the same set of questions before customers see it, and again after every change.

## Try it

1. In the Amazon Bedrock console in us-east-1, find the agents area and read the notice about Bedrock Agents Classic.
2. Open the Amazon Bedrock AgentCore console and look at the harness and Runtime pages.
3. Write down which path you would pick for the Ridgeway Gear agent, and one reason that would make you switch.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Following an old tutorial that creates a Bedrock agent, then debugging the `AccessDeniedException` as a permissions problem.
- Thinking Knowledge Bases or Guardrails are closed too. They are not.
- Starting with a code-defined agent when the harness would do. You can always export to code later.
- Assuming Classic has an end-of-life date. None has been announced; still, plan new work on AgentCore.

## Key terms

- **Bedrock Agents Classic**: the 2023 agent feature, now in maintenance mode and closed to new accounts.
- **Amazon Bedrock AgentCore**: AWS services for building, running and operating agents.
- **Harness**: a managed agent defined by configuration; AgentCore runs the loop.
- **Code-defined agent**: an agent whose loop you write with a framework, hosted on AgentCore Runtime.
- **AgentCore Gateway**: turns APIs and functions into MCP tools for agents.
