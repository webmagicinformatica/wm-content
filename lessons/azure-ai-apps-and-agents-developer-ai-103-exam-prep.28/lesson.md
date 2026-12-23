# Visual understanding with Content Understanding: image and video analyzers, segments and modes

The bike shop has two piles of visual content. Returned bikes arrive with inspection photos that someone has to label: what product is it, is it damaged, and how? And the workshop has forty training videos that staff can't search, so nobody finds the two minutes on adjusting disc brakes. **Azure Content Understanding** in Foundry Tools turns both into structured data: fields for each photo, and timed, described segments for each video.

## Analyzers

Content Understanding is part of your Microsoft Foundry resource. Its unit of work is an **analyzer**: a reusable configuration that says what kind of content to process, what to extract and how to structure the output. You start from a **base analyzer** and add your own **fields**:

- `prebuilt-image` for images;
- `prebuilt-video` for video;
- `prebuilt-document` and `prebuilt-audio` for the other content types.

There are also ready-made **RAG analyzers**, such as `prebuilt-imageSearch` and `prebuilt-videoSearch`, that produce content designed for search indexes and agents.

## Image analyzers with your own fields

Each field has a **type**, a **description** and a **method**:

- **classify**: choose one value from a fixed list (`enum`), such as the product type, or damage yes or no;
- **generate**: write a value from the content, such as a one-sentence damage description.

The **extract** method, which copies a value exactly as it appears, applies to documents. The description of each field works as a small prompt, so write it as clearly as an instruction.

```json
{
  "description": "Inspection photos of returned bikes and accessories",
  "baseAnalyzerId": "prebuilt-image",
  "fieldSchema": {
    "fields": {
      "ProductType": {"type": "string", "method": "classify",
                      "enum": ["city bike", "mountain bike", "helmet", "accessory", "other"],
                      "description": "The main product shown in the photo"},
      "Damaged": {"type": "string", "method": "classify", "enum": ["yes", "no"],
                  "description": "Is visible damage present, such as scratches, dents or broken parts?"},
      "DamageDescription": {"type": "string", "method": "generate",
                            "description": "One sentence describing visible damage, or 'none'"}
    }
  }
}
```

You create the analyzer with a `PUT` to `/contentunderstanding/analyzers/{analyzerId}?api-version=2025-11-01` (the GA API version), or in Content Understanding Studio. An analyzer also names the completion model it uses; check the supported models list in the documentation.

**Confidence scores** and **source locations** for fields (`estimateFieldSourceAndConfidence`) are supported for document analyzers. Check the current documentation for what image and video analyzers return.

## Video analysis

`prebuilt-video` and `prebuilt-videoSearch` process a video in one pass:

- **transcribe** the speech;
- detect **shot boundaries** and pick **key frames**;
- split the video into **segments**, each with a **start and end time** and a generated **description**.

That output is ready for a search index: a learner asks "how do I adjust disc brakes?" and gets the segment from 12:40 to 14:55, not a 30-minute video.

You can add **custom fields** to a video analyzer, such as scene type or "brand visible", and they are filled in for the segments.

## Segmentation

**Segmentation** splits content into logical parts before fields are extracted. You turn it on with **`enableSegment`** and describe the categories in **`contentCategories`**. Each category's **description** guides where boundaries fall. For video, boundaries follow visual cues such as shot changes and scene transitions, and only one content category is supported. For documents, segmentation can split a mixed file, such as invoices and receipts in one PDF, and route each part to its own analyzer. Without segmentation, a document is classified as one whole unit and routed as a single piece.

## Modes

| Mode | What it does |
|---|---|
| **Standard (single-task)** | One file, one schema, one pass. The default, and the GA behaviour. |
| **Pro mode** (the exam's term) | An earlier preview that reasoned in several steps across multiple input files and reference data, for example checking an invoice against a contract. |
| **Agentic mode** (`2026-06-01-preview`) | Pro mode's successor for **document** analyzers: `config.workflow` set to `"agentic"` reasons over the evidence for calculations and validation. The initial preview supports one input file per request, costs more and takes longer. |

Use standard analyzers for most image and video work. Reach for pro or agentic processing when the answer needs reasoning across evidence, not just reading.

## Calling an analyzer

```python
import os
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput
from azure.identity import DefaultAzureCredential

client = ContentUnderstandingClient(endpoint=os.environ["CONTENTUNDERSTANDING_ENDPOINT"],
                                    credential=DefaultAzureCredential())
poller = client.begin_analyze(analyzer_id="prebuilt-videoSearch",
                              inputs=[AnalysisInput(url=os.environ["VIDEO_URL"])])
result = poller.result()
for content in result.contents:
    print(content.markdown)
    print({name: field.value for name, field in (content.fields or {}).items()})
```

`begin_analyze` starts an asynchronous operation; `poller.result()` waits for it. Each content item has **Markdown** you can index or pass to a model, and **fields** with your structured values.

## Uses

- **Media asset tagging**: product type, colours and scene descriptions for a media library.
- **Inspection photos**: damage classification feeding a returns workflow.
- **Training video indexes**: timed segments in a search index that an agent can cite.

## Try it

1. In Content Understanding Studio or the Foundry portal, try `prebuilt-videoSearch` on a short video you own, and read the segments.
2. Create an image analyzer from `prebuilt-image` with one classify and one generate field.
3. Analyse three photos and compare the field values with what you see.
4. Clean up: delete the custom analyzer if you don't need it.

## Exam tips

- "Label photos with a fixed category" points to a **classify** field with an `enum`; "write a description" points to **generate**.
- "Find the moment in a video where something happens" points to **video segments** with timestamps from `prebuilt-video` or `prebuilt-videoSearch`.
- "Split content into logical parts before extraction" points to **`enableSegment`** with content categories.
- "Reason across several files and reference data" is **pro mode**, now **agentic mode** in preview; one file and one schema is **standard**.

## Key terms

- **Analyzer**: a reusable configuration for what to extract and how to format it.
- **Base analyzer**: a prebuilt analyzer, such as `prebuilt-image`, that custom analyzers extend.
- **Segment**: a timed or logical part of content, with its own description and fields.
- **Key frame**: a representative frame chosen from a shot.
- **Agentic mode**: a preview workflow that reasons over evidence in several steps.
