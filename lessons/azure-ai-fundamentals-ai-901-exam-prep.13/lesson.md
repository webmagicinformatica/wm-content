# A lightweight text analysis app in Python

You found an old computer with a label in a language you don't read, and the box held an invoice with someone's name, address and phone number on it. You want a small script that tells you the label's language, and gives you a copy of the invoice you can safely share. With Azure Language in Foundry Tools and about twenty lines of Python, that's `analyze.py`.

## What you need

- **Python 3.10 or later** (Azure Cloud Shell has it).
- The package **`azure-ai-textanalytics`**, the Python SDK for Azure Language.
- Your Foundry resource's **Language endpoint**, which looks like `https://<resource>.cognitiveservices.azure.com/`, and a **key**. Both are on the **Code** tab of the Language playground (**Build** > **Services** > **Language**).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install azure-ai-textanalytics
export LANGUAGE_ENDPOINT="https://<resource>.cognitiveservices.azure.com/"
export LANGUAGE_KEY="<your-key>"
```

The endpoint is only an address, but the key is a secret: anyone who holds it can call the service, and you pay for those calls. Keep the key in an **environment variable**, never in the code. For local development you can put both values in a `.env` file and load them with `python-dotenv` (`load_dotenv()`), as long as that file is never committed or shared. Azure Language also accepts a Microsoft Entra ID credential instead of a key when your identity has a suitable role; check the current documentation for the role to assign.

## The client

```python
import os
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

client = TextAnalyticsClient(
    endpoint=os.environ["LANGUAGE_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["LANGUAGE_KEY"]),
)
```

`TextAnalyticsClient` takes the endpoint and a credential. Every method takes a **list of documents** (strings), so you can analyse many texts in one call, and returns one result per document, in the same order.

## Detect the language

```python
label = "CPC 464\nHergestellt in Korea\nSCHNEIDER RUNDFUNKWERKE AG\nBundesrepublik Deutschland"
doc = client.detect_language([label])[0]
if not doc.is_error:
    lang = doc.primary_language
    print(lang.name, lang.iso6391_name, lang.confidence_score)
```

`primary_language` holds the **name** (`German`), the two-letter **ISO 639-1 code** (`de`) and a **confidence score** between 0 and 1. Expect something like `German de 1.0`.

## Detect and redact PII

```python
invoice = ("Customer: Margaret Ellis, 128 High Street, Reading, Berkshire RG1 2AB. "
           "Telephone: 021 685 4215")
doc = client.recognize_pii_entities([invoice], language="en")[0]
if not doc.is_error:
    print(doc.redacted_text)
    for entity in doc.entities:
        print(entity.text, entity.category, entity.confidence_score)
```

The `language="en"` argument tells the service which language the documents are in, which helps it analyse them correctly.

- **`redacted_text`** is the input with every detected value replaced by asterisks of the same length.
- **`entities`** lists each item found, with its **text**, **category** (for example `Person`, `Address`, `PhoneNumber`) and **confidence score**. Each entity also has an offset and length, so you can find it in the original.

Check **`doc.is_error`** for each result. One bad document (for example, an empty string) returns an error result for that document only; the others still succeed.

## Add a summary from a model

Azure Language detects and redacts; a model can write. Send the **redacted** text to your model deployment through the Responses API, so personal data never reaches the model:

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
openai_client = project.get_openai_client()
summary = openai_client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="Summarise the text in one sentence.",
    input=doc.redacted_text,
)
print(summary.output_text)
```

This needs `pip install "azure-ai-projects>=2.3.0" azure-identity openai`, the project endpoint and your deployment name. The project endpoint uses Microsoft Entra ID, which `DefaultAzureCredential` provides in Cloud Shell.

## A worked run

Put together, `analyze.py` prints three things. First a line such as `German de 1.0` for the label. Then the invoice with the customer's name, street address and phone number replaced by asterisks. Then one line per entity, for example `Margaret Ellis Person 0.99`, followed by the address and the phone number with their categories and scores (your scores may differ). If you add the model step, a one-sentence summary of the redacted invoice follows.

## Common errors

| Symptom | Likely cause |
|---|---|
| 401 or "access denied" | wrong key, or a key from another resource |
| connection or 404 errors | wrong endpoint; use the Language endpoint from the Code tab |
| `KeyError: 'LANGUAGE_KEY'` | the environment variable isn't set in this shell |
| a result with `is_error` | that one document was empty or too long |

## The same shape for any task

Every Azure Language task follows this pattern: create the client, send a list of documents, loop over the results, check `is_error`, and read the fields. Only the method and the field names change, for example `recognize_entities` for named entities.

## Try it

1. In Cloud Shell, create a virtual environment, install `azure-ai-textanalytics` and export the endpoint and key.
2. Save the client, language detection and PII code as `analyze.py` and run `python3 analyze.py`.
3. Check that it prints `German`, `de` and a confidence score, then the invoice with the name, address and phone number masked.
4. Clean up: run `unset LANGUAGE_KEY` when you finish. Nothing new was created in Azure.

## Exam tips

- `TextAnalyticsClient(endpoint, AzureKeyCredential(key))` connects to Azure Language; the endpoint is the resource's `cognitiveservices.azure.com` endpoint.
- `detect_language` returns `primary_language` with `name`, `iso6391_name` and `confidence_score`.
- `recognize_pii_entities` returns `redacted_text` and `entities` with `text`, `category` and `confidence_score`.
- Check `is_error` for each document, and keep the key out of the code.

## Key terms

- **azure-ai-textanalytics**: the Python SDK for Azure Language text analysis.
- **TextAnalyticsClient**: the client class that calls Azure Language.
- **AzureKeyCredential**: a credential object that holds a key.
- **ISO 639-1 code**: a two-letter language code, such as `de` for German.
- **is_error**: a flag on each result that shows whether that document failed.
