# Endpoints, keys and Microsoft Entra ID: how apps connect to Foundry

You copy a sample from the Foundry portal, paste in the API key from the Home page, run it, and get a 401 error: unauthorised. The key is correct. The problem is that you sent it to an endpoint that doesn't accept keys. Every call to Foundry needs two things to be right: **which endpoint** you call and **how you prove who you are**.

## Three kinds of endpoint

An **endpoint** is the base URL your app sends requests to. A Foundry resource exposes several, and each SDK expects a particular one.

| Endpoint | Example form | Used by |
|---|---|---|
| Project endpoint | `https://<resource>.services.ai.azure.com/api/projects/<project>` | The Foundry SDK (`azure-ai-projects`) for models and agents |
| OpenAI v1 endpoint | `https://<resource>.openai.azure.com/openai/v1/` | The OpenAI SDK, for calling deployed models directly |
| Foundry Tools endpoint | `https://<resource>.cognitiveservices.azure.com/` | Tool SDKs such as Azure Language's `azure-ai-textanalytics` |

You find the project endpoint, the Azure OpenAI endpoint and an API key on the project's **Home** page in the Foundry portal. A Foundry Tool's sample, on its **Code** tab, shows the endpoint that tool expects.

## API keys

An **API key** is a long secret string. You send it with each request, usually in an `api-key` header, and the service lets you in. Keys are simple, which is why many samples use them. But they have weaknesses:

- **Anyone with the key can call the service**, and the service can't tell who they are.
- Keys leak easily: pasted into code, committed to Git, shared in a chat.
- If a key leaks, you must **regenerate** it, and every app that used it breaks until updated. Resources have two keys so you can rotate one while apps use the other.

Keep keys out of code. Put them in environment variables for local tests, and in **Azure Key Vault** for real apps, where the app reads them using a **managed identity** (an identity Azure gives the app, with no password to store).

## Microsoft Entra ID

**Microsoft Entra ID** (formerly Azure Active Directory) is Azure's identity service. Instead of a shared secret, your app signs in as a **user** or a **managed identity** and gets a short-lived **token**. The service checks the token and the roles that identity holds.

In Python, `DefaultAzureCredential` from `azure-identity` does this for you. It tries several sign-in methods in order: environment settings, a managed identity, and your Azure CLI sign-in (`az login`), among others. On your laptop it uses your `az login`; in Azure Cloud Shell you are already signed in; in production it uses the app's managed identity. The code doesn't change.

**The project endpoint accepts only Microsoft Entra ID.** A project can contain privileged resources (agents, files, connections), so key-based authentication is not supported there. Keys work on the OpenAI v1 endpoint and on Foundry Tools endpoints.

## Roles

Entra ID works with **role-based access control (RBAC)**: an identity gets a role on a resource, and the role decides what it can do. To use a Foundry project, an identity needs the **Foundry User** role (formerly Azure AI User) on the Foundry resource or project. If your code gets a 401 or 403 from a project, check sign-in first, then this role assignment in the Azure portal under **Access control (IAM)**.

## REST calls

Every SDK call becomes an HTTPS request with a JSON body. The difference is the header:

- a key: `api-key: <key>`;
- Entra ID: `Authorization: Bearer <token>`.

```bash
curl -s "${OPENAI_V1_ENDPOINT}responses" \
  -H "api-key: $AZURE_OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "my-chat-deployment", "input": "Say hello in five words."}'
```

The response is JSON that includes the model's output text and token usage.

## Worked example: a keyless Python call

This app calls a model through the project endpoint with Entra ID. The endpoint and deployment name come from environment variables, not from the code:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

client = project.get_openai_client()
response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    input="Say hello in one short sentence.",
)
print(response.output_text)
```

There is no key anywhere. `DefaultAzureCredential` gets a token from your sign-in, and the Foundry User role decides whether the call is allowed.

## Try it

1. In the Foundry portal, open your project's **Home** page and identify the project endpoint and the Azure OpenAI endpoint. Notice the different host names.
2. In Azure Cloud Shell, run `az account show` to confirm who you are signed in as.
3. In the Azure portal, open your Foundry resource, select **Access control (IAM) > View my access**, and check which roles you hold.

Nothing is created, so there is nothing to clean up.

## Exam tips

- The Foundry SDK uses the **project endpoint**, and the project endpoint accepts **Entra ID only**.
- Keys work on the **OpenAI v1** endpoint and **Foundry Tools** endpoints.
- `DefaultAzureCredential` is the usual way to use Entra ID from Python.
- Store secrets in **Azure Key Vault** and read them with a **managed identity**; never hard-code them.
- 401 or 403 on a project usually means a sign-in or role problem: check the **Foundry User** role.

## Key terms

- **Endpoint:** the base URL an app sends requests to.
- **API key:** a shared secret that grants access to whoever holds it.
- **Microsoft Entra ID:** Azure's identity service, which issues tokens.
- **Managed identity:** an identity Azure gives an app, with no password to store.
- **Foundry User:** the role that lets an identity use a Foundry project.
