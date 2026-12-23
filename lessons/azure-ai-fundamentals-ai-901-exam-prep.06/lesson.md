# Inside a generative model: transformers, attention, multimodal and reasoning models

Ask a chat model "The bank by the river was flooded. Was the money safe?" and it usually understands that this "bank" is the side of a river, not a place that keeps money. Nobody wrote a rule for that. The model worked it out from the other words around it. This lesson opens the box: how a generative model is built, how it is trained, and what is different about multimodal and reasoning models.

## The transformer in plain words

Almost every modern generative AI model is a **transformer**. You give it text, and it works in three broad steps.

1. **Tokens.** The text is cut into tokens: whole words, parts of words or punctuation.
2. **Embeddings.** Each token becomes an **embedding**, a long list of numbers that captures its meaning. Tokens with similar meanings get similar numbers. The model also records each token's position.
3. **Attention layers.** The embeddings pass through many stacked layers. In each layer, **attention** lets every token look at the other tokens in the context and decide how much each one matters to it. In the example above, "bank" pays strong attention to "river", so its meaning shifts toward "riverbank".

After the last layer, the model scores every possible next token and picks one. It adds that token to the text and repeats. That is next-token prediction, one token at a time, with attention doing the hard work of understanding context.

## How a model is trained

A model learns in stages.

| Stage | What happens | What it gives you |
|---|---|---|
| Pre-training | The model predicts the next token across a very large dataset of text (and, for multimodal models, images and audio) | General knowledge of language and facts up to a cut-off date |
| Fine-tuning | Further training on curated examples of good instructions and answers | A model that follows instructions and holds a conversation |
| Human feedback | People rate answers, and the model is tuned toward the preferred ones | Answers that are more helpful and safer |

Pre-training is the expensive part, so most teams use a model someone else trained.

## Large and small language models

A **large language model (LLM)** has a very large number of parameters (the numbers learned during training). It handles broad, open-ended tasks well. A **small language model (SLM)** has far fewer parameters.

- **Large models**: better at complex reasoning and wide general knowledge; slower and more expensive per token.
- **Small models**: faster and cheaper; good for narrow, well-defined tasks; some can run on a phone or a laptop.

Bigger is not always better. A small model that is good enough for your task saves money on every call.

## Multimodal models

A **multimodal** model works with more than one kind of data, called a **modality**.

- **Images in (vision)**: you send a photo and ask a question about it. Many chat models, such as gpt-5.4-mini, accept text and images.
- **Audio in and out**: realtime and audio models hear speech and answer with speech.
- **Images out**: image generation models create a new picture from a text prompt.

Inside, the idea is the same: images and audio are also turned into embeddings, so the attention layers can relate a word in your question to a part of the picture.

## Reasoning models

A **reasoning model** thinks before it answers. It produces hidden **reasoning tokens**, where it breaks the problem into steps and checks its work, and then writes the visible answer.

- **Better at**: multi-step problems such as maths, planning, code and tricky logic.
- **The cost**: slower answers, and the reasoning tokens are billed as output tokens even though you don't see them.
- **The control**: you choose a reasoning effort (for example low, medium or high) to trade depth for speed and cost.

For a quick, simple reply, a non-reasoning model or a low reasoning effort is often enough.

## The model doesn't learn from you

After training, the model's parameters are **fixed**. It does not learn from your prompts or remember yesterday's chat. Its knowledge stops at its training cut-off. To give it fresh or private facts, you use:

- **Grounding**: put the facts into the prompt, for example with retrieval-augmented generation (RAG).
- **Tools**: let the model call web search, a database or an API while it answers.

## Worked example

A support team compares three requests.

1. "Rewrite this reply in a friendlier tone." A small, fast text model is enough.
2. "Here is a photo of the damaged parcel. Describe the damage." This needs a multimodal model that accepts images.
3. "Work out which of these five refund rules applies and explain the steps." A reasoning model at medium effort does better, at a higher cost per answer.

None of them can know today's order status on their own. The app has to look that up and put it in the prompt.

## Try it

1. Open any chat model you have access to and ask: "The bank by the river was flooded. Was the money safe?" Read how it treats the word "bank".
2. Ask: "What is today's date?" Notice whether it says it doesn't know, or guesses from its training data.
3. If you have a model that accepts images, upload a photo and ask what is in it.
4. Clean up: nothing was created. Delete the chats if your tool keeps a history.

## Exam tips

- "Weighs how each word relates to the other words in the context" describes **attention**.
- A model that takes images or audio as well as text is **multimodal**.
- "Multi-step problems, slower, billed for thinking tokens" describes a **reasoning model**.
- Models don't learn from your prompts. Fresh facts come from **grounding** or **tools**, not from chatting.

## Key terms

- **Transformer**: the model architecture behind modern generative AI, built from stacked attention layers.
- **Embedding**: a list of numbers that represents the meaning of a token, image patch or sound.
- **Attention**: the mechanism that lets each token weigh how much the other tokens matter to it.
- **Pre-training**: the first, very large training run on broad data.
- **Small language model (SLM)**: a model with fewer parameters, faster and cheaper for narrow tasks.
- **Multimodal model**: a model that works with more than one type of data, such as text, images and audio.
- **Reasoning tokens**: hidden tokens a reasoning model generates while it works out an answer.
