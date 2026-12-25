# Lab: Index scanned documents with OCR and integrated vectorization, then query them

**Goal:** build a second retrieval pipeline for content that is only in images: upload scanned notices to Blob Storage, use the Azure AI Search **Import data (new)** wizard to extract their text with OCR, chunk and embed it with your embedding deployment, and query the new index with keyword and vector search from Python.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell. About 35 minutes. Three small images: OCR, embeddings and a storage account with a few kilobytes cost a fraction of a cent. The Free search tier allows three indexes and indexers, and a small number of enriched documents a day without attaching a billable resource.

**Before you start:** finish the RAG lab and the hybrid search lab, so the search service, `SEARCH_ENDPOINT` and `EMBEDDING_DEPLOYMENT` exist. Your Free search service must have room for one more index (it allows three). Run `source ~/ai103/bin/activate && mkdir -p ~/ocr && cd ~/ocr && pip install --quiet pillow`.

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
echo "Storage account: $SA"
```

Expect the three file names. (`--auth-mode key` uses the account key from your Owner role, so no data role is needed for this quick upload.)

## 3. Run the Import data wizard with OCR

1. In the Azure portal, open your search service and select **Import data (new)**.
2. Choose **Azure Blob Storage** as the data source, then the **RAG** scenario (keyword plus vector search over chunked text).
3. Select your subscription, the storage account you printed and the container `scans`.
4. Under the text extraction options, turn on **Extract text from images** (OCR). If the wizard asks for an AI service for billable enrichment, select your Foundry resource; with three images the free daily enrichment allowance of the Free tier normally applies.
5. For **Vectorize your text**, choose your Foundry resource or **Azure OpenAI** as the kind, then your `text-embedding-3-small` deployment. Pick **System assigned identity** for authentication if offered (otherwise API key), and acknowledge the billing note.
6. Leave image vectorization off. On the final page, set the object name prefix to `scans-rag` and select **Create**.

The wizard creates a data source, a skillset (OCR, text merge, chunking and embedding skills), an index with a vectorizer and an indexer, and runs the indexer once.

## 4. Check the indexer and the index

1. Open the search service > **Indexers** > `scans-rag-indexer`. Expect **Success** with 3 documents processed. Open the run to see any warnings.
2. Open **Skillsets** > `scans-rag-skillset` and read the skills: an **OCR** skill reads text from each image, a merge skill joins it with any text in the file, a **Split** skill chunks it, and an embedding skill vectorizes each chunk.
3. Open **Indexes** > `scans-rag` and note the fields: typically `chunk_id`, `parent_id`, `chunk`, `title` and `text_vector`. In **Search explorer**, search for `charger`: the recall notice's text comes back from an image.

## 5. Query it from Python

```bash
cat > query_scans.py <<'PY'
import os, sys
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery

client = SearchClient(os.environ["SEARCH_ENDPOINT"], "scans-rag", DefaultAzureCredential())
question = sys.argv[1]
vector = VectorizableTextQuery(text=question, k_nearest_neighbors=3, fields="text_vector")
for label, kwargs in [("keyword", {"search_text": question}),
                      ("hybrid", {"search_text": question, "vector_queries": [vector]})]:
    print(f"--- {label}")
    for r in client.search(top=2, select=["title", "chunk"], **kwargs):
        print(f"{r['title']}: {r['chunk'][:90]!r}")
PY
python query_scans.py "Is it safe to keep charging my electric bike?"
python query_scans.py "When is the repair shop open in January?"
```

Expected: hybrid search returns `recall-notice.png` first for the charging question and `winter-hours.png` for the opening hours, although neither question shares many words with the text (the vector half matches the meaning; the index's vectorizer embeds the question for you). Keyword search alone may rank them lower or miss them. If your field names differ, check them in step 4 and change `select` and `fields`.

To use this content in your RAG app or agent, point the retrieval step at `scans-rag` as well as `bikes-kb`, or connect the index as a knowledge source for the agent.

## Check your work

- `scans-rag-indexer` succeeded with 3 documents and the skillset contains an OCR skill.
- Search explorer finds `charger` in the recall notice.
- `query_scans.py` returns the right notice for both questions with hybrid search.

## Clean up

Keep the index until the end of the course if you like; the final lab deletes the resource group, including the storage account. If your Free search service is out of index slots, delete `scans-rag`, `scans-rag-indexer`, `scans-rag-skillset` and the `scans-rag-datasource` in the portal. The storage account costs almost nothing, but you can delete it now: `az storage account delete -g rg-ai103-labs -n <your account> --yes`.

## Troubleshooting

- **The indexer succeeds but chunks are empty:** OCR wasn't enabled. Run the wizard again with **Extract text from images** turned on (use another prefix), or edit the skillset to add the OCR skill.
- **The indexer fails with an enrichment quota message:** attach your Foundry resource as the skillset's AI service (**Skillsets > scans-rag-skillset > AI service**) and run the indexer again.
- **Vectorization fails with 401 or 403:** the search service's managed identity needs **Cognitive Services OpenAI User** (or **Foundry User**) on your Foundry resource; or choose API key authentication in the wizard.
- **`403` from `query_scans.py`:** your account needs **Search Index Data Reader** on the search service (you assigned search roles in the RAG lab).
