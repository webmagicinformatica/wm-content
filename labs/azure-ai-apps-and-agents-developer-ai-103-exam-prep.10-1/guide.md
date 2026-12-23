# Lab: Build a text pipeline: structured extraction, PII redaction and translation

**Goal:** process three customer emails end to end: extract fields with your chat model and a strict JSON schema, redact personal data with Azure Language, translate a Spanish email with Azure Translator and with the chat model, and print one record per email.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 35 minutes. Azure Language and Azure Translator run on your Foundry resource and cost fractions of a cent for three short emails (the free monthly allowances may cover them); tokens cost a few cents.

**Before you start:** have the Foundry resource `ai103-xx-foundry` (your name), the chat deployment and the `~/ai103` virtual environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported. Run `source ~/ai103/bin/activate && mkdir -p ~/text && cd ~/text`.

## 1. Install the Language SDK and check your role

```bash
pip install --quiet azure-ai-textanalytics requests
export AI_ENDPOINT="https://ai103-xx-foundry.cognitiveservices.azure.com/"
```

Replace `ai103-xx-foundry` with your resource name. Azure Language and Translator use this `cognitiveservices.azure.com` endpoint of the same resource, not the project endpoint.

Calls with Microsoft Entra ID need a data role that covers Foundry Tools. If a call in this lab returns 401 or 403, give yourself **Cognitive Services User** on the resource and wait a few minutes:

```bash
AI_ID=$(az cognitiveservices account show -g rg-ai103-labs -n ai103-xx-foundry --query id -o tsv)
az role assignment create --assignee "$(az ad signed-in-user show --query id -o tsv)" \
  --role "Cognitive Services User" --scope "$AI_ID"
```

## 2. Create the sample emails

```bash
cat > emails.py <<'PY'
EMAILS = [
    {"id": "e1", "lang": "en", "text": "Hi, I'm Priya Nair. My new Trailblazer 500 arrived with a scratched frame and "
     "the rear derailleur doesn't shift. I'm really disappointed. Call me on +44 20 7946 0958 or reply to "
     "priya.nair@example.com. Order A1003."},
    {"id": "e2", "lang": "en", "text": "Hello, this is Tom Becker. Could you tell me if the City Glide helmet comes in "
     "size L, and whether you have a lock that fits the Urban 3 rack? Thanks, Tom (tom.becker@example.net)."},
    {"id": "e3", "lang": "es", "text": "Hola, soy Lucía Gómez. Compré una bicicleta eléctrica E-Ride 2 hace dos meses y "
     "la batería ya no carga. Quiero saber si está en garantía. Mi teléfono es +34 912 345 678. Pedido A1001."},
]
PY
```

The names, phone numbers and addresses are invented. The UK number is in a range reserved for drama and the email domains are reserved for examples; don't replace them with real people's details.

## 3. Extract fields with a strict schema

```bash
cat > extract.py <<'PY'
import json, os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()).get_openai_client()

SCHEMA = {"type": "json_schema", "name": "email_fields", "strict": True, "schema": {
    "type": "object", "additionalProperties": False,
    "required": ["category", "sentiment", "tone", "products", "summary"],
    "properties": {
        "category": {"type": "string", "enum": ["complaint", "product_question", "warranty", "other"]},
        "sentiment": {"type": "string", "enum": ["positive", "neutral", "negative", "mixed"]},
        "tone": {"type": "string", "description": "one or two words, such as frustrated or polite"},
        "products": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string", "description": "English, at most 30 words"}}}}

def extract(text):
    response = openai.responses.create(
        model=os.environ["MODEL_DEPLOYMENT"],
        instructions="Extract fields from a bike shop customer email. Use only what the email says.",
        input=text, text={"format": SCHEMA})
    return json.loads(response.output_text)

if __name__ == "__main__":
    from emails import EMAILS
    for e in EMAILS:
        print(e["id"], extract(e["text"]))
PY
python extract.py
```

