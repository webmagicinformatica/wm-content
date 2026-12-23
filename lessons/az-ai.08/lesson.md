# The Foundry SDK and the Responses API in Python

You have a model deployed in Microsoft Foundry, and the playground answers well. Now a teammate asks for the same thing inside a Python script that runs every night. What do you install, how does the script sign in, and which call actually sends the prompt? It takes about fifteen lines.

## The pieces

| Piece | What it is |
|---|---|
| **Foundry SDK** (`azure-ai-projects`, version 2.x) | A Python library that talks to a Foundry project through one **project endpoint** |
| **azure-identity** | Signs your code in with Microsoft Entra ID (`DefaultAzureCredential`) |
| **openai** | The OpenAI Python library; the Foundry SDK hands you a client from it |
| **Responses API** | The API you call to send a prompt and get a response |

The project endpoint looks like `https://<resource-name>.services.ai.azure.com/api/projects/<project-name>`. You find it on the project's **Home** page in the Foundry portal.

## Install and sign in

You need Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "azure-ai-projects>=2.3.0" azure-identity openai
az login
```

`DefaultAzureCredential` tries several ways to get a Microsoft Entra ID token: your `az login` session, a managed identity when the code runs in Azure, environment variables and others. In Azure Cloud Shell you are already signed in. When the code runs in Azure, for example in a web app, it picks up a managed identity, so you never handle a secret. The **project endpoint accepts only Entra ID tokens, not API keys**, so your identity needs a role on the Foundry resource, such as **Foundry User**. If you see 401 or 403, check the sign-in and the role.

## The code

```python
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
client = project.get_openai_client()

response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="Answer in two sentences.",
    input="What is a context window?",
)

print(response.output_text)
print(response.usage.input_tokens, response.usage.output_tokens)
print(response.id)
```

Step by step:

1. **`AIProjectClient(endpoint=..., credential=DefaultAzureCredential())`** connects to the project with Entra ID.
2. **`project.get_openai_client()`** returns an OpenAI client already pointed at your project and signed in.
3. **`client.responses.create(...)`** sends the prompt. `model` is your **deployment name** (the name you gave the deployment, which can differ from the model name; a wrong name usually returns a 404 error). `instructions` is the system prompt. `input` is the user's text, or a list of messages.
4. The **response** object holds:
   - `output_text`: the model's answer as one string;
   - `usage`: token counts (`input_tokens`, `output_tokens`, `total_tokens`), which is what you are billed for;
   - `id`: the response's id, which you can pass as `previous_response_id` on the next call to continue the conversation.

You can add the configuration parameters from the playground as arguments, such as `max_output_tokens`, or `reasoning={"effort": "low"}` on a reasoning model.

## Keep settings out of the code

Read the endpoint and the deployment name from **environment variables**, as above. Then the same script runs against a test project and a production project without edits, and nothing sensitive ends up in source control.

```bash
export PROJECT_ENDPOINT="https://<resource-name>.services.ai.azure.com/api/projects/<project-name>"
export MODEL_DEPLOYMENT="<your-deployment-name>"
python3 ask.py
```

## The alternative: the OpenAI SDK directly

The playground's code view often shows another route: the plain OpenAI SDK against the resource's **OpenAI v1 endpoint**, `https://<resource-name>.openai.azure.com/openai/v1/`. That endpoint accepts an **API key** or an Entra ID token.

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url=os.environ["OPENAI_V1_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)
response = client.responses.create(model=os.environ["MODEL_DEPLOYMENT"], input="Hello")
print(response.output_text)
```

Both routes use the same `responses.create` call. The Foundry SDK route adds Entra ID sign-in and access to the rest of the project, such as agents.

## What replaced what

The **Responses API** is the current way to call models and agents. The older **Assistants API** (threads and runs) and the `azure-ai-inference` package were retired in August 2026. The Chat Completions API still works with many models, but new code should use the Responses API. If you find a tutorial that uses them, treat it as out of date.

## Try it

1. In Azure Cloud Shell (or a terminal after `az login`), create a virtual environment and install the three packages above.
2. Export `PROJECT_ENDPOINT` from your project's Home page and `MODEL_DEPLOYMENT` with your deployment's name.
3. Save the code above as `ask.py` and run `python3 ask.py`. Expect a two-sentence answer, two token counts and an id starting with `resp_`.
4. Clean up: nothing new was created in Azure. Delete the folder if you like.

## Exam tips

- `AIProjectClient` needs the **project endpoint** and a **credential** (`DefaultAzureCredential`).
- The project endpoint accepts **Entra ID only**; API keys work on the OpenAI v1 endpoint.
- `responses.create(model=<deployment name>, instructions=..., input=...)` sends a prompt; read `output_text`.
- 401 or 403 means a sign-in or role problem (for example, a missing Foundry User role).

## Key terms

- **Foundry SDK**: the `azure-ai-projects` Python library for working with a Foundry project.
- **Project endpoint**: the URL of a Foundry project, used by the Foundry SDK.
- **DefaultAzureCredential**: a credential that finds a Microsoft Entra ID identity automatically.
- **Responses API**: the API for sending prompts to models and agents and getting responses.
- **Deployment name**: the name you gave a model deployment, used as `model` in code.
- **Usage**: the token counts returned with each response.
