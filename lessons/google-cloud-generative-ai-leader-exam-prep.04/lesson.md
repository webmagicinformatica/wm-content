# Foundation models, LLMs, multimodal and diffusion models

Imagine an online shop that wants AI to write product descriptions, summarise customer reviews, answer chat questions and describe product photos for screen readers. In the past, each of those jobs needed its own model, its own training data and its own team. Today one foundation model can do all four. Understanding why is the starting point for most gen AI decisions.

## Foundation models

A **foundation model** is a large AI model trained on a massive and diverse set of data, most of it unlabeled: books, web pages, code, images, audio and video. Because it has seen so much, it learns general patterns of language and the world, and one model can be adapted to many different tasks.

A helpful picture is a well-read graduate. They arrive with broad knowledge from day one. They still need a short induction to learn your company's specific job, but you don't have to teach them to read.

You adapt a foundation model in a few ways, from lightest to heaviest:

- **Prompting**: telling it what you want, with instructions and examples.
- **Grounding**: giving it your own trusted information to answer from.
- **Tuning**: extra training on your examples, for a specialised task.

## Large language models and NLP

**Natural language processing (NLP)** is the wide field of AI that deals with human language: translating, classifying, extracting meaning, answering questions.

A **large language model (LLM)** is a foundation model built to understand and generate human language. "Large" refers to the size of the model and the amount of text it learned from. Every LLM is a foundation model, but not every foundation model is only about language.

## Multimodal foundation models

A **modality** is a type of data: text, images, audio, video or code. A **multimodal foundation model** works across several modalities in one model. It can take a photo and a question together, or read a chart in a PDF and explain it in words.

**Gemini** is Google's multimodal model family. A field engineer could photograph a damaged part, ask what is wrong, and get a written answer that refers to what is in the picture.

## Diffusion models

A **diffusion model** creates images or video in a surprising way. During training, it sees real images with more and more random noise added, and it learns to remove that noise. To create something new, it starts from pure noise and removes it step by step, guided by your prompt, until a clear picture appears.

Because each result starts from random noise, the same prompt can give a different image each time. Google's **Imagen** (images from text) and **Veo** (video from text or images) use diffusion.

## Prompt engineering and prompt tuning

These two terms sound alike but work differently.

| | Prompt engineering | Prompt tuning |
|---|---|---|
| What changes | The words you send | A small set of learned prompt values |
| How | You design instructions, context and examples | Training on examples learns a "soft prompt" |
| The model itself | Unchanged | Unchanged |
| Skills needed | Clear writing and testing | A technical team and labeled examples |

A **soft prompt** is a short list of numbers, not words, that is learned from examples and added in front of every input. It steers the model toward a task while the model's own weights stay frozen. This makes it lighter than **fine-tuning**, which changes the model's weights.

## Why leaders care

Because one foundation model can serve many use cases, most organisations no longer build models from scratch. The work moves to four decisions:

- **Choosing**: which model fits the task, the budget and the types of data.
- **Prompting**: clear instructions and good examples, so the model does what the business needs.
- **Grounding**: answering from your own trusted information, not just from what the model learned.
- **Governing**: who may use it, for what, and with which human checks.

## A worked example

The online shop from the start makes these choices:

1. It chooses a multimodal Gemini model, because two tasks involve photos.
2. Product descriptions and review summaries use prompt engineering with a style guide and two example descriptions.
3. Chat answers are grounded in the shop's own returns and delivery policies.
4. Banner images come from Imagen, and a human approves each one before it is published.

No new model was built. One foundation model and one image model cover every task.

## Try it

1. Open the Gemini app with your personal Google account.
2. Upload a photo of a household object and ask, "Write a two-sentence product description of this item for an online shop."
3. Ask a follow-up in text only: "Now write it for a younger audience." Notice that one model handled an image and text.
4. Clean up: delete the chat from your Gemini activity if you don't want to keep it.

## Exam tips

- "Trained on broad, diverse data and adaptable to many tasks" describes a **foundation model**.
- Text, images, audio and video in one model means **multimodal**; Gemini is the Google example.
- Creating images or video from noise means **diffusion**; think Imagen and Veo.
- Prompt engineering and prompt tuning both leave the model unchanged; fine-tuning changes it.
- An LLM is a language-focused foundation model; NLP is the wider field.

## Key terms

- **Foundation model**: a large model trained on diverse data that can be adapted to many tasks.
- **LLM**: a foundation model for understanding and generating language.
- **Multimodal**: working across more than one type of data.
- **Diffusion model**: a model that creates images or video by removing noise step by step.
- **Prompt tuning**: learning a soft prompt from examples while the model stays unchanged.
