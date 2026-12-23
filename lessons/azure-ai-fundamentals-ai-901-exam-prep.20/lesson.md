# Extracting from images, audio and video with Content Understanding

A training company has five hundred hours of recorded courses, a support line that records every call, and a warehouse that photographs every returned item. Nobody has time to watch, listen to or look at all of it. Azure Content Understanding can turn each photo, call and video into fields you can search, count and act on, using the same analyzer idea it uses for documents.

## Why media needs different field methods

In a document, values are written down: the total is printed on the receipt, so it can be **extracted**. A photo or a recording usually has no "category" or "summary" printed anywhere. That is why media analyzers rely on the other two field methods:

- **Classify**: choose one value from categories you define, such as `damaged` or `undamaged`, or `complaint`, `question` or `praise`.
- **Generate**: write a value from the content, such as a description, a summary or a list of action items.

**Extract** is supported for documents only.

## Images

An image analyzer is a custom analyzer built on the base **`prebuilt-image`** analyzer. It returns a **description** of the image and the fields you define. For returned items in a warehouse, the schema might be:

| Field | Method | Example value |
|---|---|---|
| `ProductCategory` | classify: headphones, keyboard, monitor, other | `headphones` |
| `DefectPresent` | classify: yes or no | `yes` |
| `DefectDescription` | generate | "Cracked left ear cup" |

A **`prebuilt-imageSearch`** analyzer also exists for preparing images for a search index. Text in a photo, such as a label, can be read as part of the content.

## Audio

**`prebuilt-audioSearch`** **transcribes** a recording and writes a short **summary**, ready for a search index. The transcript can include **speaker labels**, so you can see who said what, with timestamps.

For your own needs, a custom analyzer on **`prebuilt-audio`** adds fields such as:

- `Topics` (generate): the main subjects of the call;
- `CallerSentiment` (classify): positive, neutral or negative;
- `ActionItems` (generate): what someone promised to do.

For contact centres there is **`prebuilt-callCenter`**, a domain analyzer with call-centre fields already defined; check the current documentation for its exact fields.

## Video

**`prebuilt-videoSearch`** splits a video into **segments**, and for each segment returns the **transcript**, **key frames** (representative still images) and a **summary**. A custom analyzer on **`prebuilt-video`** can add your own fields per segment, such as a scene description or a classify field for the type of scene ("demonstration", "talking head", "slides").

Segments are what make long videos useful. Instead of one summary for an hour, you get a timeline: from 00:00 to 02:10, an introduction; from 02:10 to 05:45, the trainer fits the safety guard. A learner or a search app can jump straight to the right moment.

## Where the results go

The JSON and Markdown from media analysis usually feed one of three places:

- **Search (RAG) indexes**: transcripts, descriptions and summaries become content that an agent or search app can retrieve and cite. RAG (retrieval-augmented generation) means a model answers from content it retrieves first.
- **Dashboards**: sentiment and topic fields from thousands of calls, counted and charted.
- **Workflows**: a `DefectPresent: yes` photo opens a quality ticket; a negative call goes to a supervisor.

## Cost and limits

Media analysis is heavier than reading a document. Fields that classify or generate use the **model deployments** the analyzer is configured with, so you pay for content extraction (such as minutes of audio or video) and for the model's tokens. Supported file types, maximum file sizes and maximum lengths differ for images, audio and video, and they change over time: check the current documentation and pricing page before you analyse large volumes. Test on a few files first.

## A worked example

The support line uses a custom analyzer on `prebuilt-audio` with `Topics`, `CallerSentiment` and `ActionItems`. For one recording, the result contains a transcript with two speakers (the agent and the caller), and these fields:

```json
{
  "Topics": ["late delivery", "refund"],
  "CallerSentiment": "negative",
  "ActionItems": ["Agent will email a refund confirmation today"]
}
```

A workflow sends every negative call with a refund topic to a supervisor, and a dashboard counts topics per week. The same pattern on `prebuilt-videoSearch` gives the training company a segment-by-segment index of its courses.

## Try it

1. In the Foundry portal, open **Build** > **Services** > **Document Intelligence and Content Understanding**.
2. Look through the analyzer categories for the audio and video analyzers, and open one that offers a sample.
3. Run it on the sample and find the transcript, a summary and, for video, the segments with their start and end times.
4. Nothing to clean up: analyses create no resources, but media analysis is billed by length, so keep tests short.

## Exam tips

- Images: an analyzer based on **`prebuilt-image`** returns a description plus your **classify** and **generate** fields.
- Audio: **`prebuilt-audioSearch`** transcribes and summarises; **`prebuilt-callCenter`** is for calls.
- Video: **`prebuilt-videoSearch`** gives **segments** with transcript, key frames and per-segment summaries.
- **Extract** is for documents only; media fields use **classify** and **generate**.
- Results often feed a **RAG** search index, a dashboard or a workflow.

## Key terms

- **Segment**: a section of a video with its own start and end time, transcript and summary.
- **Key frame**: a still image chosen to represent a segment.
- **Speaker labels**: tags in a transcript that show who was speaking.
- **RAG**: retrieval-augmented generation, where a model answers from content it retrieves first.
