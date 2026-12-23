# Prompt agents in code: create versions and run conversations with the Foundry SDK

The bike shop's support agent was first built by clicking through the Foundry portal. Now the team wants it in source control: reviewed in pull requests, recreated in a test project, and rolled back if a change goes wrong. A **prompt agent** is a definition (a model, instructions and tools) that Foundry Agent Service stores and runs for you. With the Foundry SDK you create it, version it and talk to it from Python.

## Creating an agent version

You create an agent by creating its first **version**. A version is an immutable snapshot of the definition, identified by the agent's name and a version number.

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
    agent = project.agents.create_version(
        agent_name="bike-support",
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_DEPLOYMENT"],
            instructions="You are a support agent for a bike shop. Keep answers to three sentences.",
            tools=[],
        ),
    )
    print(agent.name, "version", agent.version)
```

- `agent_name` is the stable name apps call.
- `PromptAgentDefinition` holds the **model** (a deployment name), the **instructions** and the **tools**.
- The first call prints `bike-support version 1`.

## Running a conversation

To talk to the agent, ask the project for an OpenAI client bound to it, create a **conversation** and send messages with `responses.create`:

```python
with project.get_openai_client(agent_name="bike-support") as openai:
    conversation = openai.conversations.create()
    for message in ["Can I return a helmet after three weeks?", "And if I lost the receipt?"]:
        response = openai.responses.create(conversation=conversation.id, input=message)
        print(response.output_text)
```

The conversation keeps the history on the server, so the second question ("And if I lost the receipt?") is understood without repeating the first.

## Reading the response

A response has more than text:

- **`output_text`**: the final answer as a string.
- **`output`**: the list of items the agent produced: messages, **tool calls** such as `function_call` or `file_search_call`, and approval requests. Message content can carry **annotations**, such as file citations.
- **`usage`**: input, output and total tokens for the call.

When `output` contains a `function_call`, your code runs the function and sends a `function_call_output` in the next `responses.create` call on the same conversation. Submit tool outputs promptly: a run expires 10 minutes after it is created.

## Updating and managing versions

You don't edit a version. To change the instructions or tools, call `create_version` again with the same `agent_name`: that creates version 2, and version 1 stays as it was. That makes rollback easy and lets you compare versions in evaluations.

- List versions with `project.agents.list_versions(agent_name="bike-support")`.
- Delete one with `project.agents.delete_version(agent_name=..., agent_version=...)`.
- The agent you see under **Build > Agents** in the Foundry portal is the **same resource**. A version created in code appears in the portal, and one created in the portal can be called from code. The portal can run an agent with function tools, but function definitions are created and edited in code.

Versions also make evaluation fair: run the same test set against version 1 and version 2 and compare scores before you switch an app over.

## Ephemeral agents

Sometimes you don't want a stored agent at all. Call `responses.create` with `model`, `instructions` and `tools` in each request, and you have an **ephemeral agent**: nothing is stored in the project, and the definition ships with your app's code. Use it when the app owns the behaviour and you don't need portal visibility, versions or publishing. Use a stored prompt agent when several apps share it, when people outside the code need to see or test it, or when you want versioning and publishing.

## The Assistants API retired

Older material builds agents with the **Assistants API**: threads, messages and runs. That API retired on 26 August 2026. The current model is **agents** (versioned definitions), **conversations** (state) and **responses** (each turn). When you migrate, an assistant becomes an agent version, a thread becomes a conversation, and a run becomes a `responses.create` call.

## Try it

1. In Cloud Shell, activate `~/ai103` and set `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT`.
2. Run the creation code with an agent name such as `demo-agent` and note the version number.
3. Run the conversation code against `demo-agent` and ask a follow-up that depends on the first answer.
4. Change the instructions, run the creation code again, and confirm the version number went up.
5. Open **Build > Agents** in the Foundry portal and find both versions.
6. Clean up: delete both versions with `delete_version`.

## Exam tips

- "Create or update a prompt agent in Python" points to **`agents.create_version`** with a **`PromptAgentDefinition`**.
- Changing an agent creates a **new version**; earlier versions don't change.
- Multi-turn state on the server is a **conversation**; each turn is **`responses.create`**.
- Threads and runs belong to the **retired Assistants API**: not a valid answer for new work.
- "No stored agent; definition in the app" is an **ephemeral agent** with the Responses API.

## Key terms

- **Prompt agent**: an agent defined by a model, instructions and tools, run by Foundry Agent Service.
- **Agent version**: an immutable snapshot of an agent's definition.
- **Conversation**: the server-side record of a chat's turns.
- **Ephemeral agent**: model, instructions and tools sent with each Responses API call, with nothing stored.
- **Annotation**: extra data on a message, such as a citation to a file.
