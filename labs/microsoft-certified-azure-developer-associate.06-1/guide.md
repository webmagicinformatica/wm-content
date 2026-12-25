# Lab: Query Cosmos DB for NoSQL from Python, tune the indexing policy and read request charges

**Goal:** connect to Azure Cosmos DB for NoSQL with the Python SDK and your Microsoft Entra identity, run point reads and queries while reading their request unit (RU) charges, fix a failing `ORDER BY` with a composite index, cut write costs by excluding paths from the index, and choose a consistency level per client.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 30 minutes. A serverless account bills per RU consumed and per GB stored: this lab uses a few thousand RUs and a few kilobytes, a fraction of a cent. Delete the account at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Choose a unique account name: `COSMOS=cosmos-ai200-$RANDOM; echo $COSMOS`

## 1. Create a serverless account, a container and data access

```bash
az cosmosdb create -g rg-ai200-labs -n $COSMOS --locations regionName=eastus --capabilities EnableServerless
az cosmosdb sql database create -g rg-ai200-labs -a $COSMOS -n shop
az cosmosdb sql container create -g rg-ai200-labs -a $COSMOS -d shop -n products --partition-key-path /category
ME=$(az ad signed-in-user show --query id -o tsv)
az cosmosdb sql role assignment create -g rg-ai200-labs -a $COSMOS \
  --role-definition-id 00000000-0000-0000-0000-000000000002 --principal-id $ME --scope "/"
export COSMOS_ENDPOINT=$(az cosmosdb show -g rg-ai200-labs -n $COSMOS --query documentEndpoint -o tsv)
pip install --quiet azure-cosmos
```

Account creation takes a few minutes. The built-in data-plane role **Cosmos DB Built-in Data Contributor** (`...0002`) lets your identity read and write items; creating databases and containers stays with the control plane (your Owner role and the CLI).

## 2. Load items and compare point reads with queries

```bash
cat > common.py <<'PY'
import os
from azure.cosmos import CosmosClient
from azure.identity import DefaultAzureCredential

def container(consistency=None):
    kwargs = {"consistency_level": consistency} if consistency else {}
    client = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential(), **kwargs)
    return client.get_database_client("shop").get_container_client("products")

def charge(c):
    return float(c.client_connection.last_response_headers["x-ms-request-charge"])
PY
cat > load.py <<'PY'
import random, sys
from common import container, charge

prefix = sys.argv[1] if len(sys.argv) > 1 else "p"
c = container()
cats = ["bikes", "helmets", "lights", "locks"]
total = 0.0
for i in range(200):
    c.create_item({"id": f"{prefix}{i}", "category": cats[i % 4], "name": f"Product {i}",
                   "price": round(random.uniform(5, 900), 2), "stock": random.randint(0, 50),
                   "description": "A long marketing description that nobody filters on. " * 5})
    total += charge(c)
print(f"200 writes: {total:.0f} RU, about {total/200:.1f} RU each")
PY
python load.py p

cat > reads.py <<'PY'
from common import container, charge

c = container()
c.read_item("p10", partition_key="helmets"); print("point read:", charge(c), "RU")
items = list(c.query_items("SELECT * FROM c WHERE c.category = 'helmets' AND c.price < 300",
                           partition_key="helmets"))
print(f"single-partition query: {len(items)} items, {charge(c)} RU")
items = list(c.query_items("SELECT * FROM c WHERE c.price < 300", enable_cross_partition_query=True))
print(f"cross-partition query: {len(items)} items, {charge(c)} RU (last page)")
PY
python reads.py
```

Expected: about 5 to 7 RU per write (the long description is indexed too), about 1 RU for the point read, and a few RU for each query. A point read by `id` and partition key is always the cheapest way to fetch one item. (For a multi-page query, the charge printed is for the last page only.)

## 3. Fix an ORDER BY with a composite index

```bash
cat > sorted.py <<'PY'
from common import container, charge
c = container()
q = "SELECT TOP 5 c.name, c.category, c.price FROM c ORDER BY c.category ASC, c.price DESC"
try:
    for r in c.query_items(q, enable_cross_partition_query=True):
        print(r)
    print("charge:", charge(c), "RU")
except Exception as e:
    print("ERROR:", str(e).splitlines()[0][:200])
PY
python sorted.py
```

Expected: an error saying the order-by query doesn't have a corresponding composite index. An `ORDER BY` on more than one property needs a composite index. Add one, and at the same time exclude `description` (never filtered or sorted) from the index:

```bash
cat > index.json <<'J'
{"indexingMode": "consistent", "automatic": true,
 "includedPaths": [{"path": "/*"}],
 "excludedPaths": [{"path": "/description/?"}, {"path": "/\"_etag\"/?"}],
 "compositeIndexes": [[{"path": "/category", "order": "ascending"}, {"path": "/price", "order": "descending"}]]}
J
az cosmosdb sql container update -g rg-ai200-labs -a $COSMOS -d shop -n products --idx @index.json -o none
sleep 30
python sorted.py
python load.py q
```

Expected: `sorted.py` now prints five products sorted by category and then by price, and `load.py q` (200 new items, so inserts again, compared like for like) reports a little fewer RU per write than before, because `description` is no longer indexed. Fewer indexed paths means cheaper writes; replacing an existing item costs more than inserting one. Index changes are applied in the background (an index transformation); on a big container, wait for it to finish before relying on the new index.

## 4. Choose consistency per client

```bash
cat > consistency.py <<'PY'
from common import container, charge
for level in ["Session", "Eventual"]:
    c = container(level)
    c.read_item("p10", partition_key="helmets")
    print(level, "read:", charge(c), "RU")
PY
python consistency.py
```

Expected: both reads cost about 1 RU. A client can ask for a weaker consistency than the account default (here the account default is Session), never a stronger one. Strong and Bounded Staleness reads cost twice as many RUs as the weaker levels, which is why most apps use Session.

## Check your work

- `reads.py` shows a point read at about 1 RU and two queries with their charges.
- `sorted.py` failed before the composite index and succeeded after it.
- `load.py q` used a little fewer RU per write than `load.py p`, after `description` was excluded.

## Clean up

```bash
az cosmosdb delete -g rg-ai200-labs -n $COSMOS --yes
rm -f common.py load.py reads.py sorted.py consistency.py index.json
```

If Cloud Shell lost `$COSMOS`, find it with `az cosmosdb list -g rg-ai200-labs --query "[].name" -o tsv`.

## Troubleshooting

- **`Forbidden` with `does not have required RBAC permissions`:** the data-plane role assignment hasn't applied yet; wait a few minutes. Check it with `az cosmosdb sql role assignment list -g rg-ai200-labs -a $COSMOS -o table`.
- **`sorted.py` still fails after the update:** the index transformation hasn't finished. Wait a minute and run it again.
- **`DefaultAzureCredential failed`:** run `az login` again in Cloud Shell, or check that the virtual environment is active.