Expect `e1` as a negative complaint naming the Trailblazer 500, `e2` as a neutral product question with two products, and `e3` as a warranty question with an English summary even though the email is Spanish. The `enum` lists make the category and sentiment values predictable for code that routes on them.

## 4. Redact personal data with Azure Language

```bash
cat > redact.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.textanalytics import TextAnalyticsClient

language = TextAnalyticsClient(endpoint=os.environ["AI_ENDPOINT"], credential=DefaultAzureCredential())

def redact(text, lang):
    result = language.recognize_pii_entities([text], language=lang)[0]
    if result.is_error:
        raise RuntimeError(result.error)
    return result.redacted_text, [(e.text, e.category, round(e.confidence_score, 2)) for e in result.entities]

if __name__ == "__main__":
    from emails import EMAILS
    for e in EMAILS:
        text, entities = redact(e["text"], e["lang"])
        print(e["id"], text)
        for ent in entities:
            print("   ", ent)
PY
python redact.py
```

Expect names, phone numbers and email addresses replaced by asterisks, with categories such as `Person`, `PhoneNumber` and `Email` and a confidence score for each. Order ids are not personal data, so they stay. Redaction runs before translation and before anything is logged, so personal data doesn't spread to other systems.

## 5. Translate the Spanish email two ways

```bash
cat > translate.py <<'PY'
import os, requests
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

cred = DefaultAzureCredential()
openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=cred).get_openai_client()

def translator(text, to="en"):
    token = cred.get_token("https://cognitiveservices.azure.com/.default").token
    url = os.environ["AI_ENDPOINT"].rstrip("/") + "/translator/text/v3.0/translate"
    r = requests.post(url, params={"api-version": "3.0", "to": to},
                      headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                      json=[{"text": text}], timeout=30)
    r.raise_for_status()
    item = r.json()[0]
    return item["translations"][0]["text"], item.get("detectedLanguage", {}).get("language")

GLOSSARY = "bicicleta eléctrica = e-bike; pedido = order; garantía = warranty; batería = battery"

def model_translate(text):
    response = openai.responses.create(
        model=os.environ["MODEL_DEPLOYMENT"],
        instructions=f"Translate the customer's message into plain British English. Use this glossary: {GLOSSARY}. "
                     "Keep product names, order ids and asterisks unchanged. Output only the translation.",
        input=text)
    return response.output_text

if __name__ == "__main__":
    from emails import EMAILS
    from redact import redact
    spanish = next(e for e in EMAILS if e["lang"] == "es")
    redacted, _ = redact(spanish["text"], "es")
    print("Translator:", translator(redacted))
    print("Model:     ", model_translate(redacted))
PY
python translate.py
```

Expect two English translations of the redacted text. Translator also reports the detected language (`es`). Compare them: Translator is a dedicated service with predictable cost and 100+ languages; the model follows your glossary and style rules. Note one difference you see.

If the Translator call returns 401 even with the role, your resource may need the global endpoint with a key: that's described on the Translator authentication page in Microsoft Learn. Keep keys in environment variables or Key Vault, never in code.

## 6. Combine into one record per email

```bash
cat > pipeline.py <<'PY'
import json
from emails import EMAILS
from extract import extract
from redact import redact
from translate import translator

for e in EMAILS:
    redacted, entities = redact(e["text"], e["lang"])
    record = {"id": e["id"], **extract(redacted), "redacted_text": redacted,
              "pii_categories": sorted({c for _, c, _ in entities})}
    if e["lang"] != "en":
        record["translation_en"] = translator(redacted)[0]
    print(json.dumps(record, ensure_ascii=False, indent=2))
PY
python pipeline.py
```

The pipeline sends only redacted text to the chat model, which is a good default when the model doesn't need the personal data to do its job.

## Check your work

You're done when `pipeline.py` prints three records with valid JSON fields, redacted text with names, emails and phone numbers replaced, and an English translation for the Spanish email, and `translate.py` has shown you two translations to compare.

## Clean up

Nothing new to delete: Azure Language and Translator are part of your Foundry resource. Remove the folder with `rm -rf ~/text` if you want to.
