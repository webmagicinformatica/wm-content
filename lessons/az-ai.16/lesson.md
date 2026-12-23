# Azure Content Understanding: analyzers, fields, confidence and grounding

An insurance company receives claims in three forms: PDF claim forms, photos of damaged cars, and recorded phone calls. Three kinds of content, and one need: the same structured record for every claim, with the policy number, the type of claim and a short description of the damage. Azure Content Understanding handles all of them with one idea: the **analyzer**.

## What Azure Content Understanding is

**Azure Content Understanding in Foundry Tools** uses generative AI to process **documents, images, audio and video** into an output format you define: **Markdown** for the content itself and **JSON** for the fields you ask for. It is part of the **Microsoft Foundry** resource, so you don't create a separate service. In the Foundry portal it sits under **Build** > **Services** > **Document Intelligence and Content Understanding**.

For fields that need a language model, Content Understanding uses **model deployments you bring**: a supported generative model and an embedding model in your Foundry resource. You pay for the analysis and for the tokens those models use.

## The analyzer

An **analyzer** is a saved definition of how content is processed. It has three parts:

- **Content extraction settings**: what to pull out of the raw content, such as text, layout or a transcript.
- **A field schema**: the named fields you want back, each with a type, a description and a method.
- **Model deployments**: the generative and embedding models it uses for fields.

You call an analyzer by its **analyzer ID**, for example `prebuilt-invoice` or an ID you choose for your own.

## Content extraction

Content extraction turns raw input into text and structure before any field is filled:

- **Documents**: **OCR** (reading text), **layout** (paragraphs, headings, tables), **selection marks**, **barcodes** and **formulas**.
- **Audio and video**: **transcription**, the speech as text with timestamps.
- **Segmentation**: splitting content into sections, such as the scenes of a video or the parts of a long document, so each can be analysed separately.

## Fields: extract, classify and generate

Each field in the schema is filled by one of three methods:

| Method | What it does | Example | Works on |
|---|---|---|---|
| **Extract** | Copies a value that is written in the content | the policy number on a form | Documents only |
| **Classify** | Picks one value from a list of categories you give | claim type: collision, theft or weather | Any content |
| **Generate** | Writes a new value from the content | a one-sentence summary of the damage | Any content |

Extract only works where values are written down, which is why it is for documents. A photo or a phone call has no "claim type" printed on it, so classify and generate are what make fields possible for images, audio and video.

## Confidence and grounding

Each field can come back with two extra pieces of information:

- a **confidence score** between 0 and 1: how sure the service is about the value;
- **grounding**: where in the source the value came from, such as a region on a page, so you can highlight it.

For a document, a field in the result looks roughly like this:

```json
"PolicyNumber": {
  "type": "string",
  "valueString": "PL-48213",
  "confidence": 0.97
}
```

Together these support a **human in the loop**: you choose a threshold, accept values above it automatically, and send values below it to a person, who sees the highlighted source and checks it quickly. Confidence and grounding are turned on by a setting in the analyzer; check the current documentation for which analyzers and field types support them.

## Prebuilt and custom analyzers

| Kind | Examples | Use it for |
|---|---|---|
| Content extraction | `prebuilt-read`, `prebuilt-layout` | Text only, or text with structure; no language model needed |
| Search (RAG) | `prebuilt-documentSearch`, `prebuilt-audioSearch`, `prebuilt-videoSearch` | Content and summaries ready for a search index |
| Domain | `prebuilt-invoice`, `prebuilt-receipt`, `prebuilt-idDocument`, `prebuilt-callCenter` | Common business documents and calls, with fields already defined |
| Base | `prebuilt-document`, `prebuilt-image`, `prebuilt-audio`, `prebuilt-video` | The starting point for a **custom analyzer** |

A **custom analyzer** starts from a base analyzer and adds your own field schema, for example a claim form with your company's fields.

## Analysis is asynchronous

Analysing a long PDF or an hour of video can take a while, so analysis is a **long-running operation**. You start a job, the service returns an operation to check, and you **poll** it until the result is ready. In the Python SDK, `begin_analyze` starts the job and returns a poller, and `poller.result()` waits for the result.

**Azure Document Intelligence** remains available for existing document-only solutions. For new work across documents, images, audio and video, Content Understanding is the service to choose.

## A worked example

The insurance company builds a custom analyzer for claim forms, based on `prebuilt-document`, with three fields:

- `PolicyNumber`: extract;
- `ClaimType`: classify, from collision, theft or weather;
- `DamageSummary`: generate, one sentence.

A second analyzer based on `prebuilt-image` classifies the damage in each photo, and one based on `prebuilt-audio` summarises each call. For one claim, `PolicyNumber` comes back as `PL-48213` with confidence 0.97 and a highlight on page 1, so it is accepted. `ClaimType` comes back as `weather` with a low confidence, so the claim goes to a reviewer, who sees the highlighted text and confirms it.

## Try it

1. In the Foundry portal, open **Build** > **Services** > **Document Intelligence and Content Understanding**.
2. Choose a prebuilt analyzer, such as the receipt analyzer, and run it on the sample file.
3. Open the result JSON and find one field, its value and its confidence score.
4. Nothing to clean up: running an analysis creates no resources, though each analysis is billed.

## Exam tips

- An **analyzer** = content extraction settings + a **field schema** + model deployments.
- **Extract** works on **documents only**; **classify** picks from categories; **generate** writes a value such as a summary.
- **Confidence** (0 to 1) and **grounding** (where the value came from) let low-confidence values go to a person.
- Prebuilt analyzers include `prebuilt-read`, `prebuilt-layout`, `prebuilt-invoice`, `prebuilt-receipt` and `prebuilt-videoSearch`; custom analyzers build on `prebuilt-document`, `-image`, `-audio` or `-video`.
- Analysis is **asynchronous**: start the job, then poll for the result.

## Key terms

- **Analyzer**: a definition of how content is processed and which fields are returned.
- **Field schema**: the named, typed fields an analyzer fills.
- **Confidence score**: a number from 0 to 1 showing how sure the service is about a value.
- **Grounding**: the location in the source that a value came from.
- **Long-running operation**: a job you start and then poll until its result is ready.
