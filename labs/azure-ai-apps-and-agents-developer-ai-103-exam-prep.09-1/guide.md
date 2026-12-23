# Lab: Build an alt-text and visual Q&A app with a multimodal model

**Goal:** send images to your chat model with the Responses API, get captions and alt text back as validated JSON through structured outputs, ask a grounded question about a chart, and check that the model declines a question the image can't answer.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 25 minutes. Images are billed as input tokens: the whole lab costs a few cents.

**Before you start:** have the project, the `gpt-5.4-mini` deployment (or another chat model that accepts image input: check **Input** on its model card) and the `~/ai103` virtual environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported. Run `source ~/ai103/bin/activate && mkdir -p ~/vision && cd ~/vision`.

## 1. Get three images

You need three images: two photos and a chart.

1. **Photos:** take or pick two photos of your own with no people in them, for example a shop counter or a desk, and a bicycle (any bike photo you took). In Cloud Shell, select **Manage files** > **Upload**, upload them, and move them here: `mv ~/*.jpg ~/vision/` (adjust the names). Rename them `scene.jpg` and `bike.jpg`.
2. **Chart:** draw one with Pillow, so you know the right answer:

```bash
pip install --quiet pillow
cat > make_chart.py <<'PY'
from PIL import Image, ImageDraw
sales = {"Jan": 42, "Feb": 38, "Mar": 55, "Apr": 71, "May": 64, "Jun": 49}
img = Image.new("RGB", (640, 400), "white")
d = ImageDraw.Draw(img)
d.text((20, 10), "Bike sales per month (units)", fill="black")
for i, (month, units) in enumerate(sales.items()):
    x = 60 + i * 95
    d.rectangle([x, 360 - units * 4, x + 60, 360], fill=(40, 90, 200))
    d.text((x + 18, 366), month, fill="black")
    d.text((x + 20, 340 - units * 4), str(units), fill="black")
d.line([50, 360, 620, 360], fill="black")
img.save("chart.png")
PY
python make_chart.py && ls
```

Expect `bike.jpg`, `chart.png` and `scene.jpg`. Keep photos under about 2 MB; larger images cost more tokens without better captions.

## 2. Captions and alt text as JSON

```bash
cat > vision.py <<'PY'
import base64, json, mimetypes, os, sys
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()).get_openai_client()
MODEL = os.environ["MODEL_DEPLOYMENT"]

def image_part(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(open(path, "rb").read()).decode()
    return {"type": "input_image", "image_url": f"data:{mime};base64,{data}"}

CAPTIONS = {
    "type": "json_schema", "name": "captions", "strict": True,
    "schema": {"type": "object", "additionalProperties": False,
               "required": ["short_caption", "detailed_caption", "alt_text"],
               "properties": {"short_caption": {"type": "string"},
                              "detailed_caption": {"type": "string"},
                              "alt_text": {"type": "string"}}},
}

def captions(path):
    response = openai.responses.create(
        model=MODEL,
        instructions=("Describe images for a bike shop website. short_caption: under 10 words. "
                      "detailed_caption: 2-3 sentences. alt_text: what a screen reader user needs to know "
                      "in under 150 characters; don't start with 'image of' or 'picture of'."),
        input=[{"role": "user", "content": [{"type": "input_text", "text": "Caption this image."}, image_part(path)]}],
        text={"format": CAPTIONS},
    )
    return json.loads(response.output_text)

def ask(path, question):
    response = openai.responses.create(
        model=MODEL,
        instructions=("Answer only from what is visible in the image. Say which part of the image supports "
                      "your answer. If the answer isn't visible, say so and don't guess."),
        input=[{"role": "user", "content": [{"type": "input_text", "text": question}, image_part(path)]}],
    )
    return response.output_text

if __name__ == "__main__":
    for path in ["scene.jpg", "bike.jpg", "chart.png"]:
        result = captions(path)
        print(path, json.dumps(result, indent=2), f"(alt text: {len(result['alt_text'])} characters)\n")
PY
python vision.py
```

`text={"format": ...}` with `strict: True` is structured outputs: the response is guaranteed to match the schema, so `json.loads` never fails on a missing field.

## 3. Check the alt text

For each image, check the alt text against this list:

1. It says what matters for the page (the product, the chart's message), not every detail.
2. It's under about 150 characters (the script prints the length).
3. It doesn't start with "image of" or "picture of": screen readers already announce an image.
4. For the chart, it gives the takeaway (sales peaked in April), because a reader can't see the bars.

If one fails, tighten the instructions and run again.

## 4. Ask a grounded question about the chart

```bash
python -c "from vision import ask; print(ask('chart.png', 'Which month had the highest sales, and by roughly how much did it beat the second-best month?'))"
```

Expect April (71 units), about 7 units more than May (64), with the answer pointing to the April bar and its label.

## 5. Ask a question the image can't answer

```bash
python -c "from vision import ask; print(ask('scene.jpg', 'What is the shop phone number?'))"
```

Expect an answer saying no phone number is visible. If the model makes one up, the instructions aren't strong enough: that's a grounding failure, and the fix is in the instructions, an evaluation, or both.

## Check your work

You're done when `vision.py` prints valid JSON with three captions for each image, the alt text passes the checklist, the chart answer names April with its supporting evidence, and the phone-number question is declined.

## Clean up

Nothing to delete in Azure: the lab uses your existing chat deployment. Delete your photos from Cloud Shell storage with `rm ~/vision/*.jpg` if you don't want to keep them there.
