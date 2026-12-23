# Generative model or Azure Language: choosing a text analysis approach

You have two tools on the same Foundry resource. A deployed model such as `gpt-5.4-mini` will happily summarise a review, pull out the product names and tell you the mood, all from one prompt. Azure Language in Foundry Tools will detect the language and redact personal data with a confidence score for each result. Both can "analyse text". So which do you use for a given job? The answer depends on whether you need **flexibility** or **consistency**.

## A generative model: flexible

With a model, the task is the prompt. You can ask it to:

- summarise a review in one friendly paragraph;
- extract the product, the problem and the order number;
- classify an email as complaint, question or praise;
- judge sentiment and explain why;
- do a brand-new task tomorrow, with no training, by changing the prompt.

The catch is that a model's output is **probabilistic**. Ask the same question twice and the wording can change; the format can drift (a list one time, a paragraph the next), and it can occasionally invent a detail. You can ask for a fixed format such as JSON, and use structured outputs where the model supports them, but your code must still **check and parse** what comes back.

## Azure Language: consistent

Azure Language is built for specific tasks and returns **structured, deterministic values**:

- a language name, an ISO code such as `de` and a confidence score;
- entities with a category and a confidence score;
- **redacted text** with every detected name, phone number and address masked.

The same input gives the same shape of output every time, so your code can read `confidence_score` or `redacted_text` without guessing. That makes it the natural choice for **compliance tasks** such as PII redaction, and for pipelines that run unattended on thousands of texts.

## Side by side

| | Generative model | Azure Language |
|---|---|---|
| **Flexibility** | any task you can describe in a prompt | the capabilities it offers |
| **Consistency** | wording and format can vary | same structure every time |
| **Output** | text (or JSON you ask for) that you must check | structured values and confidence scores |
| **Best fit** | summaries, replies, classification in your own categories, new tasks | language detection, entity recognition, PII redaction |
| **Pricing model** | per token (input and output) | per text record analysed |

For prices, check the current pricing pages: costs depend on the model, the volume and the region.

Remember that some Azure Language features (sentiment, key phrases, summarisation) are now **legacy**, which is one more reason new apps often do those jobs with a model.

## Use both: a common pattern

Many real solutions combine them, each doing what it's best at:

1. **Azure Language detects the language** of an incoming support email.
2. **Azure Language redacts PII**, so names and phone numbers never reach storage or the model.
3. **A model summarises** the redacted email and drafts a friendly reply.
4. A person reviews the draft before it's sent.

This also reduces privacy risk: the model only sees redacted text.

## A worked example

A travel company receives reviews in many languages. It wants (a) the language of each review stored with a confidence score, (b) phone numbers removed before storage, and (c) a two-sentence summary for managers, in a warm tone.

| Requirement | Approach | Why |
|---|---|---|
| Language with a confidence score | Azure Language | a consistent code and score |
| Remove phone numbers before storing | Azure Language | deterministic redaction for compliance |
| Warm two-sentence summary | generative model | flexible tone and length from a prompt |

## Exam clue words

- "consistent confidence score", "same format every time", "redact before storing", "detect the language" point to **Azure Language**.
- "summarise in a friendly tone", "draft a reply", "classify into our own categories without training", "explain" point to a **generative model**.

## Try it

1. In the model playground, ask your deployment to give the sentiment of a short review three times. Note how the wording changes.
2. In **Build** > **Services** > **Language**, run **Language detection** on the same review three times. Note that the result is identical.
3. Write down which approach you'd use to store a language code in a database, and which to write a reply to the customer.
4. Clean up: nothing to delete; both run on your existing Foundry resource and deployment.

## Exam tips

- Need **consistent, structured values** (language code, confidence score, redacted text)? Choose **Azure Language**.
- Need **flexible** output (a summary in a given tone, a reply, a new task)? Choose a **generative model**.
- PII redaction before storage is a **compliance** task: Azure Language.
- A common design uses **both**: Azure Language for detection and redaction, then a model for summaries and replies.

## Key terms

- **Probabilistic output**: output that can vary between runs with the same input.
- **Deterministic output**: the same structure and values for the same input.
- **Structured output**: data in fixed fields, such as JSON with named keys.
- **Text record**: one unit of text sent to Azure Language for analysis.
