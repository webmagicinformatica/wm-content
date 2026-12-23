# Lab: Analyse a receipt from Python with Content Understanding

**Goal:** write `extract.py`, a small Python app that sends a receipt image to the `prebuilt-receipt` analyzer, waits for the result, prints each field's value and confidence, and flags fields below 0.8. Then run the same script with `prebuilt-read` and compare.

**Where and cost:** your own Azure subscription: the Microsoft Foundry portal and Python in Azure Cloud Shell (Bash) in your browser, or on your own computer with Python 3.10 or later and the Azure CLI signed in. About 15 minutes. Each run analyses one page, which costs very little; check the current pricing page for details.

**Before you start:** continue from the previous lab, where you noted the endpoint (`https://<your-resource>.services.ai.azure.com/`), the analyzer ID and the API version from the Receipt analyzer's **Code** tab.

## 1. Install the SDK in a virtual environment

1. Open https://portal.azure.com and start **Cloud Shell** (**Bash**).
2. Create a folder and a virtual environment, and install the packages:

   ```bash
   mkdir -p ~/extract && cd ~/extract
   python3 -m venv .venv
   source .venv/bin/activate
   pip install azure-ai-contentunderstanding azure-identity
   ```

   Expect `Successfully installed ...` with both packages. If the portal's **Code** tab used `--pre` because it needs a preview API version, you can run `pip install --pre azure-ai-contentunderstanding` instead; the code below works with the stable package.

## 2. Set the environment variables

1. Set the endpoint from the previous lab and the address of a public receipt image:

   ```bash
   export AZURE_CONTENT_UNDERSTANDING_ENDPOINT="https://<your-resource>.services.ai.azure.com/"
   export FILE_URL="https://github.com/Azure-Samples/azure-ai-content-understanding-python/raw/refs/heads/main/data/receipt.png"
   ```

   The image is a sample from Microsoft's Content Understanding samples on GitHub. If that address doesn't load in your browser, set `FILE_URL` to any receipt image you can open publicly by URL.

2. You don't need a key: in Cloud Shell, `DefaultAzureCredential` signs in with your Azure account. If you prefer a key, read it without showing it on screen:

   ```bash
   read -s -p "Key: " CONTENT_UNDERSTANDING_KEY && export CONTENT_UNDERSTANDING_KEY && echo
   ```

## 3. Write extract.py

Create the script (or run `code extract.py` and paste the Python part):

```bash
cat > extract.py <<'PY'
import os
import sys
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential

THRESHOLD = 0.8
analyzer_id = sys.argv[1] if len(sys.argv) > 1 else "prebuilt-receipt"

key = os.environ.get("CONTENT_UNDERSTANDING_KEY")
credential = AzureKeyCredential(key) if key else DefaultAzureCredential()
client = ContentUnderstandingClient(
    endpoint=os.environ["AZURE_CONTENT_UNDERSTANDING_ENDPOINT"],
    credential=credential,
)

print(f"Analysing with {analyzer_id} ...")
poller = client.begin_analyze(
    analyzer_id=analyzer_id,
    inputs=[AnalysisInput(url=os.environ["FILE_URL"])],
)
data = poller.result().as_dict()

for content in data.get("contents", []):
    print("\n--- Markdown (first 400 characters) ---")
    print((content.get("markdown") or "")[:400])
    fields = content.get("fields") or {}
    print(f"\n--- {len(fields)} fields ---")
    for name, field in fields.items():
        value = next((v for k, v in field.items() if k.startswith("value")), None)
        confidence = field.get("confidence")
        flag = "  <-- check" if confidence is not None and confidence < THRESHOLD else ""
        print(f"{name}: {value}  (confidence {confidence}){flag}")
PY
```

What it does: `begin_analyze` starts the analysis and returns a poller; `poller.result()` waits until the job is done; `as_dict()` turns the result into plain dictionaries. Each field has a `type`, a value key that matches the type (`valueString`, `valueNumber`, `valueDate` and so on) and a `confidence`. Fields with a confidence below 0.8 get `<-- check`.

## 4. Run it with prebuilt-receipt

```bash
python3 extract.py
```

Expect `Analysing with prebuilt-receipt ...`, a pause of a few seconds while the job runs, then the receipt's text as Markdown and one line per field, such as the merchant name, the transaction date and the total, each with a confidence score. Line items print as nested data. If any field is below 0.8, it ends with `<-- check`. Write down the field with the lowest score.

**If it fails:** a **401** or **403** means your account has no role on the Foundry resource: in the Azure portal, open the Foundry resource in `rg-ai901-labs` > **Access control (IAM)** > **Add role assignment**, assign **Foundry User** to yourself, wait a few minutes and retry. Assigning a role needs the **Owner** or **User Access Administrator** role on the resource or its resource group (**Contributor** isn't enough); if you created the subscription yourself, you are its Owner. A **404** or connection error means the endpoint is wrong. An error about missing model deployments means Content Understanding has no default models set: open the Receipt analyzer in the portal once and follow its set-up prompts. A `KeyError` means a variable isn't set in this shell.

## 5. Compare with prebuilt-read

```bash
python3 extract.py prebuilt-read
```

Expect the same text as Markdown, then `--- 0 fields ---`. Read gives you the words, but no named, typed values and no field confidence scores. That's the difference between OCR and field extraction.

## Check your work

You're done when:

- `extract.py` prints the receipt's fields with confidence scores;
- any field below 0.8 is flagged with `<-- check` (or you can explain why none was);
- you have run it with `prebuilt-read` and can say what's missing compared with `prebuilt-receipt`.

## Clean up

In Cloud Shell, run `deactivate`, then `unset CONTENT_UNDERSTANDING_KEY` if you set a key. Delete the folder with `rm -rf ~/extract` if you like.

If you have finished the hands-on part of the course, delete the resource group `rg-ai901-labs` in the Azure portal (**Resource groups** > `rg-ai901-labs` > **Delete resource group**, type the name to confirm). That removes the Foundry resource, the project and every deployment. Otherwise keep it until the final clean-up lab.
