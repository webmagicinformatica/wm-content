# Agents on AWS: Bedrock Agents, AgentCore and Strands Agents

Imagine you want an assistant that checks an order, reads the returns policy and replies to a customer. It has to decide which steps to take, call your systems and answer clearly. You know what an agent is. The practical question is where to build it and how to run it. AWS gives you three main options, and each one fits a different job.

## Three options, three jobs

| Option | What it is | Best for |
|---|---|---|
| Amazon Bedrock Agents | A managed agent you build in the console | Building fast, with little code |
| Strands Agents | An open-source SDK (software development kit) for agents in code | Full control in code |
| Amazon Bedrock AgentCore | A set of services to run agents securely at scale | Production operations |

These are not rivals. They answer different questions: "How do I build quickly?", "How do I build with full control?" and "How do I run this safely for many users?"

## Amazon Bedrock Agents: build in the console

With Bedrock Agents, AWS runs the agent loop for you: the cycle of reasoning, calling a tool, reading the result and deciding what to do next. You configure the pieces:

- **A foundation model** that does the reasoning.
- **Instructions** in plain language, for example "You answer customer questions about orders."
- **Action groups**: the actions the agent can take. You describe them with an OpenAPI schema or with function details, and usually an AWS Lambda function does the real work, such as looking up an order.
- **Knowledge bases**, so the agent can answer from your documents with retrieval-augmented generation (RAG).
- **Guardrails**, so the agent stays safe and on topic.

You save the agent, prepare it, and test it in the console's test window. Applications then call the agent through an API.

## Strands Agents: build in code

Strands Agents is an open-source SDK for building agents in code. It takes a model-driven approach: you give the agent a model, a prompt and some tools, and the model decides which tool to use and when. By default it uses models on Amazon Bedrock, and it also works with other model providers. Tools can be your own functions or tools from MCP servers (Model Context Protocol, the open standard for connecting agents to external systems).

```bash
pip install strands-agents
```

```python
from strands import Agent, tool

@tool
def order_status(order_id: str) -> str:
    """Return the status of an order."""
    return f"Order {order_id} has shipped."

agent = Agent(tools=[order_status])
agent("Where is order 1042?")
```

The `@tool` decorator turns a plain Python function into a tool, and its docstring tells the model when the tool is useful. Running this needs AWS credentials and access to a Bedrock model; check the Strands Agents documentation for the current default model and how to choose another. The trade-off is clear: you get full control, but you decide where the agent runs and how it is operated.

## Amazon Bedrock AgentCore: run in production

An agent that works on your laptop is not yet ready for thousands of users. AgentCore is a set of services you can use together or on their own, with any framework (including Strands Agents) and any model:

- **Runtime**: secure, serverless hosting for agents, keeping each user's session separate.
- **Memory**: short-term memory for a session and long-term memory, such as facts about a user, across sessions.
- **Gateway**: turns existing APIs and Lambda functions into tools agents can call.
- **Identity** (AgentCore Identity): manages who the agent is and what it can reach, including acting on a user's behalf.
- **Policy in AgentCore**: rules that control what an agent may do with its tools.
- **Observability**: records each step an agent takes, with traces and metrics.

AgentCore has other services too, such as built-in tools. Check the current AgentCore documentation for the full list.

## Tracing an agent

An agent makes choices you did not script, so you need to see them. A **trace** is a step-by-step record of a run. In the Bedrock Agents test window, the trace shows:

1. The question and the agent's reasoning about what to do.
2. Which action group or knowledge base it called, and with what input.
3. The observation: what came back.
4. The final answer.

AgentCore Observability gives you the same kind of view for agents in production. Traces help you find a wrong tool choice, a loop, or slow and costly steps.

## How to choose

| If the team needs... | Start with |
|---|---|
| An agent quickly, little code, AWS running the loop | Bedrock Agents |
| Full control in code, any model, own tools | Strands Agents |
| Secure hosting, memory, identity and monitoring at scale | AgentCore |

The options combine. A common pattern is an agent written with Strands Agents and deployed on AgentCore Runtime.

## Worked example

Take the order-status assistant:

- **Console path:** create a Bedrock agent with instructions, an action group whose Lambda function calls the order system, a knowledge base holding the returns policy, and a guardrail.
- **Code path:** write the agent in Strands with an `order_status` tool and a returns-policy tool.
- **Production:** host the Strands agent on AgentCore Runtime, expose the order API through AgentCore Gateway, use AgentCore Identity so the agent acts for the signed-in customer, keep preferences in AgentCore Memory, and watch every step in AgentCore Observability.

## Try it

This uses your own AWS account. Creating the agent itself is not where the cost is; you pay for the model tokens your tests use, usually a very small amount. Check the current Amazon Bedrock pricing page.

1. Open the Amazon Bedrock console in one Region, for example US East (N. Virginia).
2. Go to **Agents** (menu names change over time; check the current documentation) and choose **Create agent**. Name: `order-demo-agent`.
3. Select a model such as Amazon Nova Lite. If the console asks you to request model access, do it.
4. Instructions: `You are a polite assistant that explains how online order tracking works. Keep answers short.`
5. Choose **Save**, then **Prepare**.
6. In the test window, ask: `How can I track my order?`
7. Open the trace for the answer and read the reasoning steps.
8. Clean up: go back to the **Agents** list, select `order-demo-agent` and delete it.

## Exam tips

- "Build an agent in the console with little or no code" points to **Amazon Bedrock Agents**.
- "Open-source SDK", "build agents in code" or "any model" points to **Strands Agents**.
- "Run agents securely at scale", "any framework", "memory" or "agent identity" points to **Amazon Bedrock AgentCore**.
- **Action groups** define what a Bedrock agent can do, usually backed by Lambda functions.
- **AgentCore Gateway** turns existing APIs into tools; **AgentCore Identity** handles who the agent is and what it can access.

## Key terms

- **Agent loop**: the cycle of reasoning, calling a tool, reading the result and deciding the next step.
- **Action group**: in Bedrock Agents, a set of actions described by a schema and usually run by a Lambda function.
- **SDK**: a software development kit, a library you use in your own code.
- **MCP (Model Context Protocol)**: an open standard for connecting agents to external tools and data.
- **Trace**: a step-by-step record of an agent's reasoning, tool calls and results.
- **AgentCore Runtime, Memory, Gateway, Identity, Observability**: AgentCore services for hosting, remembering, connecting tools, controlling access and monitoring agents.
