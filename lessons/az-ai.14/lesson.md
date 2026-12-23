# Images in prompts: multimodal models in Foundry

An online shop receives hundreds of seller photos every day. Someone has to check that each photo matches its listing: is this really a red ceramic kettle with a wooden handle? A few years ago you would have trained a custom vision model for that. Today you can send the photo and the question to a **multimodal model** and read the answer.

## What a multimodal model does with an image

A **multimodal model** accepts more than one kind of input. Vision-capable chat models, such as **gpt-5.4-mini** and the **GPT-4.1** family (or a newer model in the catalog), take **images and text in the same prompt**. The model turns the image into tokens, just as it does with words, and reasons over both together. The answer comes back as text.

That means one model can handle many vision jobs, steered only by your prompt:

- **Describe** an image, for accessibility or cataloguing.
- **Compare** two images, such as before and after a repair.
- **Read** charts, screenshots, signs and handwriting.
- **Check** a product photo against its description.
- **Answer questions** about what is shown: "Is the seal on this box broken?"

## In the Foundry portal

1. In **Microsoft Foundry** (ai.azure.com), open your project and a vision-capable model deployment's playground.
2. Set the **instructions** (the system prompt), for example: "You review product photos for an online shop. Answer in two sentences and say when you are unsure."
3. Use the **upload image** button next to the chat box to attach a photo, type your question and send it.
4. The answer appears as text. Change the instructions and ask again: the same image can give a short yes or no, a detailed description or a JSON list, depending on what you ask for.

Portal labels change from time to time; if the upload button has moved, look for an attachment or image icon by the message box.

## In code: input_text and input_image

With the **Responses API**, the `input` is a list of messages, and a message's `content` can hold several **parts**. A text part has `type: "input_text"`; an image part has `type: "input_image"` and an `image_url`. The image URL can be a public `https://` link or a **base64 data URL** for a local file.

```python
import base64, os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
client = project.get_openai_client()

with open("kettle.jpg", "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode("utf-8")

response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="You review product photos for an online shop.",
    input=[{
        "role": "user",
        "content": [
            {"type": "input_text", "text": "Does this match: a red ceramic kettle with a wooden handle?"},
            {"type": "input_image", "image_url": f"data:image/jpeg;base64,{image_b64}"},
        ],
    }],
)
print(response.output_text)
```

The playground's code view shows the same request using the OpenAI SDK against the OpenAI v1 endpoint. Both send the same `input_text` and `input_image` parts.

## Know the limits

Multimodal models are flexible, but they are not precise measuring tools.

| Limit | Example | What to do instead |
|---|---|---|
| **Tiny or blurry text** | a serial number in a low-resolution photo | send a sharper or cropped image, or use OCR |
| **Counting many objects** | "How many screws are in this tray?" | expect estimates; use an object detection model for exact counts |
| **Precise positions** | "Give the pixel coordinates of the crack" | use a detection or segmentation model |
| **Cost** | large or many images | images add **input tokens**, so resize them and send only what you need |

Like any generative model, it can also be confidently wrong, so ask it to say when it is unsure and check important answers.

## Responsible use

- **Consent**: don't send images of people or private documents unless you have permission and a clear purpose.
- **Guardrails apply to images too**: harmful or unsafe images in a prompt can be blocked, just like harmful text.
- **Be transparent**: if a description is AI-generated, tell your users.

## A worked example

The shop sends each seller photo with the listing text and asks: "Does this photo match the listing? Reply with JSON: match (true or false) and reason." A photo of a blue kettle comes back as `{"match": false, "reason": "The kettle is blue, not red."}`. The app accepts matches automatically and sends mismatches and "unsure" answers to a person. The instructions keep answers short, and images are resized before sending to keep token costs down.

## Try it

1. In the Microsoft Foundry portal, open the playground of a vision-capable deployment.
2. Set instructions for a product reviewer, upload a photo of any object on your desk, and ask "What is this, and what condition is it in?"
3. Ask again for the answer as JSON with `item` and `condition` fields.
4. Nothing new is created, so there is nothing to clean up; you pay only for the tokens used.

## Exam tips

- To **interpret visual input in prompts**, use a deployed **multimodal** (vision-capable) model.
- In the Responses API, send an **`input_text`** part and an **`input_image`** part (a URL or a base64 data URL) in one message.
- Instructions shape the answer; the image doesn't change what the model is allowed to do.
- Weak spots: **tiny text, exact counts and precise positions**. Images add **input tokens**.

## Key terms

- **Multimodal model**: a model that accepts more than one kind of input, such as text and images.
- **input_image**: the Responses API content part that carries an image.
- **Data URL**: an image embedded in a string as `data:<type>;base64,<data>`.
- **Base64**: a way to write binary data, such as an image file, as plain text.
