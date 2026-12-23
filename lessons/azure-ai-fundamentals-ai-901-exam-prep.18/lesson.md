# Information extraction: from text, documents, images, audio and video

An accounts team receives two hundred supplier receipts a week, as phone photos and PDFs. Someone opens each one and types the merchant, the date and the total into a spreadsheet. Down the corridor, a support centre records every customer call, and nobody ever listens to the recordings again. The information is all there, but not in a form an app can use. **Information extraction** is the AI workload that fixes this.

## What information extraction is

Most business content is **unstructured**: photos, scanned forms, PDFs, call recordings and videos. It has no fixed shape that a program can read. Information extraction turns that content into **structured** output: named **fields** and **tables** with a type, such as a date, a number or a piece of text. The output is usually **JSON**, so an app can store it in a database, total it, search it or send it to the right person.

Typical values you extract are totals, dates, names, addresses, line items and summaries.

| Input | What you might extract |
|---|---|
| A receipt photo | merchant, date, total, line items |
| A product photo | product category, whether a defect is visible, text on the label |
| A call recording | transcript, speakers, summary, topics, sentiment |
| A training video | segments, transcript, scene descriptions, a summary per segment |

## Documents and forms: three layers

Extraction from documents usually works in three layers, each building on the one before.

1. **OCR** (optical character recognition) reads the text: lines and words, printed or handwritten, from scans and photos.
2. **Layout analysis** finds the structure: paragraphs, headings, **tables** and **selection marks** (the ticked or empty boxes on a form).
3. **Field extraction** maps values to a **schema**: a list of the named fields you want, each with a type. `MerchantName` is text, `TransactionDate` is a date, `Total` is a number, and `Items` is a list of line items.

OCR alone gives you the words "Total 18.40", but it doesn't know that 18.40 is the total. Field extraction does: it fills the `Total` field with the number 18.40.

## Images

Extraction from images covers three things:

- **reading text in photos**, such as a serial number on a label or a price on a shelf tag;
- **describing** what is shown, in a sentence;
- **classifying** the image into a category you define, or answering a yes-or-no question such as "is a defect visible?".

For a photo of a returned product, the output might be: category `headphones`, defect visible `yes`, label text `Model HX-200`.

## Audio

Extraction from audio starts with **transcription**: speech to text, often with **speaker labels** that show who said what. The transcript is then analysed to produce a **summary**, the main **topics**, the caller's **sentiment** and any **action items**. A support centre can then search a thousand calls for "refund" instead of listening to them.

## Video

Video combines pictures and sound. Extraction splits a video into **segments** (scenes or shots), picks **key frames**, transcribes the speech, **describes each scene** and writes a **summary per segment**. A learner can then jump straight to "the segment where the trainer fits the safety guard".

## Templates or AI that understands meaning

Older extraction tools used **rule-based templates**: "the invoice number is the value at this position" or "the value after the label *Invoice No.*". They work well for one fixed layout and break when a supplier changes theirs.

AI-based extraction applies the schema by **meaning**. "Invoice No.", "Invoice #" and an unlabelled number printed next to the invoice date can all fill the same `InvoiceNumber` field, even on a layout the system has never seen.

| Rule-based template | AI extraction |
|---|---|
| Fixed positions and exact labels | Reads what the content means |
| One template per layout | One schema for many layouts |
| Breaks when the layout changes | Copes with new layouts |
| Same output every time | Can be wrong, so each value has a confidence score |

Because an AI can misread a value, extraction results come with a **confidence score**, and values with a low score can go to a person to check.

## Where it fits among the workloads

- **Computer vision** includes OCR: "read the text in an image" is vision. "Put the total from each receipt into a field" is information extraction.
- **Text analysis** works on text you already have. Information extraction usually starts from documents or media and fills the fields of your schema.

In Microsoft Foundry, the Foundry Tool for this workload is **Azure Content Understanding in Foundry Tools**, which handles documents, images, audio and video. **Azure Document Intelligence** remains for existing document-only solutions.

## A worked example

The accounts team defines a receipt schema and sends each photo for extraction. For one receipt, the result looks like this:

```json
{
  "MerchantName": "Contoso Cafe",
  "TransactionDate": "2026-11-14",
  "Total": 18.40,
  "Items": [
    { "Description": "Coffee", "Amount": 3.20 },
    { "Description": "Sandwich", "Amount": 15.20 }
  ]
}
```

The app writes these values straight into the accounts system. A receipt from a new supplier with a different layout still fills the same fields, because the schema is applied by meaning, not by position.

## Try it

No Azure resources are needed for this one.

1. Take a real receipt and list the fields you would want an app to receive, with a type for each (text, date, number, list).
2. Mark which fields OCR alone could give you as plain text, and which need field extraction to label them.
3. Think of a recording you know, such as a meeting. Write three fields you'd want from it, for example a summary, the topics and the action items.
4. Nothing to clean up.

## Exam tips

- "Pull the total, date and merchant from receipts into fields" is **information extraction**, not just OCR.
- **OCR** reads the text; **layout** finds tables, paragraphs and selection marks; **field extraction** maps values to a **schema**.
- Audio: **transcription** first, then summary, topics, sentiment and speakers. Video: **segments**, key frames, transcript and per-segment summaries.
- AI extraction applies the schema **by meaning**, so differently labelled values can fill the same field; templates depend on fixed positions and labels.

## Key terms

- **Information extraction**: turning unstructured content into named fields and tables an app can use.
- **OCR**: optical character recognition, reading text from images and scans.
- **Layout analysis**: finding paragraphs, headings, tables and selection marks in a document.
- **Schema**: the list of named, typed fields you want to extract.
- **Segment**: a section of a video or recording, analysed on its own.
