# Building an agent in code with Strands Agents

When you built a tool-use loop with the Converse API, you wrote the plumbing yourself: check `stopReason`, find the `toolUse` block, run the function, send a `toolResult` with the same `toolUseId`, and call the model again. It works, but every new agent repeats that code. Strands Agents writes the loop for you, so you can focus on the model, the instructions and the tools.

## What Strands Agents is

**Strands Agents** is AWS's open-source agent SDK for Python and TypeScript. It is *model-driven*: the model plans the work and picks which tools to call, and the SDK runs the loop, calls your tools and feeds results back until the model gives a final answer. The same SDK powers the Amazon Bedrock AgentCore harness, so ideas you learn here carry over.

An agent in Strands is three things:

- a **model** (for example a Bedrock model),
- a **system prompt** (role, rules, tone),
- a list of **tools**.

```python
Agent(model=..., system_prompt=..., tools=[...])
```

## Install

Strands needs Python 3.10 or later and AWS credentials, and runs anywhere it has them, including AWS CloudShell (check `python3 --version` there first; the lab shows how to install a newer Python if needed).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install strands-agents strands-agents-tools
```

`strands-agents` is the SDK. `strands-agents-tools` adds ready-made tools.

## Tools with the @tool decorator

The `@tool` decorator turns a normal Python function into a tool. Strands reads the function's **docstring** as the tool description and its **type hints** as the input schema, so a clear docstring is part of your prompt. Say when to use the tool, what the argument means and what it returns.

Other tool sources:

- **Built-in and community tools** from `strands-agents-tools`, including a `retrieve` tool that queries a Bedrock knowledge base.
- **MCP tools**: connect an MCP client to an MCP server and pass its tools to the agent.

## Choosing the model

`BedrockModel` wraps the Converse API. Set the model explicitly: the SDK has a default model, and defaults can change between releases.

```python
from strands.models import BedrockModel
model = BedrockModel(model_id="us.amazon.nova-2-lite-v1:0", region_name="us-east-1", temperature=0.2)
```

Strands also supports other model providers, but the Bedrock model keeps your calls inside your AWS account and IAM.

## Worked example: a Ridgeway Gear agent

Save this as `agent.py` and run it in CloudShell with `python agent.py`.

```python
from strands import Agent, tool
from strands.models import BedrockModel

ORDERS = {"RG-1042": "shipped on 18 December, arriving in 2 to 3 days",
          "RG-1043": "being packed"}

@tool
def get_order_status(order_id: str) -> str:
    """Look up a Ridgeway Gear order. order_id looks like RG-1042. Returns the order status."""
    return ORDERS.get(order_id.upper(), f"No order found with ID {order_id}.")

@tool
def get_return_policy(category: str) -> str:
    """Return the return policy for a product category such as boots, tents or jackets."""
    return "Unworn items can be returned within 30 days. Worn boots can be returned only if faulty."

model = BedrockModel(model_id="us.amazon.nova-2-lite-v1:0", region_name="us-east-1", temperature=0.2)
agent = Agent(
    model=model,
    system_prompt="You are the Ridgeway Gear help desk. Use the tools; never guess order details.",
    tools=[get_order_status, get_return_policy],
)

agent("Where is order RG-1042, and can I return the boots in it?")
agent("And what about order RG-1099?")
```

What happens on the first question:

1. The model reads the question and the two tool descriptions.
2. It asks for `get_order_status` with `RG-1042`. Strands runs your function and sends the result back.
3. It asks for `get_return_policy` with `boots`. Strands runs it too.
4. The model writes one answer that uses both results.

The order data and the policy text here are made up for the example. Strands prints the answer as it streams, and you can see each tool call in the output.

The second question works without repeating the context, because **conversation state lives in the agent object**. Restart the script and that history is gone. For production you add session storage and long-term memory, for example AgentCore Memory.

## Key options and limits

| Setting | What it does |
|---|---|
| `system_prompt` | Stable rules: role, tone, what to refuse |
| `tools=[...]` | Functions, built-in tools or MCP tools the model may call |
| `BedrockModel(model_id=..., temperature=...)` | Which model and how random |
| The agent object | Holds the conversation for this process only |

Your code still owns safety. The model only *asks* for a tool; your function decides what really happens, so validate inputs and check permissions inside each tool. For example, if customers may see only their own orders, the order function checks who is asking before it answers. A rule written only in the system prompt can be argued around by a clever message; a check in code cannot.

## Try it

1. In CloudShell (us-east-1), create the virtual environment and install the two packages.
2. Save `agent.py` from the worked example and run it.
3. Ask a question that needs both tools and read the tool calls in the output.
4. Change the system prompt to refuse discount requests, ask for a discount, and check the answer.
5. Clean up: nothing runs after the script ends. Delete the `.venv` folder if you don't need it.

## Common mistakes

- Relying on the SDK's default model instead of setting `model_id`.
- Vague docstrings such as "gets data": the model then calls the tool at the wrong time.
- Expecting the agent to remember a conversation after the process restarts.
- Putting checks in the prompt instead of in the tool function.

## Key terms

- **Strands Agents**: AWS's open-source, model-driven agent SDK for Python and TypeScript.
- **@tool**: a decorator that turns a Python function into a tool, using its docstring and type hints.
- **BedrockModel**: the Strands model class for Amazon Bedrock.
- **Agent loop**: model call, tool call, result, repeat, until a final answer.
