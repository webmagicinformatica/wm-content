# A lightweight Content Understanding app in Python

Your expenses team likes what the Receipt analyzer shows in the Foundry portal, but nobody wants to upload two hundred receipts by hand. They want a script: give it a receipt, get back the merchant, the date and the total, and a warning when the service isn't sure. With the Content Understanding SDK for Python, that script, `extract.py`, is about twenty lines.

## What you need

- **Python 3.10 or later** (Azure Cloud Shell has it) and a virtual environment.
- The packages **`azure-ai-contentunderstanding`** (the SDK) and **`azure-identity`** (for Microsoft Entra ID sign-in).
- Your Foundry resource's **endpoint**, which looks like `https://<resource>.services.ai.azure.com/`. The **Code** tab of an analyzer in the portal shows it, together with the analyzer ID and the API version.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install azure-ai-contentunderstanding azure-identity
export AZURE_CONTENT_UNDERSTANDING_ENDPOINT="https://<resource>.services.ai.azure.com/"
```

The portal's sample may install with `--pre` and set a preview API version, to try preview features. For production, the generally available API and the stable package are the usual choice; check the current documentation for versions.

## Connect

```python
import os
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential

key = os.environ.get("CONTENT_UNDERSTANDING_KEY")
credential = AzureKeyCredential(key) if key else DefaultAzureCredential()
client = ContentUnderstandingClient(
    endpoint=os.environ["AZURE_CONTENT_UNDERSTANDING_ENDPOINT"],
    credential=credential,
)
```

`ContentUnderstandingClient` takes the endpoint and a credential. Content Understanding is a Foundry Tool, so it accepts either a **key** (`AzureKeyCredential`) or **Microsoft Entra ID** (`DefaultAzureCredential`). The code above uses a key if you've set one and Entra ID otherwise, which is what the portal's sample does. In Cloud Shell, `DefaultAzureCredential` uses your signed-in Azure CLI account.

## Start the analysis and wait

```python
poller = client.begin_analyze(
    analyzer_id="prebuilt-receipt",
    inputs=[AnalysisInput(url=os.environ["FILE_URL"])],
)
result = poller.result()
```

- **`begin_analyze`** starts a **long-running operation** and returns straight away with a **poller**. The name starts with `begin_`, which is the Azure SDK convention for operations you wait on.
- **`poller.result()`** waits, polling the service until the analysis finishes, then returns the result.
- **`inputs`** is a list of `AnalysisInput` objects. Here the file is at a public URL; the service downloads it.

## Read the result

The result holds a list of **contents**, one per analysed input. Each has **`markdown`** (the text) and **`fields`** (the named values). The simplest way to read them is to convert the result into plain JSON-style dictionaries with `as_dict()`:

```python
data = result.as_dict()
for content in data.get("contents", []):
    print(content.get("markdown", "")[:300])
    for name, field in (content.get("fields") or {}).items():
        value = next((v for k, v in field.items() if k.startswith("value")), None)
        confidence = field.get("confidence")
        flag = "  <-- check" if confidence is not None and confidence < 0.8 else ""
        print(f"{name}: {value} (confidence {confidence}){flag}")
```

Each field is a dictionary with a **`type`**, a value whose key depends on the type (`valueString` for text, `valueNumber` for a number, `valueDate` for a date, and so on) and a **`confidence`** score. The loop picks whichever value key is present, so it works for every field type. Lists and objects, such as receipt line items, print as nested data.

## Flag low-confidence values

The `flag` line marks any field whose confidence is below **0.8**. That's a common pattern for **human review**: values above the threshold go straight into the expenses system, and flagged ones go to a person. Choose the threshold from your own tests; 0.8 is only a starting point.

## Change the analyzer, not the code

The same code works for other content by changing only the analyzer ID and the input:

| Content | Analyzer ID |
|---|---|
| Plain text from a scan | `prebuilt-read` |
| An invoice | `prebuilt-invoice` |
| A call recording | `prebuilt-audioSearch` |
| A training video | `prebuilt-videoSearch` |
| Your own form | your custom analyzer's ID |

With `prebuilt-read` you get Markdown and no named fields, which is a quick way to see the difference between OCR and field extraction.

## A worked run

The team exports `FILE_URL` with a receipt image's address and runs `python3 extract.py`. The script waits a few seconds while the job runs, then prints the receipt's text followed by lines such as `MerchantName: Contoso (confidence 0.97)` and `Total: ...` with its own score. One faded field prints with `<-- check` at the end, and a person looks at it. Your exact fields and scores will differ.

## Common errors

| Symptom | Likely cause |
|---|---|
| 401 or 403 | wrong key, or your account lacks a role on the Foundry resource |
| 404 or a connection error | wrong endpoint; use the one from the analyzer's Code tab |
| an error about model deployments | the resource has no default models set for Content Understanding; set them in the portal (check the documentation) |
| `KeyError` | an environment variable isn't set in this shell |

## Try it

1. In Cloud Shell, create a virtual environment and install the two packages.
2. Export `AZURE_CONTENT_UNDERSTANDING_ENDPOINT` and `FILE_URL` (a public receipt image).
3. Save the three code blocks as `extract.py` and run it.
4. Change the analyzer ID to `prebuilt-read` and compare the output.
5. Clean up: run `deactivate` and delete the folder if you like. No Azure resources were created.

## Exam tips

- `ContentUnderstandingClient(endpoint, credential)` accepts a **key** or **Entra ID**.
- `begin_analyze(analyzer_id=..., inputs=[AnalysisInput(url=...)])` starts a **long-running operation**; `poller.result()` waits for it.
- The result's **contents** hold **markdown** and **fields**; each field has a type, a value and a **confidence**.
- Change the **analyzer ID** to analyse invoices, audio or video with the same code.

## Key terms

- **Poller**: an object that checks a long-running operation and returns its result.
- **AnalysisInput**: the SDK object that describes one input, such as a file URL.
- **Confidence threshold**: the score below which a value goes to a person.
