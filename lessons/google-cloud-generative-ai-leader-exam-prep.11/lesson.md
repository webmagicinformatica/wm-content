# Choosing a foundation model for a business use case

A telecom company wants an AI assistant to answer customer questions about bills and plans in its website chat. One manager says, "Use the biggest, best model." Another says, "Use the cheapest." Both are guessing. A better approach is to score candidate models against a short list of criteria that the use case actually cares about.

The exam guide lists the criteria: **modality, context window, security, availability and reliability, cost, performance, and fine-tuning and customisation**.

## 1. Modality

**Modality** means the types of input and output the use case needs: text only, images, audio or video. A chat assistant that only reads and writes text needs less than one that must also read photos of a bill. Start here, because it removes models that can't do the job at all.

## 2. Context window

The **context window** is how much text (and other content) the model can consider at once, measured in **tokens** (small pieces of words). A large window lets the model read a long contract or a whole manual in one request. But sending more content in each request costs more and can take longer, so a large window is only worth using when the task needs it.

## 3. Security and privacy

Ask where the data is processed, whether your prompts and data are used to train the provider's models, which region the data stays in (**data residency**), and who can access the model and its logs. Regulated industries often decide on this criterion first. For example, a bank may need customer data to stay inside its own country.

## 4. Availability and reliability

Check **uptime commitments** (service level agreements), which **regions** offer the model, the **quotas** (limits on how many requests you can send), and your **fallback** if the model is busy or unavailable. A customer-facing chat needs a plan for busy times: a quota that is too low means customers wait, or get no answer at all.

## 5. Cost

Gen AI models are usually priced per **token**, for both input and output. A smaller model can be much cheaper per request. At high volume, that difference adds up fast. Check the current pricing page rather than relying on old figures.

## 6. Performance

**Performance** covers quality (how good the answers are) and **latency** (how fast they arrive). A customer waiting in a chat window cares about speed. A team writing a long strategy report cares more about quality. A smaller model is often good enough for simple, frequent tasks.

## 7. Fine-tuning and customisation

Can the model be **tuned** on your examples or **grounded** in your own data? Can you control it fully? Managed models such as Gemini can be grounded and, in many cases, tuned. **Open models** like **Gemma** give full control, because you run them yourself, but your team must look after them.

## A worked example: the scorecard

The telecom team scores three candidates for its billing chat assistant: a large Gemini model, a fast Gemini model and Gemma. Scores are illustrative, from low to high.

| Criterion | Large Gemini | Fast Gemini | Gemma (self-run) |
|---|---|---|---|
| Modality (text, bill photos) | High | High | Medium |
| Context window | High | High | Lower |
| Security and privacy | High | High | High, team-managed |
| Availability and reliability | High | High | Depends on team |
| Cost per request | Higher | Low | Infrastructure cost |
| Performance (speed) | Slower | Fast | Depends on hardware |
| Customisation | Grounding, tuning | Grounding, tuning | Full control |

The team picks the **fast Gemini model**, grounded in its own billing policies. It is fast enough for live chat, cheap enough for millions of questions, and good enough for routine billing questions. For rare, complex complaints, the assistant hands the question to a larger model or to a person.

Bigger isn't wrong; it is worth paying for only where the task needs it. The point: the "best" model is the one that fits the use case, not the biggest one.

## Practical tips

- Start with the criteria that rule models out (modality, security), then compare the rest.
- Test two or three candidates on real examples from your business, not on general benchmarks alone.
- Plan to re-check: new models and versions arrive often. Check Model Garden for what is current.

## Try it

1. Pick a use case at your organisation, such as summarising meeting notes or answering HR questions.
2. Write the seven criteria down the left of a page.
3. For each one, write what your use case needs (for example "text only", "fast replies", "data stays in Europe").
4. Circle the two criteria that matter most. Those decide your shortlist.

## Exam tips

- Learn the criteria: modality, context window, security, availability and reliability, cost, performance, customisation.
- Bigger context windows handle long documents but cost more per request.
- A smaller, faster model is often good enough and much cheaper for high-volume, simple tasks.
- Choose **Gemma** (an open model) when the scenario needs full control or self-hosting.
- The right answer fits the business need; "the largest model" is rarely it on its own.

## Key terms

- **Modality**: the type of data a model takes in or produces.
- **Context window**: how much content a model can consider at once.
- **Token**: a small piece of text that models process and price by.
- **Latency**: how long a response takes to arrive.
- **Data residency**: where data is stored and processed.
