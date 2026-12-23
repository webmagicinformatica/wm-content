# Lab: Build a RAG app with Foundry IQ (Azure AI Search) and the Responses API

**Goal:** build a small retrieval-augmented generation (RAG) app: create a vector-enabled index in Foundry IQ (Azure AI Search), embed and upload eight short bike-shop policy documents, then answer questions with a hybrid query and a grounded prompt that cites its sources, all without keys.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 40 minutes. The Free tier of the search service costs nothing (one free service per subscription). If you already have a free service, use the Basic tier, which bills by the hour while it exists: delete it after the information extraction labs. Embeddings and answers cost a fraction of a cent.

**Before you start:** continue with `rg-ai103-labs`, your project, both deployments and the `~/ai103` virtual environment (`source ~/ai103/bin/activate`). `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT` and `EMBEDDING_DEPLOYMENT` should be exported as in the setup lab.

## 1. Create the search service

1. In the Azure portal, search for **Foundry IQ** or **AI Search** and select **Create**.
2. Enter: Resource group `rg-ai103-labs`; Service name a unique name such as `ai103-xx-search`; Location the same region as your project; Pricing tier **Free** (select **Change pricing tier** if needed). Select **Review + create** > **Create**.
3. When it's ready, open the service and select **Settings** > **Keys**. Under **API access control**, select **Both** (role-based access control and API keys) and save. This lets you use Microsoft Entra ID.
4. Select **Access control (IAM)** > **Add role assignment** and give yourself **Search Service Contributor** (to create indexes) and **Search Index Data Contributor** (to upload and query documents).
5. Copy the service **URL** from **Overview**, for example `https://ai103-xx-search.search.windows.net`.

CLI fallback for the access setting:

```bash
az search service update -g rg-ai103-labs -n ai103-xx-search --auth-options aadOrApiKey
```

## 2. Create the index and upload documents

1. In Cloud Shell:

   ```bash
   pip install azure-search-documents
   export SEARCH_ENDPOINT="https://ai103-xx-search.search.windows.net"
   echo 'export SEARCH_ENDPOINT="https://ai103-xx-search.search.windows.net"' >> ~/ai103/bin/activate
   ```

   Replace `xx` with your initials in both lines. The second line saves the endpoint in the environment's activate script, so later labs get it back with `source ~/ai103/bin/activate`.

