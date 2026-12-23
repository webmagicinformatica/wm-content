# Building agents with Strands Agents and AWS Agent Squad

You have written a tool loop by hand with the Converse API: call the model, check `stopReason`, run tools, send results, repeat. It works, but every new agent repeats the same plumbing, and multi-agent designs multiply it. Agent frameworks package that loop. On AWS, two open-source projects come up often: **Strands Agents**, an SDK for building agents, and **AWS Agent Squad**, a router that sends each request to the right specialised agent.

## Strands Agents: model, tools, prompt

Strands Agents is an open-source SDK (Python, with TypeScript support too) from AWS. An agent is three things:

- a **model**: Amazon Bedrock is the default provider, and other providers are supported;
- **tools**: functions the model can call;
- a **system prompt**: the agent's job and rules.

Strands is **model-driven**: you do not write the plan. The model decides which tool to call, the SDK runs it and feeds the result back, and the loop continues until the model answers. Each round trip is a **cycle**.

### Tools

- **Decorated functions**: put `@tool` on a Python function. The SDK builds the tool definition from the function name, type hints and docstring, so write a clear docstring.
- **Built-in tools**: the `strands-agents-tools` package adds ready-made tools such as a calculator, file access and HTTP requests. Add only the ones the agent needs.
- **MCP servers**: an `MCPClient` connects to any MCP server, and its tools join the agent's list.

### Conversation and state

The agent keeps the conversation in `agent.messages`. A **conversation manager** trims it, for example a sliding window of recent messages, so long chats stay inside the context window. Separate **agent state** holds key-value data that is not sent to the model, and a session manager can persist both between requests.

## Worked example

```python
from strands import Agent, tool
from strands.models import BedrockModel
from strands_tools import calculator


@tool
def word_count(text: str) -> int:
    """Count the words in a piece of text."""
    return len(text.split())


model = BedrockModel(model_id="<inference-profile-id>", region_name="us-east-1")
agent = Agent(
    model=model,
    system_prompt="You are a concise writing assistant. Use tools for counting and arithmetic.",
    tools=[word_count, calculator],
)

result = agent("How many words are in 'small agents are easy to test', and what is that number times 12?")
print(result.metrics.get_summary()["total_cycles"])
```

Install with `pip install strands-agents strands-agents-tools`. The agent calls `word_count`, then `calculator`, and answers 6 words and 72. The metrics summary reports the cycles and the token usage. Use the inference profile ID of a low-cost model that supports tool use.

## Multi-agent patterns

| Pattern | How agents work together | Choose it when |
|---|---|---|
| **Agents as tools** | A main agent calls specialist agents as if they were tools | One coordinator, clear specialists |
| **Swarm** | Agents hand the task to each other on their own, sharing context | Open-ended work where the next step is not known in advance |
| **Graph** | Agents are nodes; edges you define set the order, with conditions | A known process with branches, such as triage, then billing or shipping |
| **Workflow** | Tasks with explicit dependencies run in a fixed order | Repeatable pipelines |
| **Agent-to-agent (A2A)** | Agents call each other over a standard protocol, across services | Agents owned by different teams or built with different frameworks |

The key exam contrast: a **swarm** lets agents decide who acts next; a **graph** or **workflow** fixes the order in your code. Fixed order is easier to test and audit; a swarm is more flexible.

```python
from strands import Agent
from strands.multiagent import Swarm

researcher = Agent(name="researcher", system_prompt="Find the facts.")
writer = Agent(name="writer", system_prompt="Write a short summary.")
swarm = Swarm([researcher, writer])
result = swarm("Summarise the benefits of serverless agents in three sentences.")
```

## AWS Agent Squad: route each request

**AWS Agent Squad** (formerly Multi-Agent Orchestrator) is an open-source framework for systems with several specialised agents behind one entry point. For each request, a **classifier**, usually an LLM, reads the request and the conversation history and picks the best agent: billing, technical support or travel, for example. Agent Squad keeps the **context** of each conversation, so a follow-up such as "and for my other order?" goes to the same agent with its history. The agents can be built with different technologies, such as an Amazon Bedrock model, an AWS Lambda function or an Amazon Lex bot.

Use it when the main problem is **routing** many kinds of requests to the right specialist, rather than several agents working on one task together.

## Where to run agents

- **Amazon Bedrock AgentCore Runtime**: serverless hosting for agents from any framework, with session isolation and long-running sessions.
- **AWS Lambda**: short, stateless agent calls within the function time limit.
- **Amazon ECS** with AWS Fargate, or other containers: long-running or custom setups you manage.

## Try it

1. In AWS CloudShell in us-east-1, run `python3 -m venv strands-env && source strands-env/bin/activate && pip install strands-agents strands-agents-tools`.
2. Save the worked example as `agent.py`, set the model ID and run `python3 agent.py`.
3. Read the output: the tool calls, the answer and the number of cycles.
4. Clean up: run `deactivate`, then `rm -rf strands-env agent.py`.

## Exam tips

- Strands Agents: model plus tools plus prompt, with a model-driven loop; tools are `@tool` functions, built-in tools or MCP servers.
- "Agents hand off to each other dynamically" points to a **swarm**; "a defined order with branches" points to a **graph** or workflow.
- "Route each request to the best of several specialised agents and keep context" points to **AWS Agent Squad**.
- "Agents built by different teams or frameworks must talk to each other" points to **A2A**.
- Host framework agents on AgentCore Runtime when you need isolation and long sessions.

## Key terms

- **Model-driven agent**: the model plans the steps; the framework runs the loop.
- **Cycle**: one round of model call and tool execution.
- **Swarm**: agents that hand off work to each other with shared context.
- **Graph**: agents connected by edges that define the order.
- **Classifier**: the component that picks an agent for each request.
