# Lab: Generate an image and edit it with a mask

**Goal:** deploy an image generation model, generate a product image from a prompt, then change only one region of it with a mask and compare that with an edit that has no mask.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal and Azure Cloud Shell. About 25 minutes. Image models bill per image (by size and quality); the three images in this lab cost little, but check the model's price on the Azure OpenAI pricing page before you start. You delete the deployment at the end.

**Before you start:** have the project and the `~/ai103` virtual environment with `PROJECT_ENDPOINT` exported. Run `source ~/ai103/bin/activate && mkdir -p ~/images && cd ~/images && pip install --quiet pillow`.

## 1. Deploy an image model

1. In the Foundry portal, open your project and select **Discover** (or **Model catalog**).
2. Filter **Inference tasks** by **Text to image** and choose `gpt-image-1-mini`, or a newer gpt-image model if the catalog shows one for your region.
3. Select **Deploy** > **Default settings**, keep **Global Standard**, and name the deployment `image`. If the model isn't offered in your project's region, the deploy page says so: pick another gpt-image model or check the region list on the model card.
4. In Cloud Shell, run `export IMAGE_DEPLOYMENT=image`.

## 2. Generate an image

```bash
cat > generate.py <<'PY'
import base64, os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()).get_openai_client()
result = openai.images.generate(
    model=os.environ["IMAGE_DEPLOYMENT"],
    prompt="A red city bike leaning on a brick wall, morning light, photo, no people, no text",
    size="1024x1024",
    quality="medium",
    n=1,
)
open("bike.png", "wb").write(base64.b64decode(result.data[0].b64_json))
print("saved bike.png")
PY
python generate.py
```

gpt-image models return the image as base64 (`b64_json`), not a URL. Download `bike.png` (**Manage files** > **Download**, path `images/bike.png`) and look at it. Note roughly where the wall is.

If the call is blocked, read the error: the prompt passes through the deployment's guardrail, like any other prompt.

## 3. Make a mask

A mask is a PNG with an alpha channel, the same size and format as the image. Fully transparent pixels mark the area the model should change; opaque pixels should stay. With gpt-image models the mask is guidance for the model, not a pixel-exact stencil, so expect small changes near the edge or even outside it. This script makes everything above the bottom third transparent, where the wall usually is. Adjust the numbers after you look at your image.

```bash
cat > make_mask.py <<'PY'
from PIL import Image
w, h = Image.open("bike.png").size
mask = Image.new("RGBA", (w, h), (0, 0, 0, 255))          # opaque: keep
wall = Image.new("RGBA", (w, int(h * 0.6)), (0, 0, 0, 0))  # transparent: may change
mask.paste(wall, (0, 0))
mask.save("mask.png")
print("mask.png", mask.size)
PY
python make_mask.py
```

The bike usually crosses the masked area. The model mostly keeps the area below the line and blends the rest, but it may not follow the mask's shape precisely; masks that follow the object's outline work better, which is beyond this lab.

## 4. Edit with the mask, then without

```bash
cat > edit.py <<'PY'
import base64, os, sys
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()).get_openai_client()
use_mask = len(sys.argv) > 1 and sys.argv[1] == "--mask"
kwargs = {"mask": open("mask.png", "rb")} if use_mask else {}
result = openai.images.edit(
    model=os.environ["IMAGE_DEPLOYMENT"],
    image=open("bike.png", "rb"),
    prompt="Replace the brick wall with a green hedge. Keep the bike exactly as it is.",
    size="1024x1024",
    **kwargs,
)
name = "edited_mask.png" if use_mask else "edited_nomask.png"
open(name, "wb").write(base64.b64decode(result.data[0].b64_json))
print("saved", name)
PY
python edit.py --mask
python edit.py
```

Download `edited_mask.png` and `edited_nomask.png` and put them next to `bike.png`.

## 5. Compare

Expect:

1. With the mask, the hedge replaces the wall in the transparent area and the bottom of the picture stays largely the same (the mask guides the model; it isn't pixel-exact).
2. Without the mask, the model treats the whole image as editable: the hedge appears, but the bike's colour, angle, the ground or the light may change too.

Write one sentence on when you'd use a mask (product shots that must stay accurate) and when an unmasked edit is fine (style changes).

## Check your work

You're done when `edited_mask.png` shows a hedge in the masked area with the rest of the picture largely unchanged, and the unmasked edit changes more of the picture.

## Clean up

Delete the image deployment: in the portal, open **Models + endpoints** (or **Deployments**), select `image` and **Delete**. Your other deployments stay. Images are billed per image, so an idle deployment costs nothing, but deleting it keeps the project tidy and avoids surprise use.
