# Lab: Extract text from scanned images with an OCR skillset and search it

**Goal:** build an ingestion pipeline for content that exists only as pixels: upload scanned notices to Blob Storage, then create an Azure AI Search data source, index, skillset (OCR and text merge) and indexer from Python, run the indexer, and search the text the OCR skill extracted.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell and the Azure portal. About 35 minutes. The OCR skill is billed through your Foundry resource, which you attach to the skillset: three small images cost a fraction of a cent. Image extraction and the storage account with a few kilobytes cost a fraction of a cent too.

**Before you start:** finish the RAG lab, so your search service exists, you have **Search Service Contributor** and **Search Index Data Contributor** on it, and `SEARCH_ENDPOINT` is exported. The Free tier allows three indexes, so it must have room for one more (the RAG lab used one). Run `source ~/ai103/bin/activate && mkdir -p ~/ocr && cd ~/ocr && pip install --quiet pillow requests`.

## 1. Make three "scanned" notices

```bash
cat > make_scans.py <<'PY'
from PIL import Image, ImageDraw, ImageFont

NOTICES = {
    "recall-notice.png": ["SAFETY RECALL - E-Ride 2 chargers", "Chargers with serial numbers starting ER2-C7",
                          "can overheat. Stop using them and bring them to any", "store for a free replacement charger."],
    "winter-hours.png": ["WINTER OPENING HOURS", "From 1 December to 28 February the workshop",
                         "opens 10:00 to 16:00, Monday to Friday.", "The shop keeps its normal hours."],
    "tyre-offer.png": ["WORKSHOP OFFER", "Fit two winter tyres and get the inner tubes free.",
                       "Valid until 31 January. Book at the counter."],
}
font = ImageFont.load_default(size=30)
for name, lines in NOTICES.items():
    img = Image.new("RGB", (1000, 60 + 50 * len(lines)), (250, 248, 240))
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((30, 30 + 50 * i), line, fill="black", font=font)
    img = img.rotate(1.5, expand=True, fillcolor="white")  # a slightly crooked scan
    img.save(name)
    print("saved", name)
PY
python make_scans.py
```

The text exists only as pixels: a plain text indexer would find nothing in these files.

## 2. Upload them to Blob Storage

```bash
RG=rg-ai103-labs
SA=stai103ocr$RANDOM
az storage account create -g $RG -n $SA --sku Standard_LRS --allow-blob-public-access false -o none
az storage container create --account-name $SA -n scans --auth-mode key -o none
for f in *.png; do az storage blob upload --account-name $SA -c scans -f $f -n $f --auth-mode key -o none; done
az storage blob list --account-name $SA -c scans --auth-mode key --query "[].name" -o tsv
```

Expect the three file names. If Cloud Shell restarts later, find the account again with `SA=$(az storage account list -g $RG --query "[?starts_with(name,'stai103ocr')].name" -o tsv)`.

## 3. Collect the connection details

The indexer needs to read the container, and the skillset needs a resource to bill OCR to. On the Free search tier the service can't use a managed identity, so this lab uses the storage connection string and your Foundry resource's key. Both go into shell variables only and are stored, encrypted, inside the search service's definitions:

```bash
export STORAGE_CONN=$(az storage account show-connection-string -g $RG -n $SA -o tsv)
export AI_KEY=$(az cognitiveservices account keys list -g $RG -n ai103-xx-foundry --query key1 -o tsv)
az search service show -g $RG -n ai103-xx-search --query location -o tsv
az cognitiveservices account show -g $RG -n ai103-xx-foundry --query location -o tsv
```

Replace `ai103-xx-foundry` and `ai103-xx-search` with your names. The two regions must match for the skillset to bill OCR to the Foundry resource. On Basic or higher you'd use the search service's managed identity for both instead of secrets.

## 4. Create the pipeline

