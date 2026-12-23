# A client app for an agent: conversations and responses in Python

Your `computing-historian` agent works well in the Foundry portal. It has instructions, a web search tool and a tested scope. Now you want people to use it from a script, a web page or a chat bot. Do you copy the instructions and tool settings into your code? No. The agent already lives in Microsoft Foundry, so your client only has to connect to it, start a conversation and send messages. That takes about twenty lines of Python.

## Where to start: Continue in code

In the agent playground, **Continue in code** (the `</>` button) shows a starting sample in Python. It uses the same pieces as any Foundry SDK app:

- `azure-ai-projects` (version 2.x) and `azure-identity`, installed with `pip install "azure-ai-projects>=2.3.0" azure-identity openai`;
- the **project endpoint** from the project's **Home** page;
- the **agent name**.

The project endpoint accepts **Microsoft Entra ID only**, not API keys, so the sample signs in with `DefaultAzureCredential`. In Azure Cloud Shell you're already signed in; on your own computer run `az login` first.

## The four calls

```python
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential(),
                          allow_preview=True)
client = project.get_openai_client(agent_name="computing-historian")

conversation = client.conversations.create()

response = client.responses.create(
    conversation=conversation.id,
    input=[{"role": "user", "content": "Who was Alan Turing?"}],
)
print(response.output_text)
```

1. **`AIProjectClient(...)`** connects to the project with Entra ID. The portal's sample also sets `allow_preview=True`, which lets the client use features that are still in preview; keep it as the sample shows.
2. **`get_openai_client(agent_name=...)`** returns an OpenAI client **bound to your agent**. Every response it creates goes through the agent, so the agent's model, instructions, tools and guardrail apply. Notice there is no `model` argument and no `instructions`: they live in Foundry.
3. **`conversations.create()`** starts a **conversation**, which stores the history of the chat.
4. **`responses.create(conversation=conversation.id, input=[...])`** sends one user message as a turn in that conversation and returns a **response**. Read the answer from `response.output_text`.

## Keeping context

Because each turn is added to the same conversation, follow-up questions work. Ask "Who was Alan Turing?" and then "What did he do during the war?", and the agent knows who "he" is. You don't resend the earlier messages yourself; the conversation holds them as **items**: the user's messages, the agent's replies and any tool calls in between. One agent can also serve many clients at once: a script, a web page and a chat bot can each start their own conversations with the same agent.

This replaces the **threads** and **runs** of the retired Assistants API: a conversation is the new thread, and a response is the new run, except that it returns directly, with no polling.

## A command-line loop

```python
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from openai import APIStatusError

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential(),
                          allow_preview=True)
client = project.get_openai_client(agent_name=os.environ["AGENT_NAME"])
conversation = client.conversations.create()

while True:
    question = input("You: ").strip()
    if question.lower() == "quit":
        break
    if not question:
        continue
    try:
        response = client.responses.create(
            conversation=conversation.id,
            input=[{"role": "user", "content": question}],
        )
    except APIStatusError as err:
        print(f"Error {err.status_code}: {err.message}")
        continue
    print("Agent:", response.output_text)
```

Set `PROJECT_ENDPOINT` and `AGENT_NAME` with `export` before you run it, so nothing environment-specific is written in the code.

## Handling errors

| Error | Usual cause | Fix |
|---|---|---|
| **401 or 403** | not signed in, or no role on the Foundry resource | sign in; assign the **Foundry User** role |
| **404** | wrong agent name or project endpoint | check the name in **Build** > **Agents** |
| **429** | too many requests for the deployment's limit | wait and try again |

Catching `APIStatusError` keeps the chat running after a failed turn.

## Why the client stays small

The agent's instructions, tools and guardrail are stored in Foundry. If you tighten the instructions or add a tool in the portal and save, the next call from your client uses the new version. Your code doesn't change. That is the main advantage over a plain model call, where every setting lives in the code.

## Try it

1. In Azure Cloud Shell, activate a virtual environment and install `azure-ai-projects`, `azure-identity` and `openai`.
2. Export `PROJECT_ENDPOINT` from the project's Home page and `AGENT_NAME` with your agent's name.
3. Save the loop above as `agent_client.py` and run `python3 agent_client.py`.
4. Ask a question, then a follow-up that uses "he" or "she", then an off-topic question. The agent should keep context and decline the off-topic one.
5. Clean up: nothing new is created in Azure. Delete the folder if you like.

## Exam tips

- `get_openai_client(agent_name=...)` **binds** the client to an existing agent.
- `conversations.create()` starts the chat; `responses.create(conversation=..., input=[...])` sends each turn.
- The **conversation** keeps the history, so follow-ups work without resending messages.
- Conversations and responses replaced **threads and runs**; the project endpoint needs **Entra ID**.

## Key terms

- **Continue in code**: the agent playground's starting code sample.
- **Agent binding**: an OpenAI client created with `agent_name`, so its responses go through the agent.
- **Conversation**: a stored chat history that responses are added to.
- **Response**: the agent's result for one turn, with `output_text`.
- **APIStatusError**: the OpenAI library's exception for an HTTP error such as 401 or 429.
