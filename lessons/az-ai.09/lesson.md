# Foundry Agent Service: agents, instructions and tools

A user asks your chat app, "What did the city council decide about bus fares this week?" A model on its own can't answer that: it only knows what it saw in training, and it can't look anything up. Now imagine the same model with permission to search the web, read your company's files or run a few lines of code. That combination is an **agent**, and **Foundry Agent Service** is the part of Microsoft Foundry that builds, runs and publishes agents.

## What an agent is made of

An agent in Microsoft Foundry packages three things into one reusable component:

| Part | What it does | Example |
|---|---|---|
| **Model** | A model deployment that does the reasoning and writes the answer | your `gpt-5.4-mini` deployment, or a newer model in the catalog |
| **Instructions** | The system prompt: role, scope, tone and what to refuse | "You answer questions about our products only." |
| **Tools** | Abilities the model can choose to use | web search, file search, code interpreter |

The agent has a **name**, gets a new **version** each time you save a change, and has its own **endpoint**, so apps call the agent by name instead of repeating the instructions and tool settings in their code. The model decides on each turn whether to call a tool, reads the tool's result, and then writes its answer.

## Agent types

- **Prompt agents**: defined declaratively (model, instructions, tools) in the Foundry portal or with the SDK, and hosted by Foundry. Most agents start here.
- **Voice agents**: prompt agents you talk to, connected through Azure Speech Voice Live.
- **Hosted agents**: your own code or container (for example built with Microsoft Agent Framework or LangGraph), run and managed by Foundry.

## Built-in tools

| Tool | Use it when the agent must... |
|---|---|
| **Web search** | answer about current events or public facts, with citations |
| **File search** | answer from documents you upload |
| **Code interpreter** | calculate, analyse a data file or draw a chart by running Python in a sandbox |
| **Foundry IQ** | answer from a knowledge base built on your own sources, with citations |
| **MCP servers** | use tools another system exposes through the Model Context Protocol |
| **OpenAPI tools** | call a web API described by an OpenAPI specification |
| **Function calling** | ask your app to run one of your functions; your code runs it and returns the result |
| **Agent-to-agent (A2A)** | hand part of the task to another agent |

Add only the tools the agent needs. Every extra tool is one more thing the model can choose wrongly, and some tools, such as web search, are billed per use.

## Conversations and responses

When someone chats with an agent, the chat is a **conversation**, and each turn produces a **response**. The conversation stores the history (its items: messages, tool calls and outputs), so follow-up questions keep their context.

This replaced the older model of **threads**, **messages** and **runs** from the Assistants API, which retired in August 2026. In current documentation you'll see conversations, items, responses and agent versions instead.

## Guardrails, monitoring and publishing

- **Guardrails**: every agent gets a guardrail that checks user input and output, and for agents also tool calls and tool responses. An agent's guardrail overrides the guardrail on its model deployment.
- **Monitoring**: the agent's **Monitor** tab shows traces of each run (which tools were called, with what result), token usage and cost.
- **Publishing**: try the agent in a **Preview web app**, then publish it to channels such as **Microsoft Teams** and **Microsoft 365 Copilot**.

## Agent or a single model call?

Use a **single model call** when the answer can come from the prompt alone: rewrite an email, summarise a pasted text, classify a review.

Use an **agent** when the task needs tools (search, files, code), actions in other systems, or several steps where the next step depends on the last result.

## A worked example

A travel company wants a "policy helper" for its staff:

1. **Model**: a `gpt-5.4-mini` deployment.
2. **Instructions**: "Answer questions about our travel and expenses policy only. Cite the policy section. If the answer isn't in the policy, say so."
3. **Tools**: Foundry IQ with the policy documents, and nothing else. No web search, because answers must come from the company's own policy.

A user asks, "Can I book business class for a nine-hour flight?" The agent calls the Foundry IQ tool, gets the relevant policy section, and answers with a citation. The trace in the Monitor tab shows the tool call and the tokens used.

With the SDK, a prompt agent like this is created as a new version:

```python
import os
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
agent = project.agents.create_version(
    agent_name="policy-helper",
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT"],
        instructions="Answer questions about our travel policy only. Cite the section.",
    ),
)
print(agent.name, agent.version)
```

Tools are added to the definition's `tools` list, or in the portal from the agent's **Tools** menu.

## Try it

1. In the Foundry portal (ai.azure.com), open your project and select **Build** > **Agents**.
2. Open an existing agent, or create one with a model deployment and a one-line instruction.
3. Look at the **Tools** list and note which tools are available to add.
4. Ask the agent a question and open the **Monitor** tab to see the trace and token usage.
5. Clean up: delete the agent if you created it only for this exercise (an idle agent costs nothing).

## Exam tips

- An agent = **model + instructions + tools**, packaged with a name, versions and an endpoint.
- Choose an agent when the task needs **tools, actions or several steps**; a single call when the prompt alone is enough.
- **Web search** for current public facts; **code interpreter** for calculations and data files; **file search** or **Foundry IQ** for your own documents.
- Conversations and responses replaced **threads and runs** (the retired Assistants API).
- An agent's guardrail **overrides** its model deployment's guardrail.

## Key terms

- **Agent**: a model, instructions and tools packaged as a reusable, versioned component.
- **Foundry Agent Service**: the Microsoft Foundry service that builds, runs and publishes agents.
- **Prompt agent**: an agent defined declaratively and hosted by Foundry.
- **Tool**: an ability the model can call, such as web search or code interpreter.
- **Conversation**: one chat with an agent; it keeps the history.
- **Response**: the result of one turn in a conversation.
