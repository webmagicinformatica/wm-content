# Finding objects, components and regions in images and video

The bike shop now repairs e-bikes. Every motor controller board that comes back is photographed, and a technician checks it: is a screw missing, is a connector damaged, and where? In the warehouse, a camera records the loading bay, and the safety officer wants to know every moment a forklift crosses the walkway. Both tasks need more than a caption. They need **what** is there, **where** it is, and, for video, **when**.

## Multimodal models: objects in words and approximate boxes

A multimodal model can list the objects in an image and describe their position:

- **in words**: "missing screw in the top-right mounting hole";
- as **approximate boxes**: coordinates you ask for, such as `[x, y, width, height]` as fractions of the image size.

Name the parts you care about in the instructions: a focused list works better than "describe everything". Ask for **structured outputs**, so every answer has the same shape:

```python
OBJECTS = {"type": "json_schema", "name": "objects", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["objects"],
    "properties": {"objects": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["label", "condition", "location", "box", "confidence"],
        "properties": {
            "label": {"type": "string"},
            "condition": {"type": "string", "enum": ["ok", "damaged", "missing"]},
            "location": {"type": "string"},
            "box": {"type": "array", "items": {"type": "number"}},
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]}}}}}}}

response = openai.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions=("List the screws and connectors on this controller board. For each, give its "
                  "condition, where it is in words, and a box [x, y, width, height] as fractions "
                  "of the image. Only list what you can see."),
    input=[{"role": "user", "content": [{"type": "input_text", "text": "Inspect this board."},
                                        image_part("board.jpg")]}],
    text={"format": OBJECTS},
)
```

A result might look like this:

```json
{"objects": [
  {"label": "screw", "condition": "missing", "location": "top-right mounting hole",
   "box": [0.78, 0.08, 0.06, 0.06], "confidence": "high"},
  {"label": "connector", "condition": "damaged", "location": "left edge, lower half",
   "box": [0.02, 0.55, 0.12, 0.18], "confidence": "medium"}
]}
```

Treat the boxes as **approximate**. General-purpose models are good at naming things and describing where they are, less reliable at exact pixel coordinates. The `confidence` here is the model's own estimate, not a calibrated score. **Verify** before you act: draw the boxes on the image and check a sample, and never let an unchecked box trigger a physical action, such as stopping a machine or rejecting a part.

## Content Understanding fields for components

For a repeatable inspection, build a **Content Understanding** analyzer on `prebuilt-image` with fields for each component you care about:

- `ScrewMissing`: classify, yes or no;
- `ConnectorDamaged`: classify, yes or no;
- `DefectLocation`: generate, "where on the board the defect is, in words".

Every photo then returns the same fields, ready for your returns system, so you can count and filter defects. For **document** analyzers, `estimateFieldSourceAndConfidence` also returns each value's **source** (page and bounding box) and a **confidence** score, which grounds the value in a region of the page. Check the current documentation for which grounding details image analyzers return.

## Video: what appears, and when

For the loading bay, use a video analyzer on `prebuilt-video` with a custom field such as `ForkliftOnWalkway` (classify, yes or no). The video is split into **segments** with start and end times, and the field is filled in for the segments. Filter for "yes" and you have a list of moments, with timestamps, that the safety officer can jump to. The same approach answers "when is our logo on screen?" or "which scenes show the product?".

## When you need precise boxes at scale

Some jobs need **exact bounding boxes** on thousands of images, such as counting parts on a production line. Then train a **custom object detection model** on your own labelled images, for example with **Azure Machine Learning**, or use a suitable partner model from the Foundry catalog.

Avoid starting new work on older services: **Azure Vision Image Analysis** is deprecated, and **Custom Vision** is retiring; both shut down on 25 September 2028. New solutions use multimodal models and Content Understanding, plus custom models where exact boxes are essential.

## Choosing an approach

| Need | Use |
|---|---|
| Describe objects and rough positions | Multimodal model with structured outputs |
| Same fields for every inspection photo | Content Understanding image analyzer |
| When something appears in a video | Content Understanding video segments |
| Exact boxes at high volume | Custom detection model on your labelled data |

## Human review

For **safety-critical** inspections, a model's output is a suggestion. Route low-confidence or "damaged" results to a person, keep the image and the model's answer together for review, and measure agreement between the model and your technicians on a labelled set.

## Try it

1. Photograph an object with several parts, such as a bike's brake lever, with no people in the frame.
2. Send it to a multimodal deployment with the `OBJECTS` schema, adapted to your parts.
3. Draw the returned boxes on the image (for example with Pillow) and check how close they are.
4. Ask about a part that isn't in the photo and check that it isn't listed.
5. Nothing new was created in Azure; delete the photo if you don't need it.

## Exam tips

- "List objects and where they are, as JSON" points to a **multimodal model with structured outputs**.
- "Same defect fields for every inspection photo" points to a **Content Understanding** analyzer with **classify** fields.
- "When does the forklift appear in the video?" points to **video segments** with timestamps and a custom field.
- "Exact bounding boxes on thousands of images" points to a **custom detection model** trained on labelled images.
- **Azure Vision Image Analysis** and **Custom Vision** are not the choice for new work.

## Key terms

- **Bounding box**: a rectangle that marks where an object is in an image.
- **Object detection**: finding objects and their locations in an image.
- **Grounding**: linking an extracted value to the region it came from.
- **Segment**: a timed part of a video with its own description and fields.
- **Human review**: a person checking model output before action.
