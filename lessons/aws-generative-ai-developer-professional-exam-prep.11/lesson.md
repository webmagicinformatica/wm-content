# Multimodal pipelines: images, audio, video and documents with Bedrock Data Automation

An insurance claims inbox receives scanned claim forms as PDFs, photos of damaged cars, recorded phone calls and spreadsheets of repair costs. A text-only prompt can't use any of them as they arrive. Some can go straight to a multimodal model; others need to be turned into text or structured fields first. A good pipeline sends each file type down the right lane and stores the results in one place.

## Lane 1: send it straight to a multimodal model

Multimodal models on Amazon Bedrock, such as Amazon Nova 2 Lite and Anthropic Claude models, accept more than text. With the **Converse API** you add content blocks to a user message:

- an **image** block with a `format` (`png`, `jpeg`, `gif` or `webp`) and the bytes;
- a **document** block with a `format` (for example `pdf`, `docx`, `csv` or `txt`), a `name` and the bytes;
- a **video** block for models that support video, often read from an Amazon S3 location.

This is the simplest lane: one call, no extra services. Images and documents use many input tokens, so they cost more than the same question in text. Check each model's supported formats and size limits in the documentation.

## Lane 2: Amazon Bedrock Data Automation

**Amazon Bedrock Data Automation (BDA)** turns unstructured content into structured output, with no prompt to write:

- **Standard output** gives common results for each modality: for documents, text, layout and tables; for images, a summary and detected content; for audio, a transcript and summary; for video, chapter summaries and scene details.
- **Custom output** uses **blueprints**: you name the fields you want, such as `claim_number`, `policy_holder` and `damage_amount`, with a description of each. BDA extracts those fields from documents and images that match. You can start from sample blueprints for common document types.
- A **project** groups your standard and custom output settings, so every application calls the same configuration.

You start BDA jobs asynchronously on files in Amazon S3, and results are written back to S3 as JSON. BDA can also be the parser for an Amazon Bedrock knowledge base, for visually rich documents.

## Lane 3: purpose-built AI services

- **Amazon Transcribe** turns speech into text, with speaker labels, before a model summarises the call.
- **Amazon Textract** extracts text, **forms** (key-value pairs) and **tables** from scanned documents with `AnalyzeDocument`.
- **Amazon Rekognition** returns labels, text and moderation results for images and video.

Choose these when you need one specific, well-defined output at scale, such as every table from ten thousand scanned forms.

## Lane 4: heavy custom processing

**SageMaker Processing jobs** run your own container or script on managed instances, for transformations that don't fit in a Lambda function, such as converting a large archive of audio formats or running an open-source OCR model over millions of pages.

## Tabular data

Models read tables best as text:

- **Small tables**: convert to Markdown or CSV text and put them in the prompt.
- **Large or changing tables**: keep the data in a database and let the model **write the query**. Amazon Bedrock Knowledge Bases can turn natural-language questions into SQL for structured data stores such as Amazon Redshift.

Don't paste a 50,000-row spreadsheet into a prompt: it wastes tokens and the model will miss rows.

## Orchestration with AWS Step Functions

**AWS Step Functions** ties the lanes together. A typical workflow:

1. An object lands in Amazon S3 and an Amazon EventBridge rule starts the workflow.
2. A **Choice** state checks the file type.
3. Each branch processes its type: BDA for claim forms, Transcribe for calls, a Converse call for photos, a Lambda converter for spreadsheets. A **Map** state processes many files in parallel.
4. A final step merges the results into one JSON record per claim and stores it in Amazon S3.

Step Functions gives you retries, error handling and a visual history of every run.

## Worked example

The photo lane calls Converse with an image and a PDF policy document:

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")

with open("car.jpg", "rb") as f:
    photo = f.read()
with open("policy.pdf", "rb") as f:
    policy = f.read()

response = client.converse(
    modelId="<inference-profile-id>",
    messages=[{
        "role": "user",
        "content": [
            {"image": {"format": "jpeg", "source": {"bytes": photo}}},
            {"document": {"format": "pdf", "name": "Motor policy", "source": {"bytes": policy}}},
            {"text": "Describe the damage in the photo in one sentence. Does the policy cover windscreen damage?"},
        ],
    }],
)
print(response["output"]["message"]["content"][0]["text"])
print(response["usage"])
```

boto3 sends the raw bytes; you don't base64-encode them yourself. The document `name` may only use letters, numbers, spaces, hyphens, parentheses and square brackets. The `usage` shows far more input tokens than a text-only question.

## Try it

1. Open **Amazon Bedrock** in the console and choose **Data Automation** (labels may differ).
2. Open the demo or sample page, upload a sample document and look at the standard output: text, tables and summary.
3. Open the blueprint list and read how a sample blueprint defines its fields.
4. Clean up: if you created a project or blueprint, delete it. Demo runs keep no resources.

## Exam tips

- "Extract named fields from many document types without writing prompts" points to **Bedrock Data Automation** with a **blueprint**.
- "Ask a question about one image or PDF" points to a **multimodal model** through Converse content blocks.
- "Tables and key-value pairs from scanned forms" points to **Amazon Textract**; "call recordings" points to **Amazon Transcribe** first.
- "Route each file type, retry failures and merge results" points to **AWS Step Functions**.
- Large tables belong in a database with **natural language to SQL**, not in the prompt.

## Key terms

- **Multimodal model**: a model that accepts more than text, such as images, documents or video.
- **Content block**: one part of a Converse message: text, image, document or video.
- **Blueprint**: a BDA definition of the fields to extract.
- **BDA project**: a saved group of BDA output settings.
- **Choice and Map states**: Step Functions states for branching and for parallel processing.
