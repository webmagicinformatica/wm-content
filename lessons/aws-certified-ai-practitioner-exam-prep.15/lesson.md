# Transformers, diffusion and multimodal models: the foundation model family

A support team wants a chatbot. A marketing team wants product pictures. A travel app wants to answer questions about photos that users upload. All three are generative AI projects, but they need different kinds of model. To choose well, you need to know the main members of the foundation model family and what each one generates.

## What a foundation model is

A **foundation model** (FM) is a large model that was **pre-trained** on a very broad set of data, such as text, code or images, collected at huge scale. It is not built for one narrow job. The same model can summarise, translate, answer questions and write code. You build many tasks on top of it, which is where the name "foundation" comes from.

You adapt a foundation model to your needs in three main ways:

- **Prompting**: you describe the task and give examples in the prompt.
- **Retrieval augmented generation (RAG)**: you add relevant pieces of your own documents to the prompt.
- **Fine-tuning**: you train the model further on your own labeled examples.

Foundation models come in families. What a model can generate depends on how it is built. The three you will meet most often are transformer-based large language models, diffusion models and multimodal models.

## Transformer-based LLMs

Large language models (LLMs) are built on an architecture called the **transformer**. They work with text, which is first split into **tokens** (whole words or pieces of words).

The key idea is **attention**. In one plain sentence: each word weighs every other word in the input to work out its meaning in context.

Take the sentence "She sat by the bank of the river." Attention lets the model link "bank" with "river", so it reads "bank" as the edge of the water, not a place for money.

With that context, the model predicts the most likely next token, adds it to the text, and repeats until the answer is complete. Transformers also look at all the tokens of the input at once rather than one by one, which is part of why they can be trained on so much data.

## Diffusion models

**Diffusion models** create images, and they work in a very different way.

1. During training, the model sees pictures with more and more random noise added, and learns to undo that noise.
2. To generate a new image, it starts from pure random noise, like static on an old television.
3. At each step it removes a little noise. Your text prompt guides every step, so the shapes that appear match what you asked for.
4. After many steps, a clear image remains.

Stable Diffusion is a well-known example. Amazon Bedrock has offered image-generation models from Stability AI and from Amazon (Amazon Nova Canvas, now retired); which ones are available changes, so check the current model catalog.

## Multimodal models

A **modality** is a kind of data: text, images, audio or video. A **multimodal model** takes in, or produces, more than one kind.

- **Amazon Nova Pro** and **Amazon Nova Lite** can take a photo and a question together and reply in text. For example, they can describe the damage in a picture of a parcel.
- **Video generation models** go the other way. They turn a text prompt, optionally with an image, into a short video.

So "multimodal" can describe the input, the output or both. The useful question is always: what goes in, and what comes out? Model names and features change over time, so check the current Amazon Bedrock model catalog and documentation for each model's supported inputs and outputs.

## The family at a glance

| Model type | Typical input | Typical output | How it works | Examples |
|---|---|---|---|---|
| Transformer-based LLM | Text | Text | Attention, then next-token prediction | Text models on Amazon Bedrock, such as Amazon Nova Micro |
| Diffusion model | Text prompt | Image | Removes noise step by step, guided by the prompt | Stable Diffusion (Stability AI models on Amazon Bedrock) |
| Multimodal model | Text plus images, video or audio | Text, or another modality | Handles more than one kind of data | Amazon Nova Lite and Nova Pro (text, image and video in, text out) |

The family also includes embedding models, such as Amazon Titan Text Embeddings V2, which return vectors rather than text, as you saw with embeddings and vector search.

## Generative AI use cases

- **Text**: summarisation, translation and code generation.
- **Conversation**: AI assistants and customer service agents that hold a natural conversation.
- **Search and recommendations**: foundation models help search and recommendation engines, often alongside embeddings.
- **Media**: image, video and audio generation, from diffusion and multimodal models.

## Worked example: one shop, three models

Asha runs an online furniture shop. She wants three things, and each maps to a different member of the family.

| Need | What goes in | What comes out | Model type |
|---|---|---|---|
| Weekly summary of customer reviews | Text | Text | Transformer-based LLM |
| Banner pictures for a sale, from a written description | Text | Image | Diffusion model, such as a Stable Diffusion model |
| Customers upload a photo of a scratched table and ask what to do | Image and text | Text | Multimodal model, such as Amazon Nova Pro |

Notice the method. You don't start from a product name. You start from what goes in and what comes out, then pick the model type, then a specific model.

## Try it

This is a read-only tour. It creates nothing.

1. Sign in to the AWS console and set the Region to US East (N. Virginia) `us-east-1`.
2. Open Amazon Bedrock and go to the model catalog. If the navigation looks different, check the current Amazon Bedrock documentation.
3. Find Amazon Nova Micro and Amazon Nova Pro, then one image-generation model (filter by output modality **Image**, if the catalog offers that filter).
4. Open each model's card and note its input and output modalities. Sort them into the three families from the table above.
5. Optional: open the chat playground with Amazon Nova Pro or Nova Lite, attach a harmless photo and ask a question about it. This costs a small amount for the tokens used; request model access first if the console asks. Image and video generation are priced differently, so check the current Amazon Bedrock pricing page before you try them.
6. Clean up: nothing to clean up. Playground chats keep no resources.

## Exam tips

- "Pre-trained on broad data and adapted to many tasks" describes a **foundation model**.
- "Each word weighs every other word for context" points to **attention** in a **transformer**.
- "Starts from noise and refines it step by step" or "generate images from a text description" points to a **diffusion model**.
- "Takes an image and text together" or "more than one type of data" points to a **multimodal model**. A diffusion model generates images; it is not the answer when an image goes in and text comes out.
- For use-case questions, ask what goes in and what comes out before you pick a model type.

## Key terms

- **Foundation model (FM)**: a large model pre-trained on broad data and adapted to many tasks.
- **Transformer**: the architecture behind most LLMs, built around attention.
- **Attention**: the mechanism where each word weighs every other word in the input for context.
- **Token**: a word or piece of a word that a language model reads and writes.
- **Diffusion model**: a model that generates images by removing noise step by step, guided by a prompt.
- **Modality**: a kind of data, such as text, images, audio or video.
- **Multimodal model**: a model that takes in or produces more than one modality.
