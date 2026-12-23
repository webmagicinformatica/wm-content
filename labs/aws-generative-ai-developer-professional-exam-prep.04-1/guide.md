# Lab: Send an image and a PDF to a multimodal model

**Goal:** send an image and a PDF to a multimodal model with the Converse API, run Amazon Comprehend on the model's answer, and see how much more input an image or a document costs than plain text.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 15 minutes. Four short model calls and one Comprehend call cost a fraction of a cent; check the current Amazon Bedrock and Amazon Comprehend pricing pages. Nothing is left running.

**Before you start:** set the console Region to **US East (N. Virginia)** and open **AWS CloudShell** from the console toolbar. Set the model ID (environment variables are lost when CloudShell restarts). Use the inference profile ID of **Amazon Nova 2 Lite** (or another low-cost model that accepts images and documents), copied from **Amazon Bedrock > Cross-Region inference**:

```bash
export MODEL_ID="<inference-profile-id>"
```

Your identity needs `bedrock:InvokeModel` for the model and `comprehend:DetectEntities`.

## 1. Get an image and a one-page PDF into CloudShell

1. On your computer, download a small public-domain photo (under 1 MB, JPEG or PNG), for example from Wikimedia Commons, choosing an image marked as public domain. Rename it `photo.jpg` (or `photo.png`).
2. In CloudShell, choose **Actions > Upload file**, select the photo and choose **Upload**. The file lands in your home directory.
3. Create a one-page PDF with a short script. Run `nano make_pdf.py`, paste the code below, save with **Ctrl+O**, **Enter** and exit with **Ctrl+X**:

```python
lines = [
    "Tea Shop Opening Plan",
    "1. Open the shop in Pune on 1 March with ten tea varieties.",
    "2. Offer a free tasting session every Saturday morning.",
    "3. Sell loose-leaf tea online from the second month.",
    "4. Hire two staff members trained in tea brewing.",
]
text = "BT /F1 14 Tf 72 720 Td 20 TL " + " ".join(
    "(" + l.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") + ") Tj T*" for l in lines
) + " ET"
objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
    f"<< /Length {len(text)} >>\nstream\n{text}\nendstream",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
]
out = "%PDF-1.4\n"
offsets = []
for i, obj in enumerate(objects, start=1):
    offsets.append(len(out))
    out += f"{i} 0 obj\n{obj}\nendobj\n"
xref = len(out)
out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
out += "".join(f"{o:010d} 00000 n \n" for o in offsets)
out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
with open("plan.pdf", "w", encoding="latin-1") as f:
    f.write(out)
print("wrote plan.pdf,", len(out), "bytes")
```

4. Run it and check both files are there:

```bash
python3 make_pdf.py
ls -l photo.* plan.pdf
```

You should see `wrote plan.pdf` and both files listed with their sizes.

## 2. Send the image as an image content block

1. Run `nano multimodal.py` and paste:

```python
import os
import sys
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = os.environ["MODEL_ID"]


def ask(content):
    response = client.converse(
        modelId=MODEL_ID,
        messages=[{"role": "user", "content": content}],
        inferenceConfig={"maxTokens": 300, "temperature": 0.2},
    )
    text = response["output"]["message"]["content"][0]["text"]
    return text, response["usage"]["inputTokens"]


mode = sys.argv[1]

if mode == "image":
    path = sys.argv[2]
    fmt = "png" if path.lower().endswith(".png") else "jpeg"
    with open(path, "rb") as f:
        content = [
            {"image": {"format": fmt, "source": {"bytes": f.read()}}},
            {"text": "Describe this image in one sentence."},
        ]
elif mode == "pdf":
    with open("plan.pdf", "rb") as f:
        content = [
            {"document": {"format": "pdf", "name": "Tea shop plan", "source": {"bytes": f.read()}}},
            {"text": "List three key points from this document as short bullet points."},
        ]
else:
    content = [{"text": "Describe a tea shop in one sentence."}]

answer, input_tokens = ask(content)
print(answer)
print(f"input tokens: {input_tokens}")
with open(f"answer_{mode}.txt", "w") as out:
    out.write(answer)
```

2. Save, exit and run it with your photo's file name:

```bash
python3 multimodal.py image photo.jpg
```

You should see one sentence that describes your photo, then a line such as `input tokens: ...` with a number well above what a short text question uses. boto3 sends the raw bytes; you don't base64-encode the image yourself.

If you get a `ValidationException` about the model not supporting images, pick another multimodal model in the Bedrock model catalog and update `MODEL_ID`.

## 3. Send the PDF as a document content block

```bash
python3 multimodal.py pdf
```

You should see three bullet points taken from the plan, such as opening in Pune with ten tea varieties, free Saturday tastings and online sales. The document block needs a `name`; it may only contain letters, numbers, spaces, hyphens, parentheses and square brackets, which is why the name is `Tea shop plan` and not `plan.pdf`.

## 4. Find entities in the answer with Amazon Comprehend

Run Comprehend on the model's PDF answer with the AWS CLI:

```bash
aws comprehend detect-entities \
  --language-code en \
  --text "$(cat answer_pdf.txt)" \
  --query 'Entities[].[Type,Text,Score]' \
  --output table
```

You should see a table of entities, for example `LOCATION` for Pune, `DATE` for 1 March or Saturday and `QUANTITY` for ten varieties. This is the kind of step you would use to check or tag a model's answer before passing it on.

Optional, in the console: open **Amazon Comprehend > Real-time analysis**, paste the same answer and choose **Analyze** to see the entities highlighted.

## 5. Compare input token counts

Run the text-only call:

```bash
python3 multimodal.py text
```

Write down the three `input tokens` values: image, PDF and text. The text-only call should use far fewer input tokens than the image and PDF calls. Images and documents are converted to many tokens, so they cost more per call; that is worth knowing before you send every page of a large document.

## Check your work

- The model describes your image in one sentence.
- The model lists three points from the PDF.
- Comprehend returns entities from the model's answer.
- The image and document calls show higher input token counts than the text-only call.

## Clean up

Delete the downloaded and generated files from CloudShell. Nothing else was created:

```bash
rm -f photo.jpg photo.png plan.pdf make_pdf.py answer_*.txt
```

Keep `multimodal.py` if you want to reuse it in later labs, or delete it too with `rm multimodal.py`.
