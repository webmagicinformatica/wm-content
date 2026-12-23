# Google's foundation models: Gemini, Gemma, Imagen and Veo

A marketing team needs a product launch plan written, a set of launch images, a short teaser video, and a feature in the company's mobile app that summarises customer messages even with no internet connection. Four jobs, and Google has a different foundation model family that fits each one. Knowing which family does what is more useful than memorising version numbers, which change often.

## Gemini

**Gemini** is Google's most capable family of multimodal models. **Multimodal** means it works across several types of data: text, images, audio, video and code. You can give it a photo and a question together, a long recording to summarise, or a large document to analyse. A field team could photograph a broken part, ask what is wrong, and get an answer about what is in the picture.

Two strengths stand out:

- **Long context**: Gemini can consider a large amount of material at once, such as long reports, many files or a long video, in a single request.
- **Reasoning**: it can work through multi-step problems, plan, compare options and explain its answer.

Gemini comes in different sizes. **Larger** models give the highest quality for complex tasks. **Faster, lower-cost** models suit high-volume, simpler work such as classifying messages or short summaries. A common pattern is to start with a faster model and move up to a larger one only where quality needs it. Gemini powers the Gemini app, Gemini in Google Workspace and many Google Cloud services, and developers reach it through Model Garden on Gemini Enterprise Agent Platform.

## Gemma

**Gemma** is a family of lightweight **open models**, built from the same research and technology as Gemini. "Open" here means you can download the model and run it yourself:

- on your own hardware, even a laptop,
- in your own cloud environment,
- customised (tuned) for a specialised task.

Gemma suits teams that want **full control**: data that must stay on their own systems, use without a network connection, or a small, specialised model they can tune and own. The trade-off is that your team runs and looks after it.

## Imagen

**Imagen** is Google's family of **text-to-image** models. It uses **diffusion**: it starts from random noise and removes it step by step, guided by your prompt, until an image appears. Imagen creates high-quality images from a description and can also **edit** images, for example changing a background or adding an object.

Business uses include marketing visuals, product concept images and illustrations for presentations.

## Veo

**Veo** is Google's **video generation** model family. It creates short video clips from a **text** description or from a **still image**, for example turning a product photo into a short moving scene.

Business uses include advertising drafts, social media clips and training content.

Google adds an invisible digital watermark called **SynthID** to content created by Imagen and Veo, so it can later be identified as AI-generated.

## Gemini Nano

**Gemini Nano** is the smallest Gemini model, built to run **on devices** such as phones. Because it runs on the device itself:

- it can work **offline**,
- responses are **fast**, with no trip to a data centre,
- data can stay **private** on the device.

On-device AI suits features like summarising messages or suggesting replies inside an app. The trade-off is size: Nano handles simpler tasks than a large Gemini model running in the cloud.

## Choosing by need

| Need | Model family |
|---|---|
| Understand and create text, code; analyse images, audio, video | Gemini |
| An open model you run and customise yourself | Gemma |
| Create or edit images from text | Imagen |
| Create video from text or an image | Veo |
| AI on a phone, offline and private | Gemini Nano |

Versions, prices and limits change often. Pick the **family** by need, then check **Model Garden** for the current version, its price and its limits. That way, a new release doesn't change your plan; it only changes which version you pick.

## A worked example

Back to the marketing team:

1. **Launch plan**: a larger Gemini model reads last year's campaign results and drafts the plan.
2. **Launch images**: Imagen creates concept images; a designer chooses and refines them.
3. **Teaser video**: Veo turns the best image into a short clip, reviewed by a person before publishing.
4. **Mobile app feature**: Gemini Nano summarises customer messages on the phone, even offline.

A separate data science team also tunes a Gemma model on its own servers to tag support tickets, because the tickets must not leave its environment.

## Try it

1. Open the Gemini app with your personal Google account.
2. Ask: "Write a three-line launch announcement for a made-up reusable water bottle called AquaLoop."
3. If image creation is available to you, ask for one product image of the bottle on a desk. Image and video features vary by country and plan.
4. Note which model family did each task.
5. Clean up: delete the chat from your Gemini activity if you don't want to keep it.

## Exam tips

- **Gemini**: multimodal, long context, reasoning; sizes from larger to faster and lower-cost.
- **Gemma**: open and lightweight; run and customise it yourself for control.
- **Imagen**: text-to-image (diffusion). **Veo**: video from text or images.
- **Gemini Nano**: on-device, offline and private.
- Questions test the family by need, not version numbers.

## Key terms

- **Multimodal model**: a model that works across several types of data.
- **Open model**: a model you can download, run and customise yourself.
- **Text-to-image**: creating an image from a written description.
- **On-device AI**: a model that runs on the phone or computer itself.
- **Model Garden**: Google Cloud's catalogue of models.
