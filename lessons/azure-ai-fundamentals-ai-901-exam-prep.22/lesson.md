# Domain 1 review: AI concepts, workloads and responsible AI

A question describes a loan app that turns down more applicants from one neighbourhood, and asks which principle is at risk. Another describes a reasoning model whose temperature setting is rejected. A third asks which kind of AI pulls totals from receipts. Domain 1 of AI-901, "Identify AI concepts and capabilities", is full of short scenarios like these, and each one turns on a clue word. This review puts the clues and their answers side by side, so you can recall them quickly. Check the exam page for the current weighting and details.

## Responsible AI: six principles, one clue each

| Principle | Clue words in a question | Typical control |
|---|---|---|
| **Fairness** | "worse for one group", "biased outcomes" | representative data, results measured per group |
| **Reliability and safety** | "fails in unexpected conditions", "behaves dangerously" | edge-case testing, monitoring, human fallback |
| **Privacy and security** | "exposes personal data", "unauthorised access" | PII redaction, access control |
| **Inclusiveness** | "can't be used by people who are deaf or blind", "doesn't support other languages" | captions, accessible design, more languages |
| **Transparency** | "explain why", "users should know it's AI", "publish limitations" | transparency notes, clear disclosure |
| **Accountability** | "who is responsible", "oversight", "governance", "audit" | named owners, review boards |

## The three most common traps

- **Transparency or accountability?** Transparency is about **understanding**: people can see that AI is used, how it works and where it falls short. Accountability is about **responsibility**: named people answer for the system and can overrule it. "Publish how the model decides" is transparency; "a review board signs off each release" is accountability.
- **Fairness or inclusiveness?** Fairness is about **outcomes**: the system treats groups equally. Inclusiveness is about **access**: everyone can use it. "Approves fewer loans for women with the same income" is fairness; "the voice app doesn't work for people with speech impairments" is inclusiveness.
- **Temperature on a reasoning model.** Reasoning models such as gpt-5.4-mini don't accept **temperature** or **top_p**. You tune them with **reasoning effort** instead.

## How generative models work

- Text is cut into **tokens**, and each token becomes an **embedding**, a list of numbers for its meaning.
- **Attention** lets each token weigh how much every other token in the context matters to it; this is the heart of the **transformer**.
- The model predicts the **next token**, adds it, and repeats.
- A **multimodal** model takes images or audio as well as text.
- A **reasoning model** produces hidden reasoning tokens before it answers: better at multi-step problems, slower, and the reasoning tokens are billed.
- A **hallucination** is a fluent but wrong answer. **Grounding** (answering from supplied data) and tools reduce it. Models don't learn from your prompts.

## Choosing a model and a deployment

Choose a model by **capability**: chat, reasoning, multimodal input, **image generation** (text to image) or **embeddings** (finding similar meaning). The catalog's **inference task** filter narrows the list, and the **model card** gives the context window, inputs, regions, deployment types and pricing.

| Need | Deployment type |
|---|---|
| Getting started, lowest price, newest models | **Global Standard** |
| Data must stay in a region such as the EU | **Data Zone Standard** (or a regional type) |
| Guaranteed throughput, predictable latency | **Provisioned** |
| Large volume, not urgent, lowest cost | **Batch** |

Parameters: **instructions** (the system prompt) apply to every turn; **max output tokens** caps length and cost; **temperature** and **top_p** control variety on non-reasoning models; **reasoning effort** controls thinking on reasoning models. A **429** error means the tokens-per-minute limit was reached.

## Six workloads and their clue words

| Workload | Clue in the scenario |
|---|---|
| **Generative AI** | *create*, draft, write, rewrite, generate an image |
| **Agentic AI** | *act*, book, order, use tools, several steps |
| **Text analysis** | sentiment, key phrases, entities, language, PII in text you have |
| **Speech** | transcribe, captions, read aloud, voice |
| **Computer vision** | describe a photo, detect objects, read a sign |
| **Information extraction** | *fields* from receipts, forms, calls or videos |

## Techniques inside the workloads

- **Text analysis**: **key phrase extraction** (main talking points), **entity detection** (people, places, dates, organisations), **sentiment analysis** (positive, negative, neutral or mixed; opinion mining ties it to an aspect), **summarisation** (extractive copies sentences, abstractive writes new ones).
- **Speech**: **recognition** is speech to text (acoustic model, then language model); **synthesis** is text to speech, shaped by **SSML**. Live captions need real-time recognition; many recordings, batch transcription.
- **Vision**: image classification, **object detection** (bounding boxes), **OCR**, captions; **Face** is limited access. **Image generation** creates new images from a prompt.
- **Information extraction**: OCR, layout, and **field extraction** to a schema; audio is transcribed then summarised; video is split into segments.

## A worked example

"A clinic's chatbot gives confident but wrong dosage answers, and patients can't tell it's a bot." Two principles are in play: **reliability and safety** (wrong, risky answers; fix with grounding, testing and guardrails) and **transparency** (people should know they're talking to AI). The workload is **generative AI**. If the question asked who must sign off changes, the answer would be **accountability**.

## Try it

1. Cover the right-hand column of each table and say the answer from the clue.
2. For each of the three traps, write your own one-line example of each side.
3. Pick five scenarios from your notes and name the workload before reading the answer.
4. Nothing to clean up.

## Exam tips

- Transparency = **understand**; accountability = **answer for**. Fairness = **outcomes**; inclusiveness = **access**.
- Reasoning models take **reasoning effort**, not temperature or top_p.
- "Data must stay in the EU" points to **Data Zone**; "guaranteed throughput" to **Provisioned**; "not urgent, lowest cost" to **Batch**.
- *Create* means generative, *act* means agentic, *fields* means information extraction.
- Speech **recognition** is speech to text; **synthesis** is text to speech.

## Key terms

- **Clue word**: the word in a scenario that points to the answer.
- **Hallucination**: a fluent answer that is wrong or made up.
- **Grounding**: making a model answer from data you supply.
- **Reasoning effort**: the setting that controls how much a reasoning model thinks.
