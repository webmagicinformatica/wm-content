# Choosing a model in the Foundry catalog: capabilities, modality and model cards

You open the model catalog in Microsoft Foundry and see thousands of models from Microsoft, OpenAI, Anthropic, Meta and many others. Your task is simple: a product team wants an app that turns a sketch into a finished picture, and a search box that finds documents by meaning. Which models do you even look at? The catalog has the tools to narrow it down in a couple of minutes, if you start from the task.

## Start from the task, not the model

Before you open the catalog, write down what the model must take in and what it must give back. That is its **modality**: text, images, audio or video.

| Task | Kind of model to look for |
|---|---|
| Chat, writing, multi-step reasoning | A chat model, possibly a reasoning model |
| Understand photos, charts or scans | A multimodal chat model that accepts images |
| Create a picture from a prompt | An image generation (text to image) model |
| Create a short video clip | A video generation model |
| Search or compare by meaning | An embeddings model |
| Listen and speak in real time | A realtime or audio model |

## The catalog and its filters

In the Foundry portal (ai.azure.com) the catalog is under **Discover** (labelled **Catalog** in some views), on the **Models** tab. You also reach it from **Build** > **Models** when you deploy a base model. Portal labels change from time to time, so look for these filters by meaning:

- **Collections**: models **sold directly by Azure** (hosted by Microsoft under Microsoft's product terms, with enterprise support) or models **from partners and the community**.
- **Inference tasks**: the job the model does, such as chat completion, text to image or embeddings. This is usually the fastest filter.
- **Capabilities**: features such as reasoning, tool calling or image input.
- **Provider**: who made the model, for example Microsoft, OpenAI, Anthropic, Meta or Black Forest Labs.

## Model families by example

Names change often, but the families are a good map. At the time of writing, the catalog includes:

- **GPT chat models** such as gpt-5.4-mini: a reasoning model that accepts text and images and supports tools.
- **gpt-image models** (for example gpt-image-1-mini): create and edit images from a prompt.
- **sora-2**: generates short videos from a prompt; it is in preview.
- **text-embedding-3-small**: turns text into embeddings for search and RAG.
- **gpt-realtime and gpt-audio**: take audio in and give audio out, for voice apps.
- **Microsoft's MAI models**: for example MAI-Image models for image generation.

Always check the catalog for the current names. New versions arrive often, and older ones retire on published dates.

## Reading a model card

Select a model to open its **model card**. It is the model's fact sheet. Look for:

- **Description**: what the model is for and its strengths.
- **Context window**: how many tokens it can take in and give out in one call.
- **Inputs and outputs**: for example text and image in, text out.
- **Regions and deployment types**: where you can deploy it and how it is billed.
- **Benchmarks**: scores on public tests, useful for a first comparison.
- **Pricing and license**: what each token or image costs, and the terms of use.

## Compare before you choose

Public scores are a start, not the decision. The catalog includes **leaderboards** that rank models on quality, cost and speed. Then deploy two or three candidates and try them side by side in the playground with your own prompts. Pick the cheapest model that does your task well enough.

## Worked example

The product team's two needs:

1. **Sketch to picture.** Set **Inference tasks** to **Text to image**. The list shrinks to image models such as gpt-image-1-mini and MAI-Image models. Open a card and check that it supports image editing, that it can be deployed in your region, and its price per image.
2. **Search by meaning.** Set **Inference tasks** to **Embeddings**. text-embedding-3-small appears. Its card shows text in and a vector out, which is exactly what a search index needs.

Neither job needs a large reasoning model. Starting from the task saved the team from deploying the wrong thing.

## Try it

1. Sign in to the Foundry portal at ai.azure.com and open the model catalog.
2. Set **Inference tasks** to **Text to image** and note two model names.
3. Clear it, set it to **Embeddings** and note one model name.
4. Open the card of a chat model and write down its context window, its inputs and its deployment types.
5. Clean up: nothing was deployed, so there is nothing to delete.

## Exam tips

- "Create images from a text description" points to an image generation (text to image) model, not a chat model.
- "Find documents with a similar meaning" points to an embeddings model.
- The **inference task** filter narrows the catalog by job; the **model card** tells you context window, inputs, regions, deployment types and pricing.
- "Sold directly by Azure" means hosted by Microsoft under Microsoft's terms; partner and community models come from their providers.

## Key terms

- **Model catalog**: the list of models you can find, compare and deploy in Microsoft Foundry.
- **Modality**: the type of data a model handles: text, images, audio or video.
- **Inference task**: the job a model performs, such as chat completion, text to image or embeddings.
- **Model card**: a model's fact sheet with its description, context window, inputs, outputs, regions, deployment types, benchmarks, pricing and license.
- **Leaderboard**: a ranking of models by measures such as quality, cost and speed.
