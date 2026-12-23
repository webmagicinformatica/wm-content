# Deploying and consuming LLMs, small, code and multimodal models in Python

The bike shop's team has four jobs for models. A large model answers detailed customer questions. A small, cheap model sorts incoming emails. A code-focused model reviews pull requests for the shop's website. And a multimodal model reads photos of damaged bikes. You might expect four different SDKs. In Microsoft Foundry you write the code once, with the **Responses API**, and change only the deployment name.

## One client for many models

Every model you deploy in a Foundry resource gets a **deployment name**. Your code passes that name as `model`. There are two common ways to get a client:

- **The Foundry SDK**: `AIProjectClient(endpoint=..., credential=DefaultAzureCredential())`, then `project.get_openai_client()`. This returns an OpenAI client already pointed at your project and signed in with Microsoft Entra ID.
- **The OpenAI SDK on the v1 endpoint**: `OpenAI(base_url="https://<resource>.openai.azure.com/openai/v1/", api_key=token_provider)`, where the token provider comes from `get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")`.

Both give you the same `responses.create` call. There is no monthly `api-version` to manage on the v1 endpoint.

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
client = project.get_openai_client()

for deployment in ["gpt-5.4-mini", "my-small-model", "my-code-model"]:
    response = client.responses.create(model=deployment, input="Summarise our returns policy in one sentence.")
    print(deployment, "->", response.output_text)
```

The deployment names other than `gpt-5.4-mini` are examples: use the names you chose when you deployed.

## Which models you can deploy

The Foundry model catalog has two broad groups:

- **Models sold directly by Azure**: Azure OpenAI models such as the GPT family, and Microsoft models such as the MAI and Phi families. Microsoft hosts them and supports them under your Azure agreement.
- **Models from partners and the community**: for example models from Meta, Mistral, DeepSeek, xAI or Anthropic.

Most are deployed into the same Foundry resource, often as **Global Standard** (pay per token), and some partner models use a **serverless API** deployment. Each model card says which deployment types, regions and APIs it supports. Many models work with the Responses API, but some partner models have their own API or support fewer parameters, so check the model card before you assume a parameter works.

## Text, images and files in one request

A multimodal model accepts more than text. Instead of a plain string, you send `input` as a list of messages whose `content` mixes parts:

- `input_text` for the question;
- `input_image` with an `image_url` that is either a public URL or a `data:` URL with base64 data;
- `input_file` for a document such as a PDF, as base64 data or an uploaded file id.

```python
import base64
img = base64.b64encode(open("damaged-wheel.jpg", "rb").read()).decode()
response = client.responses.create(
    model="gpt-5.4-mini",
    input=[{"role": "user", "content": [
        {"type": "input_text", "text": "What part of this bike is damaged?"},
        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{img}"},
    ]}],
)
print(response.output_text)
```

## Code models and reasoning effort

For code generation and review, pick a code-capable model from the catalog and send the code as text with clear instructions ("review this function for bugs; reply as a numbered list"). Reasoning models such as `gpt-5.4-mini` accept `reasoning={"effort": "low"}`. Low effort gives quicker, cheaper answers for simple completions, while medium or high spends more reasoning tokens on hard problems. Reasoning models don't accept `temperature` or `top_p`.

## Streaming for chat interfaces

A chat window feels slow if it waits for the whole answer. Pass `stream=True` and read events as they arrive:

```python
stream = client.responses.create(model="gpt-5.4-mini", input="Explain how to fix a slipping chain.", stream=True)
for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print("\n", event.response.usage)
```

The `usage` object reports input, output and total tokens. Log it: tokens are what you pay for and what quota limits.

## Errors to handle

| Status | Usual cause | What to do |
|---|---|---|
| **400** Bad request | A parameter the model doesn't support, for example `temperature` on a reasoning model | Remove the parameter; check the model card |
| **404** Not found | A wrong deployment name, or the wrong endpoint | Compare `model` with the deployment list |
| **429** Too many requests | Rate limit (tokens or requests per minute) reached | Wait for the `retry-after` time and retry with backoff |

The OpenAI SDK raises `BadRequestError`, `NotFoundError` and `RateLimitError` for these, and retries some errors, including 429, a few times by default.

## Try it

1. In Azure Cloud Shell, activate your environment: `source ~/ai103/bin/activate`, with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` set.
2. Run the loop above with only your `gpt-5.4-mini` deployment, then add `reasoning={"effort": "low"}` and compare the usage numbers.
3. Change the deployment name to `does-not-exist` and read the 404 error.
4. Add `temperature=0.2` and read the 400 error for a reasoning model.
5. Run the streaming example and watch the text arrive in pieces.
6. Nothing new was created, so there is nothing to clean up.

## Exam tips

- "Switch models without changing code" points to the same `responses.create` call with a different **deployment name**.
- An image in a request is an **`input_image`** part, with a URL or base64 data.
- A 400 error after adding `temperature` usually means a **reasoning model**.
- A 404 means a wrong **deployment name** or endpoint; a 429 means a **rate limit**: retry after the wait.
- "Show text as it is generated" points to **`stream=True`**.

## Key terms

- **Deployment name**: the name you give a deployed model; your code passes it as `model`.
- **Multimodal model**: a model that accepts more than one kind of input, such as text and images.
- **Reasoning effort**: how much internal reasoning a reasoning model does before answering.
- **Streaming**: receiving a response in small pieces as it is generated.
- **Usage**: the token counts returned with each response.