2. Create `load.py`:

   ```bash
   cat > load.py <<'PY'
   import os
   from azure.identity import DefaultAzureCredential
   from azure.ai.projects import AIProjectClient
   from azure.search.documents import SearchClient
   from azure.search.documents.indexes import SearchIndexClient
   from azure.search.documents.indexes.models import (
       SearchIndex, SimpleField, SearchableField, SearchField, SearchFieldDataType,
       VectorSearch, HnswAlgorithmConfiguration, VectorSearchProfile)

   DOCS = [
       ("returns", "Returns policy", "Unused items can be returned within 30 days with a receipt. Bikes must be unridden. Refunds go to the original payment method within 5 working days."),
       ("warranty", "Warranty", "Frames have a 5-year warranty against manufacturing defects. Components have 1 year. Wear parts such as tyres, chains and brake pads are not covered."),
       ("servicing", "Servicing", "A basic service costs a fixed fee and takes one working day. Book online. Bring the bike clean. We recommend a service every 6 months or 3,000 km."),
       ("delivery", "Delivery", "Bikes are delivered assembled within 5 working days in the city. Accessories ship in 2 working days. Delivery is free on orders over the free-delivery threshold shown at checkout."),
       ("fitting", "Bike fitting", "A bike fitting takes 45 minutes and adjusts saddle height, reach and handlebar position. Book at least two days ahead."),
       ("tradein", "Trade-in", "We accept trade-ins of bikes under 5 years old in working condition. The trade-in value is a credit for a new bike, not cash."),
       ("ebikes", "E-bike batteries", "E-bike batteries have a 2-year warranty or 500 charge cycles, whichever comes first. Store batteries at room temperature."),
       ("rentals", "Rentals", "City bikes can be rented by the day. A helmet and lock are included. Late returns are charged as an extra day."),
   ]

   cred = DefaultAzureCredential()
   endpoint = os.environ["SEARCH_ENDPOINT"]
   index_name = "bikes-kb"

   fields = [
       SimpleField(name="id", type=SearchFieldDataType.String, key=True),
       SearchableField(name="title", type=SearchFieldDataType.String),
       SearchableField(name="content", type=SearchFieldDataType.String),
       SearchField(name="content_vector", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                   searchable=True, vector_search_dimensions=1536, vector_search_profile_name="vprofile"),
   ]
   vector_search = VectorSearch(
       algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
       profiles=[VectorSearchProfile(name="vprofile", algorithm_configuration_name="hnsw")])
   SearchIndexClient(endpoint, cred).create_or_update_index(
       SearchIndex(name=index_name, fields=fields, vector_search=vector_search))

   project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=cred)
   openai = project.get_openai_client()
   emb = openai.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT"], input=[d[2] for d in DOCS])
   docs = [{"id": i, "title": t, "content": c, "content_vector": e.embedding}
           for (i, t, c), e in zip(DOCS, emb.data)]
   result = SearchClient(endpoint, index_name, cred).upload_documents(docs)
   print("uploaded", sum(r.succeeded for r in result), "documents")
   PY
   python load.py
   ```

   Expect `uploaded 8 documents`. A 403 means a search role hasn't applied yet: wait a few minutes and run it again.

## 3. Write the RAG app

Create `rag.py`:

```bash
cat > rag.py <<'PY'
import os, sys
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

cred = DefaultAzureCredential()
openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=cred).get_openai_client()
search = SearchClient(os.environ["SEARCH_ENDPOINT"], "bikes-kb", cred)

INSTRUCTIONS = ("You answer questions for a bike shop using only the sources provided. "
                "Cite the source title in square brackets after each fact, for example [Returns policy]. "
                "If the sources don't contain the answer, say you don't know.")

def retrieve(question, k=3):
    vector = openai.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT"], input=question).data[0].embedding
    results = search.search(search_text=question,
                            vector_queries=[VectorizedQuery(vector=vector, k_nearest_neighbors=k, fields="content_vector")],
                            select=["title", "content"], top=k)
    return [(r["title"], r["content"]) for r in results]

def answer(question):
    sources = retrieve(question)
    context = "\n".join(f"[{t}] {c}" for t, c in sources)
    response = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT"], instructions=INSTRUCTIONS,
                                       input=f"Sources:\n{context}\n\nQuestion: {question}")
    return response.output_text, context

if __name__ == "__main__":
    text, _ = answer(" ".join(sys.argv[1:]))
    print(text)
PY
```

The query is hybrid: `search_text` runs a keyword search and the `VectorizedQuery` runs a vector search, and the service merges both result lists.

## 4. Ask three questions

```bash
python rag.py "Can I return a helmet I bought three weeks ago?"
python rag.py "My e-bike battery died after 18 months. Is it covered, and how long would a service take?"
python rag.py "Do you sell gift cards?"
```

Expect: the first answer cites **[Returns policy]**; the second combines **[E-bike batteries]** and **[Servicing]**; the third says it doesn't know, because no source covers gift cards.

In the Azure portal, open the search service > **Indexes** > `bikes-kb` and check **Document count** is 8.

## Check your work

You're done when `rag.py` answers the first two questions citing the right document titles, declines the gift-card question, and the index shows eight documents.

## Clean up

Keep the search service, the `bikes-kb` index, `rag.py` and `load.py`: the evaluation lab, the tracing lab and the information extraction labs use them. The Free tier costs nothing. If you created a Basic service, it bills hourly: delete it after the information extraction labs, or now if you stop the course.
