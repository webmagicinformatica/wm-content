# Vector search in Azure Cosmos DB for NoSQL: vector policies, indexes and VectorDistance

A support assistant must answer "How do I reset my device?" from your help articles, which already live in Azure Cosmos DB for NoSQL with their category, tenant and update date. You could copy everything into a separate vector database. Or you can store each article's embedding next to the article itself and search it in the same container. This page shows the second way: the account setting, the two container policies, how to store vectors, and the query that finds nearest neighbours.

## Turn on vector search

Vector search is an account capability. Turn it on in the portal (**Settings > Features > Vector Search for NoSQL API**) or with the CLI:

```bash
az cosmosdb update --resource-group rg-data --name my-account \
  --capabilities EnableNoSQLVectorSearch
```

It can take a little while to apply. Containers that use vectors are created after that.

## The vector embedding policy

The container's **vector embedding policy** tells Cosmos DB where vectors live and how to compare them. Each entry has:

| Setting | Values |
|---|---|
| `path` | The property that holds the vector, such as `/embedding` |
| `dataType` | `float32` (the usual choice), `int8` or `uint8` |
| `dimensions` | The length of the vector; it must match the embedding model |
| `distanceFunction` | `cosine`, `dotproduct` or `euclidean` |

The policy is set **when the container is created**. The dimensions and the distance function must match the embeddings model you use: `text-embedding-3-small`, for example, returns 1,536 dimensions by default. If you change models, plan a new container and a re-embedding job.

## Vector indexes

Vector indexes go in the **indexing policy**, under `vectorIndexes`:

- **flat**: exact, brute-force search. Supports up to 505 dimensions, so it doesn't fit most modern text embeddings.
- **quantizedFlat**: compresses vectors before a brute-force search. Supports larger dimensions; results are approximate but usually very close.
- **diskANN**: a graph-based approximate nearest neighbour index, built for large collections, with low latency and RU cost.

Check the current documentation for the dimension limits of quantizedFlat and diskANN and for tuning options. Also **exclude the vector path** from the regular index (`/embedding/*`). A range index over hundreds of numbers per item would make every write expensive and doesn't help vector queries.

```python
from azure.cosmos import PartitionKey

vector_policy = {"vectorEmbeddings": [{
    "path": "/embedding", "dataType": "float32",
    "dimensions": 1536, "distanceFunction": "cosine"}]}
indexing_policy = {
    "includedPaths": [{"path": "/*"}],
    "excludedPaths": [{"path": "/embedding/*"}],
    "vectorIndexes": [{"path": "/embedding", "type": "diskANN"}]}

database.create_container(id="articles", partition_key=PartitionKey(path="/tenantId"),
    indexing_policy=indexing_policy, vector_embedding_policy=vector_policy)
```

Create the container with an identity or tool that has control-plane rights, or with the Azure CLI or Bicep, if your app uses only a data-plane role.

## Store embeddings

Get the vector from an embeddings model, for example a `text-embedding-3-small` deployment in Microsoft Foundry, and save it as an array property beside the text and metadata:

```python
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

cred = DefaultAzureCredential()
aoai = AzureOpenAI(azure_endpoint="https://my-foundry.openai.azure.com",
    azure_ad_token_provider=get_bearer_token_provider(cred, "https://cognitiveservices.azure.com/.default"),
    api_version="2024-10-21")

def embed(text):
    return aoai.embeddings.create(model="text-embedding-3-small", input=text).data[0].embedding

article = {"id": "a1", "tenantId": "t1", "category": "devices",
           "text": "To reset the device, hold the power button..."}
article["embedding"] = embed(article["text"])
container.upsert_item(article)
```

Here `model` is your deployment name. Embed the same kind of text you will search with, and re-embed an item when its text changes.

## Query with VectorDistance

```python
q = embed("How do I reset my device?")
sql = ("SELECT TOP 5 c.id, c.text, VectorDistance(c.embedding, @q) AS score "
       "FROM c WHERE c.category = @cat "
       "ORDER BY VectorDistance(c.embedding, @q)")
results = container.query_items(query=sql,
    parameters=[{"name": "@q", "value": q}, {"name": "@cat", "value": "devices"}],
    partition_key="t1")
```

- **TOP** is required with `ORDER BY VectorDistance`, so the engine knows how many neighbours to find.
- The results come back **most similar first**. With cosine, the score is a similarity, so a higher score means closer.
- **WHERE** narrows the candidates by metadata such as category or tenant. With the tenant as partition key, each search stays in one partition.
- Project only what you need. Returning the embedding itself adds a lot of data for nothing.

**Hybrid search** combines vector similarity with **full-text search** over keywords, merging the two rankings with **Reciprocal Rank Fusion (RRF)** (`ORDER BY RANK RRF(...)`). It needs a full-text policy and index; check the current documentation for its status and syntax.

## Where it fits in a RAG app

In retrieval-augmented generation (RAG), the app embeds the user's question, retrieves the closest items, and sends their text to a chat model as context. With Cosmos DB, the operational data, its metadata filters and its vectors live in one place, so there is no second store to keep in sync. Pair it with the change feed to embed new or updated items automatically.

## Try it

1. Turn on the capability on a test account (free tier or serverless works).
2. Create the container with the policies above, adjusted to your model's dimensions.
3. Store five short articles with embeddings, then run the query with two different questions.
4. Add a `WHERE` filter and compare the results and the request charge.
5. Clean up: delete the container, or the resource group.

## Exam tips

- Turn on **EnableNoSQLVectorSearch** before creating vector containers.
- The vector policy's **dimensions** and **distance function** must match the model, and are set at container creation.
- flat supports up to 505 dimensions; use **quantizedFlat** or **diskANN** for larger vectors.
- A vector query needs **TOP** with `ORDER BY VectorDistance(...)`.
- Exclude the vector path from the regular index to keep writes cheap.

## Key terms

- **Vector embedding policy**: the container setting that describes vector paths, types, dimensions and distance.
- **diskANN**: a graph-based approximate nearest neighbour index.
- **VectorDistance**: the system function that scores how close two vectors are.
- **RRF**: a way to merge two rankings into one, used in hybrid search.
