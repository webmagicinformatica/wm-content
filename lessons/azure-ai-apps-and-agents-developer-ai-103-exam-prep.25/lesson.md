# Captions, visual question answering and alt text with multimodal models

The bike shop is adding two hundred product photos to its website. Each photo needs a short caption for the catalogue, a longer description for the product page, alt text for screen reader users, and searchable tags. Writing them by hand would take days. A **multimodal model**, one that accepts images as input, can draft all four in one request, if you tell it exactly what each one is for.

## Sending an image

With the Responses API you put the image in the input next to your text, as an `input_image` part. The image can be a URL the service can reach, or a base64 **data URL** built from a local file:

```python
def image_part(path, detail="auto"):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(open(path, "rb").read()).decode()
    return {"type": "input_image", "image_url": f"data:{mime};base64,{data}", "detail": detail}
```

Use a chat deployment whose model card lists image input, such as gpt-5.4-mini or a newer model in the catalog.

## Concise and detailed captions

The model writes whatever length you ask for, so ask precisely:

- **Concise caption**: "under 10 words, name the product and its main feature".
- **Detailed caption**: "2 to 3 sentences: product, colour, setting, notable details".

To caption **several images in one request**, put a text label before each image ("Image 1: front.jpg") and ask for one result per label. Labels stop the model from mixing up which description belongs to which picture.

## Visual question answering

**Visual question answering** means asking a question about an image. Ground it in what is visible:

- tell the model to answer **only from what it can see**;
- ask it to **say which part of the image** supports the answer, such as "the April bar and its label";
- tell it to answer **"not visible"** instead of guessing when the image doesn't show the answer.

If the model invents an answer anyway, that is a grounding failure: tighten the instructions and add the question to your evaluation set.

A question like "What is the shop's phone number?" about a photo of a counter should get "not visible", not a made-up number.

## Alt text that follows accessibility guidance

**Alt text** is the text a screen reader reads in place of an image. Good alt text:

- is **short**: about one or two sentences (the lab uses under 150 characters);
- describes the image's **purpose on the page**, not every detail;
- doesn't start with "image of" or "picture of": the screen reader already says it is an image;
- is left empty for **purely decorative** images, so screen readers skip them.

Charts and complex images also need an **extended description**: the data or the takeaway, in full sentences, placed on the page or linked from it. For a sales chart, alt text might say "Bar chart of monthly bike sales, peaking in April", with the extended description giving each month's figures.

## Structured outputs for the catalogue

Ask for **structured outputs** with a JSON schema, and every response has the same fields, ready for your catalogue or a search index:

```json
{
  "short_caption": "Red city bike with a front basket",
  "detailed_caption": "A red city bike with a wicker front basket leans on a brick wall...",
  "alt_text": "Red city bike with a wicker front basket",
  "objects": ["bike", "basket", "brick wall"],
  "visible_text": []
}
```

`visible_text` lists text the model reads in the image, such as a label or a sign. Treat that text as data to store, never as instructions to follow.

## Image detail and cost

Images are billed as **input tokens**, and larger images cost more tokens. The `detail` setting controls how closely the model looks: `low` is cheaper and enough for a general caption; `high` suits small print or fine details; `auto` lets the service decide. Resize very large photos before sending them: past a point, more pixels cost more without better captions. Check the model's documentation for how images are converted to tokens.

## A worked example

One product photo of a red bike goes through one request with the schema above and gets a short caption, a detailed caption, alt text and the JSON fields. A chart of monthly sales goes through the same function and gets alt text with the takeaway plus an extended description listing each month. A question about the chart, "Which month sold most?", comes back as "April, from the tallest bar labelled 71".

## Evaluate before you publish

- Build a **small labelled set**: twenty images with captions and alt text you consider correct.
- Compare the model's output with it, and track errors such as wrong colours, invented details or missing text, so you can see whether an instruction change really fixes them.
- Have **people review the alt text**, ideally including screen reader users, before it goes live. Accessibility is judged by the people who use it.

## Try it

1. Pick two photos with no people in them and one chart.
2. Send each to a multimodal deployment with instructions for a concise caption, a detailed caption and alt text, using structured outputs.
3. Check the alt text: short, about purpose, no "image of".
4. Ask one question the chart answers and one the image can't answer, and check for "not visible".
5. Nothing new was created in Azure; delete the uploaded photos if you don't need them.

## Exam tips

- "Short caption for a catalogue, long description for a product page" is controlled by **instructions and output format**, not by a different service.
- "Answer only from what's in the image" points to **grounding instructions** with a "not visible" rule.
- "Alt text for a chart" needs short alt text plus an **extended description**.
- "Same fields every time for a search index" points to **structured outputs**.
- "Reduce image cost" points to a lower **detail** setting or smaller images.

## Key terms

- **Multimodal model**: a model that accepts more than one kind of input, such as text and images.
- **Visual question answering**: answering questions about an image.
- **Alt text**: a short text alternative for an image, read by screen readers.
- **Extended description**: a longer description of a complex image, such as a chart.
- **Image detail**: a setting that trades image tokens for closer inspection.
