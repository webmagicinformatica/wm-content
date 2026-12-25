# Vision for business documents: invoices, forms, screenshots and charts

A customer sends a photo of a tent with a snapped pole. Another sends a screenshot of an error at checkout. The accounts team scans fifty supplier invoices a week. Until recently, each of these needed a person, or a special-purpose tool for each kind of image. Now many language models can read images directly and return structured fields. They are useful, and they make specific, predictable mistakes.

## Models that see

Most frontier models from the large providers, and several open models, accept **images** (and often **PDFs**) as input alongside text. In Ollama, open vision models such as the Qwen VL family can run locally on a capable machine. Check each provider's documentation for which models accept which inputs, and the file types and size limits they support.

## Good business uses

- **Customer photos**: a damaged item, the wrong product, a label. "Is there visible damage? Which part?"
- **Screenshots**: an error message at checkout or in an app. The model reads the text and the context around it.
- **Scanned forms and invoices**: supplier, invoice number, dates, line items and totals.
- **Charts** in reports: read the values or summarise the trend, with care (see the limits below).

## How to send an image

In an OpenAI-compatible chat API, an image is one part of the message content, sent as a **base64 data URL** or as a **URL** the provider can fetch:

```python
import base64

img = base64.b64encode(open("damaged_tent.jpg", "rb").read()).decode()
messages = [{"role": "user", "content": [
    {"type": "text", "text": "Describe any visible damage. Reply as JSON: {\"damaged\": bool, \"part\": str, \"unreadable\": [str]}"},
    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img}"}},
]}]
```

Other providers' native APIs use a slightly different structure for the same idea.

**Image size and resolution matter.** Providers turn images into tokens, so a larger image usually costs more and takes longer. Too small, and fine print becomes unreadable. Resize to the smallest size at which the important text is still clear, and crop to the part that matters. Check your provider's documentation for how images are counted and resized.

**PDFs** can be sent as files to models that accept them, or converted to page images. For digital PDFs (made by software, with real text inside), extracting the text with a PDF library is often cheaper and more accurate than vision. Use vision for scans and photos.

## Prompting for vision

- Say **what to look at**: "the table in the lower half", "the total at the bottom right".
- Say **what to return**: ask for **structured output** with a schema, the same way you would for text.
- Ask the model to **mark fields it can't read** instead of guessing: an `unreadable` list or a `null` value with a reason.
- Keep one task per request when accuracy matters: read the invoice header, then the line items.

## Limits

Vision models make predictable mistakes:

- **Small text** and low-resolution scans;
- **Handwriting**;
- **Rotated or skewed** scans;
- **Dense tables** with many columns, where values shift between rows;
- **Numbers**: a 7 read as a 1, a missing decimal point.

So **check numbers in code**: line items must add up to the total, dates must be valid, the supplier must exist in your records. A model that returns "confidence: high" is not a check. Treat every extracted value as a claim to verify.

## Privacy

Images often contain more personal data than you expect: names and addresses on parcels, faces, card numbers in screenshots, other customers' details on a scanned page. **Redact or crop** before sending, keep only what the task needs, and check your provider's data handling terms for images, as you would for text.

## A worked example

Three inputs go into one vision model, each with its own schema:

| Input | Output fields | Flag |
|---|---|---|
| Photo of a tent | damaged: true, part: "pole" | confidence: high |
| Checkout screenshot | error_text: "Payment declined", step: "payment" | confidence: high |
| Scanned invoice | supplier, number, date, total: 18,400 | unreadable: ["line 3 quantity"] |

The first two go straight to the support flow. The invoice has an unreadable field, so it goes to a person to check.

## Try it

1. Take a photo of a printed receipt or a product label.
2. Send it to a vision-capable model with a prompt that asks for three named fields as JSON and an `unreadable` list.
3. Resize the image to a much smaller size and send it again. Compare what changes.
4. Check every number against the original by hand.
5. Delete the images when you're done if they contain personal details.

## Common mistakes

- Sending huge images when a crop would do.
- Using vision for digital PDFs whose text could be extracted directly.
- Trusting extracted numbers without checks in code.
- Letting the model guess unreadable fields.
- Sending photos with other people's personal data that the task doesn't need.

## Key terms

- **Vision model**: a model that accepts images as input.
- **Base64 data URL**: an image encoded as text inside the request.
- **Structured output**: a reply that follows a schema, such as JSON with named fields.
- **Redaction**: removing or hiding personal data before processing.
