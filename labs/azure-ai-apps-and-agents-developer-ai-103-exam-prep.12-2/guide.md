# Lab: Extract invoice fields and Markdown with Content Understanding, then clean up everything

**Goal:** analyse an invoice with Azure Content Understanding: try the prebuilt invoice analyzer, build a custom analyzer with extract and classify fields, call it from Python, send low-confidence fields to a review list, and finally delete every resource the course created.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal and Azure Cloud Shell. About 35 minutes. Content Understanding bills per page for content extraction plus the tokens of the models it uses for fields: a few one-page analyses cost a few cents. The last step deletes everything, so charges stop.

**Before you start:** have your Foundry resource `ai103-xx-foundry` (your name), your chat and embedding deployments, and the `~/ai103` virtual environment. Run `source ~/ai103/bin/activate && mkdir -p ~/cu && cd ~/cu`. If a call returns 401 or 403, give yourself **Cognitive Services User** on the resource, as in the text pipeline lab.

The sample invoice is a public Microsoft sample: `https://raw.githubusercontent.com/Azure-Samples/cognitive-services-REST-api-samples/master/curl/form-recognizer/sample-invoice.pdf`. Open it in your browser and note the vendor, total and due date.

## 1. Try the prebuilt invoice analyzer

1. In the Foundry portal, open your project and find **Content Understanding** (under **Build** or in the Foundry Tools list; it can also open in Content Understanding Studio).
2. If it asks for **default model deployments**, choose your chat deployment for completion and your embedding deployment for embeddings, and save. Content Understanding uses your own deployments for field extraction, so their guardrails and quotas apply. If your chat model isn't in its supported list, the page says so: deploy one it lists (for example gpt-5.4-mini; gpt-4.1 models are closed to new subscriptions) and choose that.
3. Choose the prebuilt **invoice** analyzer, upload the sample invoice (download it first) and run it.
4. Look at the result: Markdown of the whole page, and fields such as vendor name, invoice total and due date, each with a confidence score and a highlight on the page where it came from (grounding).

## 2. Build a custom analyzer

Prebuilt invoice gives you a fixed set of fields. A custom analyzer gives you your own.

1. Create a new **custom analyzer** (or **Create task** > **Single file analysis**, depending on the portal version) based on **Document** (`prebuilt-document`).
2. Name it `bikeInvoice`. Analyzer ids are 1 to 64 characters: letters, numbers, dots, underscores and hyphens, no spaces.
3. Add four fields:

| Field | Type | Method | Description |
|---|---|---|---|
| `vendor_name` | string | extract | Name of the company that issued the invoice |
| `invoice_total` | number | extract | Total amount due, without currency symbol |
| `due_date` | date | extract | Date payment is due |
| `category` | string | classify | Values: `parts`, `service`, `accessories`. What the invoice is mainly for |

4. Turn on **confidence and grounding** (the setting may be called *Estimate field source and confidence*).
5. Test it on the sample invoice in the portal, then **Build** (or save) the analyzer.

**Extract** copies a value that's printed in the document, and works for documents only. **Classify** picks one value from a list you give. A third method, **generate**, writes a value the document doesn't contain, such as a summary.

## 3. Call the analyzer from Python

The REST API is simple: start an analysis, then poll the operation until it succeeds.

```bash
pip install --quiet requests
export AI_ENDPOINT="https://ai103-xx-foundry.cognitiveservices.azure.com"
cat > analyze.py <<'PY'
import os, sys, time, requests
from azure.identity import DefaultAzureCredential

ENDPOINT = os.environ["AI_ENDPOINT"].rstrip("/")
API = "2025-11-01"
INVOICE = "https://raw.githubusercontent.com/Azure-Samples/cognitive-services-REST-api-samples/master/curl/form-recognizer/sample-invoice.pdf"
analyzer = sys.argv[1] if len(sys.argv) > 1 else "bikeInvoice"

token = DefaultAzureCredential().get_token("https://cognitiveservices.azure.com/.default").token
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

start = requests.post(f"{ENDPOINT}/contentunderstanding/analyzers/{analyzer}:analyze",
                      params={"api-version": API}, headers=headers, json={"inputs": [{"url": INVOICE}]}, timeout=30)
start.raise_for_status()
operation = start.headers["Operation-Location"]

while True:
    status = requests.get(operation, headers=headers, timeout=30).json()
    if status["status"] in ("Succeeded", "Failed"):
        break
    time.sleep(2)
if status["status"] == "Failed":
    sys.exit(status)

content = status["result"]["contents"][0]
print(content["markdown"][:600], "...\n")

def value(field):
    for key in ("valueString", "valueNumber", "valueDate", "valueInteger"):
        if key in field:
            return field[key]
    return None

review = []
for name, field in content.get("fields", {}).items():
    conf = field.get("confidence")
    print(f"{name:15} {value(field)!s:30} confidence={conf}")
    if conf is None or conf < 0.8:
        review.append(name)
print("\nNeeds review:", review or "nothing")
PY
python analyze.py
```

Expect the start of the invoice as Markdown (headings and text; the line-item table comes as an HTML `<table>` inside the Markdown, the default table format), then the four fields with values and confidence scores, and a review list. `category` is likely `service`, because the sample bills for services.

The 0.8 threshold is a business choice: below it, a person checks the field before the invoice is paid. Fields without a confidence score (some classify fields) also go to review in this script; you might decide otherwise.

Run `python analyze.py prebuilt-invoice` to compare with the prebuilt analyzer's fields. Some prebuilt fields, such as the total, are objects with sub-fields (amount and currency), so this simple script prints `None` for them.

## 4. Clean up the course

This is the last lab: delete everything the course created.

1. Delete the resource group. It holds the Foundry resource and project, all deployments, agents and vector stores, the search service and Application Insights:

```bash
az group delete --name rg-ai103-labs --yes --no-wait
```

2. After a few minutes, check it's gone: `az group exists --name rg-ai103-labs` should print `false`.
3. Deleted Foundry (Cognitive Services) resources are kept in a soft-deleted state for a while and keep their name reserved. Purge it so the name is free and nothing remains:

```bash
az cognitiveservices account list-deleted --query "[].{name:name, location:location}" -o table
az cognitiveservices account purge --name ai103-xx-foundry --resource-group rg-ai103-labs --location <location>
```

4. If you no longer want the budget alert, delete the budget `ai103-labs-budget` in **Cost Management** > **Budgets**.
5. In Cloud Shell, remove the lab folders if you like: `rm -rf ~/ai103 ~/maf ~/agent ~/vision ~/images ~/text ~/speech ~/cu`.
6. Delete the Cloud Shell storage account you mounted in the setup lab, unless you want to keep Cloud Shell storage for other work. It isn't in `rg-ai103-labs`: Cloud Shell usually puts it in its own resource group named `cloud-shell-storage-<region>`. Find it with `az group list --query "[?starts_with(name, 'cloud-shell-storage')].name" -o tsv`, check in the Azure portal that it holds nothing else you need, then delete that resource group (or only the storage account). Do this last, from the Azure portal or after you close Cloud Shell, because the session uses that storage.

## Check your work

You're done when `analyze.py` prints the invoice Markdown and the four fields with confidence scores, any low-confidence field appears in the review list, and `az group exists --name rg-ai103-labs` prints `false`.

## Clean up

This lab deletes everything: the resource group, all course resources and, unless you keep it, the Cloud Shell storage account. Check **Cost Management** the next day to confirm the charges have stopped.