```bash
cat > build.py <<'PY'
import os, requests
from azure.identity import DefaultAzureCredential

EP, API = os.environ["SEARCH_ENDPOINT"], "2024-07-01"
token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token
H = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

def put(kind, body):
    r = requests.put(f"{EP}/{kind}/{body['name']}", params={"api-version": API}, headers=H, json=body, timeout=30)
    print(kind, body["name"], r.status_code)
    r.raise_for_status()

put("datasources", {"name": "scans-ds", "type": "azureblob",
                    "credentials": {"connectionString": os.environ["STORAGE_CONN"]}, "container": {"name": "scans"}})
put("indexes", {"name": "scans-ocr", "fields": [
    {"name": "id", "type": "Edm.String", "key": True, "filterable": True},
    {"name": "file_name", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "ocr_text", "type": "Edm.String", "searchable": True}]})
put("skillsets", {"name": "scans-ss",
    "cognitiveServices": {"@odata.type": "#Microsoft.Azure.Search.CognitiveServicesByKey", "key": os.environ["AI_KEY"]},
    "skills": [
        {"@odata.type": "#Microsoft.Skills.Vision.OcrSkill", "context": "/document/normalized_images/*",
         "defaultLanguageCode": "en", "detectOrientation": True,
         "inputs": [{"name": "image", "source": "/document/normalized_images/*"}],
         "outputs": [{"name": "text", "targetName": "text"}]},
        {"@odata.type": "#Microsoft.Skills.Text.MergeSkill", "context": "/document",
         "insertPreTag": " ", "insertPostTag": " ",
         "inputs": [{"name": "text", "source": "/document/content"},
                    {"name": "itemsToInsert", "source": "/document/normalized_images/*/text"},
                    {"name": "offsets", "source": "/document/normalized_images/*/contentOffset"}],
         "outputs": [{"name": "mergedText", "targetName": "merged_text"}]}]})
put("indexers", {"name": "scans-indexer", "dataSourceName": "scans-ds", "targetIndexName": "scans-ocr",
    "skillsetName": "scans-ss",
    "parameters": {"configuration": {"dataToExtract": "contentAndMetadata", "imageAction": "generateNormalizedImages"}},
    "fieldMappings": [
        {"sourceFieldName": "metadata_storage_path", "targetFieldName": "id", "mappingFunction": {"name": "base64Encode"}},
        {"sourceFieldName": "metadata_storage_name", "targetFieldName": "file_name"}],
    "outputFieldMappings": [{"sourceFieldName": "/document/merged_text", "targetFieldName": "ocr_text"}]})
PY
python build.py
```

Expect four lines ending in `201` (or `204` if you run it again). Creating the indexer runs it once straight away.

How the pieces fit: the **indexer** reads each blob through the **data source**, cracks the file and, because of `imageAction`, turns images into normalized images; the **skillset** runs the **OCR** skill on each image and the **Merge** skill joins the recognised text with any text the file already had; output field mappings write the result into the **index**.

## 5. Check the indexer and search the text

1. Wait a minute, then in the Azure portal open your search service > **Indexers** > `scans-indexer`. Expect **Success** with 3 documents. Open the run to read any warnings.
2. In Cloud Shell, search the extracted text:

   ```bash
   cat > query_scans.py <<'PY'
   import os, sys
   from azure.identity import DefaultAzureCredential
   from azure.search.documents import SearchClient

   client = SearchClient(os.environ["SEARCH_ENDPOINT"], "scans-ocr", DefaultAzureCredential())
   for r in client.search(search_text=sys.argv[1], top=3, select=["file_name", "ocr_text"]):
       print(f"{r['file_name']}  score {r['@search.score']:.2f}\n  {r['ocr_text'][:110]!r}")
   PY
   python query_scans.py "charger overheat"
   python query_scans.py "workshop hours"
   ```

   Expected: `recall-notice.png` first for the charger query, with the recognised sentence; `winter-hours.png` first for the second. The text came from pixels. (OCR may join or split a word differently from the original.)
3. To ground answers in these scans, you'd add an embedding skill and a vector field (as the **Import data** wizard does on Basic and higher with a managed identity), or point your RAG app's retrieval at `scans-ocr` alongside `bikes-kb`.

## Check your work

- `scans-indexer` succeeded with 3 documents.
- `query_scans.py` returns the recall notice for `charger overheat` with OCR text, and the winter hours notice for `workshop hours`.

## Clean up

Delete the pipeline objects to free the index slot and remove the stored secrets, then delete the storage account:

```bash
cat > teardown.py <<'PY'
import os, requests
from azure.identity import DefaultAzureCredential
EP = os.environ["SEARCH_ENDPOINT"]
H = {"Authorization": "Bearer " + DefaultAzureCredential().get_token("https://search.azure.com/.default").token}
for kind, name in [("indexers", "scans-indexer"), ("skillsets", "scans-ss"), ("datasources", "scans-ds"), ("indexes", "scans-ocr")]:
    print(kind, name, requests.delete(f"{EP}/{kind}/{name}", params={"api-version": "2024-07-01"}, headers=H, timeout=30).status_code)
PY
python teardown.py
az storage account delete -g rg-ai103-labs -n $SA --yes
unset STORAGE_CONN AI_KEY
```

Expect `204` for each object. Keep the search service and `bikes-kb` for the next lab.

## Troubleshooting

- **`403` from `build.py` or `query_scans.py`:** your search roles haven't applied, or the service doesn't allow role-based access. Check **Settings > Keys > API access control** is **Both** or **Role-based access control** (as set in the RAG lab).
- **The indexer fails with a message about the Azure AI services resource or its region:** the Foundry resource isn't in the search service's region. Remove the `cognitiveServices` entry from the skillset in `build.py` and run it again; for a few images the service can run the skill without an attached resource, within a small daily limit.
- **`ocr_text` is empty:** check the indexer has `"imageAction": "generateNormalizedImages"` and that the OCR skill's context is `/document/normalized_images/*`.
- **`Quota has been exceeded for this resource` when creating the index:** the Free tier's three indexes are used. Delete an index you no longer need in the portal and run `build.py` again.
