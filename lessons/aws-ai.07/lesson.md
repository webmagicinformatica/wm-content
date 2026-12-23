# Agents on AWS: Bedrock Agents, AgentCore and Strands Agents

Imagine an assistant that checks an order, reads the returns policy and replies to a customer. You know what an agent is. The practical question is where to build it and how to run it. On AWS the answer changed in 2026, so older tutorials can mislead you.

## The current picture

| Option | What it is | Status and role |
|---|---|---|
| Amazon Bedrock Agents (now **Bedrock Agents Classic**) | The original managed agent, built in the console | Closed to new accounts since 30 July 2026 |
| **AgentCore harness** | A managed agent declared in configuration | Recommended for new managed agents |
| **Strands Agents** | An open-source SDK (software development kit) for agents in code | Open source; full control, any model |
| **Amazon Bedrock AgentCore** services | Core services include Runtime, Memory, Gateway, Identity, Policy and Observability | Run any agent securely at scale |

They answer different questions: "Should AWS run the agent loop?", "Do I want full control in code?" and "How do I run this safely for many users?"

## Bedrock Agents, now Bedrock Agents Classic

Amazon Bedrock Agents arrived in 2023, and many exam questions still describe it. AWS runs the agent loop for you (reasoning, calling a tool, reading the result, deciding the next step). You configure:

- **A foundation model** and plain-language **instructions**.
- **Action groups**: the actions the agent can take, described with an OpenAPI schema or function details. Usually an AWS Lambda function does the work, such as looking up an order.
- **Knowledge bases**, so it answers from your documents (RAG), and **guardrails**, so it stays safe and on topic.

In July 2026 AWS renamed it **Bedrock Agents Classic** and put it in maintenance mode. Existing agents keep working for everyone, but only accounts with Bedrock Agents activity in the previous 12 months can still create agents. It gets no new features and its model list is frozen. AWS recommends AgentCore for new work, and AWS tooling (the AgentCore CLI and a migration skill) can bring a Classic agent's configuration across.

## The AgentCore harness

The harness gives you a managed agent without writing the loop. You declare the model, a system prompt, the tools and memory in configuration, and AgentCore runs the loop, compute, memory, identity and tracing. Classic ideas map across: an action group becomes a tool through AgentCore Gateway, an attached knowledge base becomes a retrieval tool, and session memory becomes AgentCore Memory.

## Strands Agents: build in code

Strands Agents is AWS's open-source, model-driven SDK: you give the agent a model, a prompt and tools, and the model decides which tool to use and when. By default it uses models on Amazon Bedrock, and it works with other providers too. Tools can be your own functions or tools from MCP servers (Model Context Protocol, the open standard for connecting agents to external systems).

```python
from strands import Agent, tool

@tool
def order_status(order_id: str) -> str:
    """Return the status of an order."""
    return f"Order {order_id} has shipped."

agent = Agent(tools=[order_status])
agent("Where is order 1042?")
```

The `@tool` decorator turns a Python function into a tool, and its docstring tells the model when it is useful. You get full control, but you decide where the agent runs and how it is operated.

## Amazon Bedrock AgentCore: run in production

An agent that works on your laptop is not ready for thousands of users. AgentCore services work together or alone, with any framework and any model. The core ones are:

- **Runtime**: secure, serverless hosting, with each user's session kept separate.
- **Memory**: short-term memory for a session and long-term memory across sessions.
- **Gateway**: turns existing APIs and Lambda functions into tools.
- **Identity**: who the agent is and what it can reach, including acting for a user.
- **Policy**: rules on what an agent may do with its tools.
- **Observability**: traces and metrics for every step.

AgentCore also offers built-in tools (Browser, Code Interpreter), evaluations and more; check the AgentCore documentation for the full list.

## Tracing an agent

An agent makes choices you did not script, so you need to see them. A **trace**, from the Classic test window or AgentCore Observability, shows the question and the agent's reasoning, the tool it called with its input, the observation that came back, and the final answer. Traces reveal wrong tool choices, loops and slow or costly steps.

## How to choose

| If the team needs... | Start with |
|---|---|
| A managed agent, little code | The AgentCore harness (or Classic, if the account already uses it) |
| Full control in code | Strands Agents |
| Secure hosting, memory, identity and monitoring at scale | AgentCore services |

They combine: a common pattern is a Strands agent deployed on AgentCore Runtime, with the order API exposed through Gateway, the signed-in customer handled by Identity, preferences in Memory and every step in Observability.

## Try it

This uses your own AWS account and costs a fraction of a US cent in model tokens (check the Amazon Bedrock pricing page).

1. In the AWS console, choose US East (N. Virginia) and open **AWS CloudShell**.
2. Run `python3 --version`. Strands needs Python 3.10 or later; if CloudShell is older, install it with `sudo dnf install -y python3.11` and use `python3.11` in the next step.
3. Run `python3 -m venv ~/strands-env && source ~/strands-env/bin/activate && pip install strands-agents`.
4. Save the example above as `agent.py` (for example with `nano agent.py`) and run `python agent.py`. The agent calls your tool and answers from its result.
5. Clean up: `deactivate && rm -rf ~/strands-env agent.py`.

Strands uses an Anthropic Claude model on Bedrock by default, which may ask for a one-time use-case form. If the model isn't available, see the Strands documentation for setting another Bedrock model, such as an Amazon Nova model.

## Exam tips

- "Managed agent in the console with action groups" describes **Amazon Bedrock Agents** (now Classic). Know instructions, action groups, knowledge bases, guardrails and traces.
- **Action groups** define what a Bedrock agent can do, backed by Lambda functions or an API schema.
- "Open-source SDK", "agents in code" or "any model" points to **Strands Agents**.
- "Run agents securely at scale", "any framework", "memory" or "agent identity" points to **AgentCore**. **Gateway** turns APIs into tools; **Identity** controls access.
- For a new project, AWS recommends **AgentCore**: the harness, or your own code on Runtime.

## Key terms

- **Bedrock Agents Classic**: the 2023 Bedrock Agents, closed to new accounts since July 2026.
- **AgentCore harness**: a managed agent declared in configuration, run by AgentCore.
- **Action group**: in Bedrock Agents, actions described by a schema and usually run by Lambda.
- **MCP**: an open standard for connecting agents to tools and data.
- **Trace**: a step-by-step record of an agent's reasoning, tool calls and results.
