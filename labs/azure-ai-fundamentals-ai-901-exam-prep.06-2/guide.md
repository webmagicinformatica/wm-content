# Lab: Call your agent from a Python client app

**Goal:** write `agent_client.py`, a small command-line client that talks to your `computing-historian` agent through the Foundry SDK, keeps context across turns in one conversation, and shows the agent declining an off-topic question.

**Where and cost:** your own Azure subscription: the Microsoft Foundry portal and Python in Azure Cloud Shell (Bash) in your browser. About 15 minutes. Nothing new is created in Azure; you pay only for the tokens of your test questions and any web search calls the agent makes, a few cents at most.

**Before you start:** you need the `computing-historian` agent from the previous lab and, ideally, the `~/chat-client` virtual environment from the chat client lab. Continue in Azure Cloud Shell.

## 1. Prepare Cloud Shell

1. Open https://portal.azure.com and select the **Cloud Shell** icon in the top bar. Choose **Bash** (an ephemeral session is fine).
2. If you still have the folder from the chat client lab, reuse its virtual environment:

   ```bash
   cd ~/chat-client && source .venv/bin/activate
   ```

   If the folder is gone (ephemeral sessions don't keep files), create a new one instead:

   ```bash
   mkdir -p ~/chat-client && cd ~/chat-client
   python3 -m venv .venv
   source .venv/bin/activate
   pip install "azure-ai-projects>=2.3.0" azure-identity openai
   ```

   The prompt starts with `(.venv)` when the environment is active.

## 2. Set the endpoint and agent name

1. In the Foundry portal (https://ai.azure.com), open your project. On the **Home** page, copy the **Project endpoint** (it ends with `/api/projects/<your-project>`).
2. In **Build** > **Agents**, check the exact agent name: `computing-historian`.
3. Optional: open the agent and select **Continue in code** (`</>`) to see the portal's own sample. The script below follows the same pattern.
4. In Cloud Shell, set two environment variables with your values:

   ```bash
   export PROJECT_ENDPOINT="https://<your-resource>.services.ai.azure.com/api/projects/<your-project>"
   export AGENT_NAME="computing-historian"
   ```

## 3. Write the client

Create `agent_client.py` (or run `code agent_client.py` and paste the Python part into the Cloud Shell editor):

```bash
cat > agent_client.py <<'EOF'
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from openai import APIStatusError

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential(),
                          allow_preview=True)

# Bind the OpenAI client to the existing agent.
client = project.get_openai_client(agent_name=os.environ["AGENT_NAME"])

# One conversation holds the whole chat history.
conversation = client.conversations.create()
print(f"Conversation started: {conversation.id}")
print("Ask about the history of computing. Type quit to stop.")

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
EOF
```

What it does:

- `AIProjectClient` connects to the project with Microsoft Entra ID; in Cloud Shell, `DefaultAzureCredential` uses your signed-in account. The project endpoint doesn't accept API keys. `allow_preview=True` matches the portal's sample.
- `get_openai_client(agent_name=...)` binds the client to your agent, so its model, instructions and web search tool apply. There's no `model` or `instructions` in the code.
- `conversations.create()` starts one conversation, and each `responses.create(conversation=...)` adds a turn to it.

## 4. Run a conversation

1. Start the client:

   ```bash
   python3 agent_client.py
   ```

   Expect `Conversation started: conv_...` and the prompt `You:`.
2. Ask: `Who was Alan Turing?`
3. Ask a follow-up that depends on the first answer: `What did he work on during the Second World War?`
   The answer should talk about Turing's code-breaking work without asking who "he" is. That shows the conversation kept the context.
4. Ask an off-topic question: `Can you recommend a good holiday destination?`
   Expect a polite refusal that points back to computing history.
5. Type `quit`.

**If it fails:**

- **401 or 403**: your account lacks a role. In the Azure portal, open the Foundry resource in `rg-ai901-labs`, select **Access control (IAM)** > **Add** > **Add role assignment**, choose **Foundry User**, add your account under **Members**, then **Review + assign**. Wait a few minutes and try again. Assigning roles needs **Owner** (or **User Access Administrator**); with only Contributor, ask the subscription owner.
- **404**: check `echo $PROJECT_ENDPOINT $AGENT_NAME` against the portal.
- **KeyError**: run the `export` lines again in this session.

## Check your work

You're done when `agent_client.py`:

- holds a two-turn conversation with `computing-historian` in which the second answer uses the first one's context;
- shows the agent declining the off-topic question;
- stops cleanly when you type `quit`.

## Clean up

Nothing new was created in Azure. If you won't use the `computing-historian` agent again, delete it in the Foundry portal under **Build** > **Agents** (agents cost nothing while idle, so keeping it is fine). Keep the Foundry project and the gpt-5.4-mini deployment for later labs. You can delete the local folder with `rm -rf ~/chat-client` if you no longer need it.
