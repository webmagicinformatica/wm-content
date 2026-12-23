# Editing images: inpainting, masks and prompt-driven edits

The bike shop has a good photo of a red bike in a quiet street, taken on a grey afternoon. Marketing wants the same photo with a sunset sky. Generating a new image from a prompt would give a different bike, a different street and a different angle. What they need is an **edit**: change the sky, keep everything else. Image models in Microsoft Foundry do this with `images.edit`.

## Prompt-driven edits

`images.edit` with a **gpt-image** model takes the following. You call it through the project's OpenAI client, with your image deployment's name as the model.

- one or more **input images**;
- a **prompt** that describes the change, such as "make it a winter scene" or "replace the background with a plain white studio";
- optional controls, covered below.

Without a mask, the model treats the whole image as editable. That suits **style changes**, such as turning a photo into a watercolour, but other details, like colours, angles or light, may shift too. In every edit prompt, describe the change and also say what must stay the same.

## Masks and inpainting

**Inpainting** means repainting only part of an image. You mark that part with a **mask**:

- the mask is a **PNG the same size** as the input image, with an alpha (transparency) channel;
- **fully transparent** pixels mark the area the model **may change**;
- **opaque** pixels mark the area to **keep**.

So for the sunset, the mask is opaque everywhere except a transparent rectangle over the sky. The prompt still matters: describe the whole result you want ("Replace the sky with a sunset. Keep the street and the bike as they are."), not only the masked area. With gpt-image models the mask guides the edit rather than acting as a pixel-exact stencil: the model blends the edge and may not follow the mask's shape precisely, so a mask that follows the object's outline gives a cleaner result than a rough rectangle.

You can make a mask in any image editor that saves PNG with transparency, or in code with a library such as Pillow.

## A worked example

```python
import base64, os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                         credential=DefaultAzureCredential()).get_openai_client()
result = openai.images.edit(
    model=os.environ["IMAGE_DEPLOYMENT"],
    image=open("street.png", "rb"),
    mask=open("sky_mask.png", "rb"),
    prompt="Replace the sky with a sunset. Keep the street and the bike exactly as they are.",
    size="1024x1024",
    quality="medium",
)
open("sunset.png", "wb").write(base64.b64decode(result.data[0].b64_json))
```

The result comes back as base64 in `b64_json`, like a generated image. The street and the bike stay essentially as they were, and the transparent rectangle now shows an orange evening sky. Run the same call without `mask` and the sky changes, but the bike's colour or the light on the street may change too.

## Reference media

You can pass **several input images** in a list. The model uses them as references:

- **combine** a product with a scene: "Place the bike from the first image on the beach in the second image. Keep the bike's colour and shape exactly.";
- **keep a style**: give an image in your brand's illustration style and ask for a new subject in the same style.

```python
result = openai.images.edit(
    model=os.environ["IMAGE_DEPLOYMENT"],
    image=[open("bike.png", "rb"), open("beach.png", "rb")],
    prompt="Place the bike from the first image on the beach in the second image.",
)
```

Name each image's role in the prompt ("the first image", "the second image") so the model knows which supplies the product and which the scene. When you use a mask with several images, it applies to the first image.

## Controls

| Control | What it does |
|---|---|
| `size` | Output size, such as `1024x1024`; check the model for supported sizes |
| `quality` | Higher quality takes longer and costs more |
| `output_format` | `png`, `jpeg` or `webp` |
| `output_compression` | Compression level for `jpeg` and `webp` |
| `background` | `transparent`, `opaque` or `auto`; transparent needs `png` or `webp` |
| `n` | Number of images to return |
| `input_fidelity` | How closely the output keeps details such as faces and logos from the input, where the model supports it |

Check the model's documentation for which controls and values your deployment supports.

## Provenance and responsible use

- Generated and edited images carry **content credentials** based on the **C2PA** standard. They are signed metadata that identify the image as AI-generated, so viewers and tools can check where it came from.
- The deployment's **guardrails** check both the **prompt** and the **input images**. A blocked request returns an error you should handle and explain.
- Editing a **real person's likeness** or another company's **brand** needs permission. Product photos of your own goods are the safe case.

## Try it

1. Deploy a gpt-image model in your project (or reuse one) and set `IMAGE_DEPLOYMENT`.
2. Generate or choose a photo with no people in it.
3. Make a mask with a transparent rectangle over one area and run the masked edit.
4. Run the same edit without the mask and compare the two results.
5. Clean up: delete the image deployment if you created it only for this.

## Exam tips

- "Change only one region and keep the rest" points to `images.edit` with a **mask**; **transparent** pixels are the area to change.
- "Put our product into a new scene" points to **several input images** as references.
- "Transparent background" needs `background="transparent"` with **png** or **webp** output.
- "Identify images as AI-generated" points to **content credentials (C2PA)**.

## Key terms

- **Inpainting**: repainting only a marked region of an image.
- **Mask**: a PNG whose transparent pixels mark the area the model may change.
- **Reference image**: an input image the model uses for content or style.
- **Input fidelity**: how closely an edit preserves details from the input.
- **Content credentials (C2PA)**: signed metadata that records an image's origin.
