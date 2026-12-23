# The Bedrock model catalog: providers, model cards and model lifecycle

Your team designs a feature around a model, writes the code, and only then discovers that the model doesn't support the Bedrock feature you planned to use. Or an email arrives saying the model you shipped six months ago is now Legacy. Both problems have the same cure: read the model card before you design, and plan for models to change.

## The model catalog

The Bedrock model catalog lists more than 100 models. Amazon offers its own: the Amazon Nova family, the open-weight Amazon Ergo-1.0, and Titan embeddings. Alongside them are models from Anthropic, OpenAI, Meta, Mistral AI, DeepSeek, Qwen, Cohere and other providers.

You can filter the catalog by:

- **Provider**, for example Amazon or Anthropic.
- **Modality**, such as text, image, video or embeddings.
- **Capability**, such as tool use, reasoning or a feature like batch inference.

The line-up changes often, so treat the catalog as the source of truth and check it whenever you start a new project. Don't rely on a list in a blog post.

## What a model card tells you

Each model has a card. Before you design around a model, read these sections:

| Section | Why it matters |
|---|---|
| Input and output modalities | Can it read images or documents, or only text? |
| Context window and max output tokens | How much you can send and how long the answer can be. |
| APIs and endpoints | Whether it supports Converse, InvokeModel, the OpenAI-compatible APIs and which endpoint. |
| Supported Bedrock features | For example Knowledge Bases, Guardrails, prompt caching, batch inference, evaluations. |
| Service tiers | Which tiers (such as Standard, Priority or Flex) are offered for it. |
| Model IDs and Regions | The plain model ID, the inference profile IDs and the Regions where each works. |

## Feature support differs by model

Never assume every model supports every Bedrock feature. A good example is Amazon Nova 2 Lite. Its card lists optional reasoning and a context window of 1 million tokens, which makes it strong for code and agents. But the same card does not list Knowledge Bases generation, Prompt Management or evaluations as supported. That is why the labs use Nova 2 Lite for Converse, tool use and agents, and Nova Lite for knowledge-base answers, Prompt Management and evaluations.

Five minutes with the card saves days of rework.

## The Amazon Nova models in the labs

- **Amazon Nova Micro** (`amazon.nova-micro-v1:0`): text only, the fastest and cheapest of the three.
- **Amazon Nova Lite** (`amazon.nova-lite-v1:0`): multimodal, so it reads images and documents too.
- **Amazon Nova 2 Lite** (`us.amazon.nova-2-lite-v1:0` in `us-east-1`): multimodal, with optional reasoning.
- For embeddings: **Titan Text Embeddings V2** or **Nova Multimodal Embeddings**.

## Model lifecycle

Models don't live forever. Bedrock moves each model through three states:

1. **Active**: fully supported; use it.
2. **Legacy**: AWS has announced an end-of-life date. There is a notice period, usually six months and for some newer models 45 days, during which the model still works but you should plan to move. The model card shows which period applies. Once a model is Legacy, new customers can't start using it, and an account that stops calling it may lose access after 15 days of inactivity.
3. **End of life**: the model is no longer available, and calls to it fail.

To make a change painless:

- **Keep model IDs in configuration**, such as an environment variable or a parameter, never hard-coded in many places.
- **Watch lifecycle notices** in the documentation and in emails from AWS.
- **Test the replacement early** with your own test set, then switch the configuration and rerun your tests.

```python
import os
import boto3

MODEL_ID = os.environ.get("MODEL_ID", "amazon.nova-micro-v1:0")
client = boto3.client("bedrock-runtime", region_name="us-east-1")
```

When the model reaches Legacy, you change one value, not your code.

## Serverless models versus Bedrock Marketplace

Most catalog models are **serverless**: you call them and pay per token, with nothing to deploy. **Bedrock Marketplace** models are different. They run on endpoints that you deploy, and you pay by instance hour while the endpoint exists, even when nobody calls it. Delete a Marketplace endpoint when you are done.

## Try it

1. In the Bedrock console in `us-east-1`, open the model catalog.
2. Filter by provider Amazon and open the card for Nova 2 Lite.
3. Note its model ID, its inference profile IDs and whether it lists Knowledge Bases as supported.
4. Open the card for Nova Lite and compare the same three facts.

You only read cards, so there is nothing to clean up.

## Common mistakes

- Designing around a feature without checking that the model's card lists it.
- Hard-coding a model ID in many files, so a Legacy notice turns into a big change.
- Calling a model by its plain ID when the card says it is only offered through an inference profile in your Region.
- Forgetting that a Marketplace endpoint keeps billing by the hour until you delete it.

## Key terms

- **Model catalog**: the console list of every model offered in Bedrock, with filters.
- **Model card**: the page that lists a model's modalities, limits, APIs, features, tiers, IDs and Regions.
- **Legacy**: a lifecycle state with an announced end-of-life date.
- **Serverless model**: a model you call per token with nothing to deploy.
- **Bedrock Marketplace**: models you deploy on your own endpoints and pay for by instance hour.
