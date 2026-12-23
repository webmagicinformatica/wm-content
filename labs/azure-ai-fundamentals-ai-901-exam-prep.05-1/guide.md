# Lab: Build a Python chat client with the Foundry SDK in Azure Cloud Shell

**Goal:** write `chat.py`, a small command-line chat client that calls your model deployment through the Foundry SDK and the Responses API, keeps the conversation going with `previous_response_id`, and prints the token usage of every turn.

**Where and cost:** your own Azure subscription: the Microsoft Foundry portal and Python in Azure Cloud Shell (Bash) in your browser. About 25 minutes. Nothing new is created in Azure; you pay only for the tokens of your test questions, a few cents at most on Global Standard.

**Before you start:** you need the Foundry project and the gpt-5.4-mini deployment from the lab on creating a Microsoft Foundry project. If your deployment has a different name, use your name wherever this lab says `gpt-5.4-mini`.

## 1. Open Cloud Shell and create a virtual environment

1. Go to https://portal.azure.com and select the **Cloud Shell** icon in the top bar. Choose **Bash**. If it asks about storage, choose the option that needs no storage account (an ephemeral session).
2. Check that you are signed in to the right subscription and have Python 3.10 or later:

   ```bash
   az account show --query name -o tsv
   python3 --version
   ```

   Expect your subscription name and a version such as `Python 3.12.x`.
3. Create a folder and a virtual environment, then install the packages:

   ```bash
   mkdir -p ~/chat-client && cd ~/chat-client
   python3 -m venv .venv
   source .venv/bin/activate
   pip install "azure-ai-projects>=2.3.0" azure-identity openai
   ```

   The prompt now starts with `(.venv)`, and pip ends with `Successfully installed ...`. An ephemeral Cloud Shell session doesn't keep files: if the session ends (for example after about 20 minutes without activity), the folder is gone and you repeat these commands. Within the same session, run `cd ~/chat-client && source .venv/bin/activate` to get back.

## 2. Set the endpoint and deployment name

1. In a new browser tab, open https://ai.azure.com and your project. On the project **Home** page, copy the **Project endpoint** (it ends with `/api/projects/<your-project>`). Don't copy the Azure OpenAI endpoint or the API key: the project endpoint uses Microsoft Entra ID only.
2. In **Build** > **Models**, check the exact name of your deployment.
3. Back in Cloud Shell, set two environment variables, pasting your own values:

   ```bash
   export PROJECT_ENDPOINT="https://<your-resource>.services.ai.azure.com/api/projects/<your-project>"
   export MODEL_DEPLOYMENT="gpt-5.4-mini"
   ```

   These live only in this Cloud Shell session, so nothing ends up in a file.

## 3. Write and test a single call

1. Create `chat.py` with one call to the model:

   ```bash
   cat > chat.py <<'EOF'
   import os
   from azure.ai.projects import AIProjectClient
   from azure.identity import DefaultAzureCredential

   project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                             credential=DefaultAzureCredential())
   client = project.get_openai_client()

   response = client.responses.create(
       model=os.environ["MODEL_DEPLOYMENT"],
       instructions="You are a friendly expert on the history of computing. Answer in at most four sentences.",
       input="Who was Ada Lovelace?",
   )
   print(response.output_text)
   EOF
   ```

2. Run it:

   ```bash
   python3 chat.py
   ```

   Expect a short answer about Ada Lovelace after a few seconds.

**If it fails:**

- **401 or 403**: your account lacks a role on the Foundry resource. In the Azure portal, open the Foundry resource in `rg-ai901-labs`, select **Access control (IAM)** > **Add** > **Add role assignment**, choose **Foundry User**, select **Next**, add your own account under **Members**, then **Review + assign**. Wait a few minutes and run it again. Assigning roles needs **Owner** (or **User Access Administrator**); with only Contributor, ask the subscription owner to assign the role for you.
- **404**: the endpoint or `MODEL_DEPLOYMENT` is wrong. Check both with `echo $PROJECT_ENDPOINT $MODEL_DEPLOYMENT`.
- **KeyError**: an environment variable isn't set in this session. Run the `export` lines again.

## 4. Add the conversation loop

Replace `chat.py` with the full client. You can also open it in the Cloud Shell editor with `code chat.py` and paste the Python part.

```bash
cat > chat.py <<'EOF'
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from openai import APIStatusError

INSTRUCTIONS = ("You are a friendly expert on the history of computing. "
                "Answer in at most four sentences. Say so if you are not sure.")

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
client = project.get_openai_client()

previous_id = None
print("Ask about the history of computing. Type quit to stop.")
while True:
    question = input("You: ").strip()
    if not question:
        continue
    if question.lower() == "quit":
        break
    extra = {"previous_response_id": previous_id} if previous_id else {}
    try:
        response = client.responses.create(
            model=os.environ["MODEL_DEPLOYMENT"],
            instructions=INSTRUCTIONS,
            input=question,
            max_output_tokens=2000,
            **extra,
        )
    except APIStatusError as err:
        print(f"Error {err.status_code}: {err.message}")
        continue
    print("Assistant:", response.output_text)
    print(f"[tokens: {response.usage.input_tokens} in, {response.usage.output_tokens} out]")
    previous_id = response.id
EOF
```

What it does: the instructions are sent on every turn; after each answer, `previous_id` stores the response id, and the next call passes it as `previous_response_id` so the service includes the earlier turns. The `except` block prints errors such as 429 (too many requests) and keeps the chat running.

## 5. Run a conversation

1. Start the client:

   ```bash
   python3 chat.py
   ```

2. Ask: `Who was Ada Lovelace?`
3. Ask a follow-up that only makes sense with the first answer: `What did she write about Babbage's Analytical Engine?`
   The answer should talk about Ada Lovelace's notes without asking who "she" is.
4. Look at the token lines. The **in** count on the second turn is larger than on the first, because the earlier question and answer were sent again.
5. Type `quit`. You return to the Bash prompt.

## Check your work

You are done when `chat.py`:

- answers a first question and a follow-up that relies on the earlier answer ("she" is understood);
- prints a token usage line after each turn, with the input count growing on the follow-up;
- stops cleanly when you type `quit`.

## Clean up

Nothing new to delete in Azure: the app uses your existing deployment. If you like, delete the folder with `rm -rf ~/chat-client`. In an ephemeral session it disappears when the session ends anyway; the agent client lab shows how to recreate it. Keep the Foundry project and the gpt-5.4-mini deployment for the next labs.
