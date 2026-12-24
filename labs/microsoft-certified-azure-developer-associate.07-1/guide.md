# Lab: Store embeddings and run a vector search in Cosmos DB from Python

**Goal:** create a serverless Azure Cosmos DB for NoSQL account with vector search, store items with small hand-made embeddings from Python using your Microsoft Entra identity, and run vector similarity queries with and without a filter while reading their RU charges.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 30 minutes. A serverless account bills only for the request units you use and the storage you keep, so this lab costs cents. Delete the account at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment from the first lab (`source ~/ai200/bin/activate`).
- Register the provider once: `az provider register -n Microsoft.DocumentDB --wait`
- Choose a unique account name: `COSMOS=cosmos-ai200-$RANDOM; echo $COSMOS`
- The embeddings here have only 3 numbers, so no model is needed. Real embeddings from a model have hundreds or thousands of dimensions; the code is the same.

## 1. Create a serverless account with vector search

```bash
az cosmosdb create -g rg-ai200-labs -n $COSMOS --locations regionName=eastus \
  --capabilities EnableServerless EnableNoSQLVectorSearch
```

This takes a few minutes. The vector search capability can also be turned on later for an existing account with `az cosmosdb update --capabilities`.

## 2. Give yourself data access

Your Owner role manages the account but doesn't allow reading or writing items. Assign the built-in data-plane role **Cosmos DB Built-in Data Contributor** (its ID ends in `0002`):

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
az cosmosdb sql role assignment create -g rg-ai200-labs -a $COSMOS \
  --role-definition-id 00000000-0000-0000-0000-000000000002 \
  --principal-id $ME --scope "/"
```

## 3. Create the database and container with a vector policy

```bash
pip install --quiet azure-cosmos
export COSMOS_ENDPOINT=$(az cosmosdb show -g rg-ai200-labs -n $COSMOS --query documentEndpoint -o tsv)
cat > setup.py <<'PY'
import os
from azure.cosmos import CosmosClient, PartitionKey
from azure.identity import DefaultAzureCredential

client = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential())
db = client.create_database_if_not_exists("ragdb")

vector_policy = {"vectorEmbeddings": [
    {"path": "/embedding", "dataType": "float32", "dimensions": 3, "distanceFunction": "cosine"}]}
indexing_policy = {
    "includedPaths": [{"path": "/*"}],
    "excludedPaths": [{"path": "/embedding/*"}],
    "vectorIndexes": [{"path": "/embedding", "type": "flat"}]}

container = db.create_container_if_not_exists(
    id="docs", partition_key=PartitionKey(path="/category"),
    vector_embedding_policy=vector_policy, indexing_policy=indexing_policy)

items = [
    ("1", "billing", "How to read your invoice", [0.9, 0.1, 0.0]),
    ("2", "billing", "Changing your payment card", [0.8, 0.2, 0.1]),
    ("3", "billing", "Refund timelines", [0.7, 0.1, 0.3]),
    ("4", "tech", "Resetting your password", [0.1, 0.9, 0.1]),
    ("5", "tech", "Setting up two-step sign-in", [0.2, 0.8, 0.2]),
    ("6", "tech", "Fixing a slow connection", [0.1, 0.3, 0.9]),
]
for id_, cat, text, vec in items:
    container.upsert_item({"id": id_, "category": cat, "text": text, "embedding": vec})

item = container.read_item(item="4", partition_key="tech")
print("point read:", item["text"], "| RU:", container.client_connection.last_response_headers["x-ms-request-charge"])
PY
python setup.py
```

The script uses your Entra identity through `DefaultAzureCredential`, creates the container with the vector embedding policy and a flat vector index, excludes the vector path from the regular index, inserts six items and prints a point read with its RU charge (about 1 RU). If you get a 403 error, wait a minute for the role assignment to take effect and run it again.

## 4. Run vector searches

```bash
cat > search.py <<'PY'
import os
from azure.cosmos import CosmosClient
from azure.identity import DefaultAzureCredential

client = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential())
container = client.get_database_client("ragdb").get_container_client("docs")
query_vector = [0.85, 0.15, 0.05]   # a question about invoices and payments

def run(sql, params, **kwargs):
    rows = list(container.query_items(sql, parameters=params, **kwargs))
    charge = container.client_connection.last_response_headers["x-ms-request-charge"]
    for r in rows:
        print(f"  {r['score']:.3f}  {r['category']:8} {r['text']}")
    print("  RU:", charge)

print("Top 3, all categories:")
run("SELECT TOP 3 c.text, c.category, VectorDistance(c.embedding, @q) AS score "
    "FROM c ORDER BY VectorDistance(c.embedding, @q)",
    [{"name": "@q", "value": query_vector}], enable_cross_partition_query=True)

print("Top 3, tech only:")
run("SELECT TOP 3 c.text, c.category, VectorDistance(c.embedding, @q) AS score "
    "FROM c WHERE c.category = @cat ORDER BY VectorDistance(c.embedding, @q)",
    [{"name": "@q", "value": query_vector}, {"name": "@cat", "value": "tech"}])
PY
python search.py
```

With cosine, a higher score means more similar. The first query returns the three billing items, closest first. The second returns only tech items, because the `WHERE` filter narrows the search; it also stays in one partition, since it filters on the partition key.

## Check your work

- `setup.py` printed a point read of about 1 RU.
- `search.py` printed three billing items for the first query, only tech items for the second, and an RU charge for each.

## Clean up

Delete the account:

```bash
az cosmosdb delete -g rg-ai200-labs -n $COSMOS --yes
```
