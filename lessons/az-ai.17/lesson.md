# LLMs, small language models, reasoning, code and multimodal models: picking the right size

A support desk gets fifty thousand short tickets a day. Each one needs a category: billing, delivery or product fault. You could send every ticket to the largest model in the catalog, and it would do the job well. It would also be slower and cost many times more than it needs to. Picking a model is mostly about picking the right size and the right kind for the task, the cost and the latency you can accept.

## The size ladder

Think of language models as a ladder:

| Rung | Examples | Strengths | Trade-off |
|---|---|---|---|
| **Nano and mini** | mini and nano variants, Microsoft's **Phi** family | Fast, cheap, can run on a device or at the edge | Weaker at broad, open-ended reasoning |
| **Large language models (LLMs)** | the GPT-5 family | Broad knowledge, strong writing and reasoning | Slower and dearer per token |

A **small language model (SLM)** is a model with far fewer parameters than an LLM. It suits narrow, high-volume, low-latency tasks such as classification, extraction or short replies, at a fraction of the cost. Some small models are small enough to run on a phone or an edge device, which matters when data can't leave the device or there is no reliable network.

A **large language model** is the general-purpose choice for open-ended writing, broad knowledge and harder reasoning. As you move up the ladder, cost and latency go up with quality.

## Reasoning models

A **reasoning model** spends extra **reasoning tokens** thinking before it answers. That makes it better at multi-step problems, such as planning a sequence of actions or working through a tricky calculation, but it is slower and dearer, because you pay for the thinking too.

You control a reasoning model with **reasoning effort** (for example low, medium or high), not with `temperature` or `top_p`, which reasoning models don't accept. Low effort suits simple tasks; high effort suits hard ones.

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
client = project.get_openai_client()

response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    reasoning={"effort": "low"},
    input="Classify this ticket as billing, delivery or product fault: 'My parcel never arrived.'",
)
print(response.output_text)
```

## Code, multimodal and embedding models

- **Code models** and coding-tuned variants are trained for code generation, code review and explaining code.
- **Multimodal models** accept more than text in one request: text with images, and in some models audio. Use them when a question depends on a photo, a screenshot or a recording.
- **Embedding models** such as `text-embedding-3-small` and `text-embedding-3-large` turn text into **vectors**, lists of numbers that capture meaning. They power vector search and RAG retrieval. They **never write answers**; a chat model does that.

## When a Foundry Tool beats a model

Sometimes you don't want a model to improvise at all. **Foundry Tools** are purpose-built services that return a predictable, structured result:

- **Azure Language**: detect and redact personal data (PII), recognise entities, detect language.
- **Azure Translator**: translate text and documents.
- **Azure Speech**: speech to text and text to speech.
- **Azure Content Understanding**: extract text, layout and fields from documents, images, audio and video.
- **Azure AI Content Safety**: detect harmful content.

If the requirement says "deterministic", "consistent" or "purpose-built", such as redacting PII the same way every time, a Foundry Tool is usually the answer.

## Decide with evidence

1. Read the **model card**: tasks, inputs, context window, deployment types and limits.
2. Compare candidates on the **model leaderboard** and published benchmarks in the Foundry catalog.
3. Run **your own test set**: twenty to fifty real prompts from your workload, scored for quality, latency and tokens.
4. **Start small** and move up the ladder only when quality needs it.

## A worked example

The support desk has four workloads:

| Workload | Choice | Why |
|---|---|---|
| Classify 50,000 short tickets a day | Small model or mini model | Narrow, high volume, lowest cost at scale |
| Plan a multi-step refund across three systems | Reasoning model, medium effort | Complex multi-step planning |
| Read a customer's photo of a damaged item and the complaint | Multimodal model | Image and text in one call |
| Remove phone numbers and emails before storage | Azure Language PII redaction | Deterministic, purpose-built |

The team tests the small model first on one hundred labelled tickets. It is accurate enough, so they never move up a rung for that task.

## Try it

1. In the Microsoft Foundry portal, open the model catalog.
2. Open the model card for a mini model and for a larger model in the same family, and compare context window, inputs and deployment types.
3. Open the model leaderboard and compare the two on quality, cost and throughput.
4. If you have both deployed, send the same three prompts to each in the playground and note latency and tokens.
5. Delete any deployment you created only for this comparison.

## Exam tips

- "On a device", "at the edge" or "lowest cost at scale" points to a **small language model**.
- "Complex multi-step planning" points to a **reasoning model**; tune it with **reasoning effort**, not temperature.
- "Image and text in one call" points to a **multimodal model**.
- "Redact personal data deterministically" points to a **Foundry Tool** (Azure Language), not a chat model.
- An embedding model never generates answers; it only produces vectors for search.

## Key terms

- **Small language model (SLM)**: a compact model for narrow, fast, cheap tasks.
- **Reasoning effort**: the setting that controls how much a reasoning model thinks before answering.
- **Multimodal model**: a model that accepts several input types, such as text and images, in one request.
- **Embedding**: a vector that represents the meaning of text.
- **Model leaderboard**: the Foundry catalog view that compares models on quality, cost and other measures.
