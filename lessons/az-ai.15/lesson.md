# Generating images and video in Foundry: gpt-image and Sora

A small travel company needs a fresh header image for every blog post and a few seconds of video for social media. Stock photos all look the same, and a photo shoot for each post is too expensive. Image and video generation models can create new visuals from a text description, and in **Microsoft Foundry** you can try them in a playground and then call them from code.

## Image generation models in the catalog

An **image generation model** (also called a text-to-image model) creates a new picture from a **prompt**. In the Foundry model catalog you'll find several families:

- **gpt-image** models from OpenAI, such as gpt-image-1, gpt-image-1-mini and newer versions;
- **MAI-Image** models from Microsoft;
- partner models such as **FLUX** from Black Forest Labs.

To find them, open the model catalog and filter by **Inference tasks: Text to image**. You can also filter the collection, for example to models sold directly by Azure. Model names and versions change often, so check the catalog for what's current in your region.

## Deploy, then use the images playground

1. **Deploy** the model in your Foundry resource, as you would a chat model. Image models need their own deployment, aren't available in every region, and often use a separate quota, so check the model card first.
2. Open the deployment's **images playground**.
3. Type a prompt and choose the options: **size** (for example 1024x1024), **quality** and the **number of images**.
4. Generate, look at the results, and refine the prompt.

Some models can also **edit** an image: you supply an existing picture and a prompt such as "replace the cloudy sky with a clear blue one".

## Writing a good image prompt

A vague prompt gives a generic picture. Describe five things:

| Part | Example |
|---|---|
| **Subject** | a lighthouse on a rocky coast |
| **Style** | soft watercolour illustration |
| **Setting** | a calm sea, small fishing boats |
| **Lighting** | sunrise, warm golden light |
| **Composition** | wide shot, lighthouse on the right, space at the top for a title |

Together: "A soft watercolour illustration of a lighthouse on a rocky coast at sunrise, warm golden light, calm sea with small fishing boats, wide shot with the lighthouse on the right and empty sky at the top for a title."

## In code: images.generate

The playground's **View code** option shows the code. Microsoft's image samples call the resource's **OpenAI v1 endpoint** (`https://<resource>.openai.azure.com/openai/v1/`, not the project endpoint) with the OpenAI SDK, signing in with an API key or a Microsoft Entra ID token. You call `images.generate`. The result holds **base64 image data**, which you decode and save as a PNG file:

```python
import base64, os
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

token_provider = get_bearer_token_provider(DefaultAzureCredential(),
                                           "https://cognitiveservices.azure.com/.default")
client = OpenAI(base_url=os.environ["OPENAI_ENDPOINT"], api_key=token_provider)

img = client.images.generate(
    model=os.environ["IMAGE_DEPLOYMENT"],
    prompt="A soft watercolour of a lighthouse at sunrise",
    size="1024x1024",
)
with open("lighthouse.png", "wb") as f:
    f.write(base64.b64decode(img.data[0].b64_json))
```

- `model` is your **image deployment's** name, not the model family name.
- `img.data` is a list with one entry per image; `b64_json` is the image as base64 text.

The **Responses API** can also create images: you add an `image_generation` tool to a request to a chat model, and the image comes back in the response's output. This suits a chat app where the user asks for a picture in the middle of a conversation.

## Video generation

**Video generation models** turn a prompt into a short video clip. In Foundry this includes OpenAI's **sora-2**, which is in **preview**, and partner models. Video takes much longer than an image, so generation runs as an **asynchronous job**: you submit the prompt, check the job's status until it finishes, then download the clip. Clip length, resolution and supported options vary by model, so check the model card and the current documentation.

## Responsible use

- **Guardrails** check both your prompt and the generated image, and block harmful content such as violent or sexual imagery.
- Generated images carry **content credentials**: metadata that records that the image was made by AI.
- **Respect people's likeness and copyright**: don't generate realistic images of real people without consent, and don't imitate a living artist's work or a brand's logo.
- Tell your audience when an image or video is AI-generated.

## A worked example

The travel company deploys an image model and opens the images playground. "A lighthouse" gives a dull, generic picture. The five-part prompt above gives a warm watercolour with space for the post's title. They copy the playground code into a script that reads each blog title, builds a prompt and saves a PNG. For social media, they submit a short sora-2 prompt as a video job and download the clip when it's ready. A request to show a famous actor at the lighthouse is refused, and they use an illustrated traveller instead.

## Try it

1. In the Foundry portal, open the model catalog and filter by **Inference tasks: Text to image**. Read one model's card: regions, deployment types and pricing.
2. Deploy an available image model and open its images playground.
3. Generate "A lighthouse", then the five-part prompt above, and compare.
4. Clean up: delete the image deployment when you finish (image generation bills per image).

## Exam tips

- To **create new visual outputs**, deploy an image generation model (such as a **gpt-image** model) or a video model (such as **sora-2**, preview).
- Find image models in the catalog with **Inference tasks: Text to image**.
- `images.generate(model=<deployment>, prompt=..., size=...)` returns **base64 image data** (`data[0].b64_json`).
- Video generation is an **asynchronous job**: submit, check status, download.
- Guardrails apply to generated images; respect likeness and copyright.

## Key terms

- **Text-to-image model**: a model that generates a picture from a text prompt.
- **Images playground**: the Foundry page for generating images with a deployed image model.
- **b64_json**: the generated image, encoded as base64 text.
- **Asynchronous job**: work you start now and collect later.
- **Content credentials**: metadata showing that content was generated by AI.
