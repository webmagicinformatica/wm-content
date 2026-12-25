# Lab: Cache with expiry and invalidation, then run a vector search in Azure Managed Redis

**Goal:** create an Azure Managed Redis instance with the RediSearch module, connect from Python with your Microsoft Entra identity (no access keys), implement cache-aside with a time to live (TTL) and explicit invalidation, then build a vector index and run a K-nearest-neighbour (KNN) similarity query with a filter.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 35 minutes. The smallest Balanced size, **B0**, costs about 2 US cents an hour in East US (check the current pricing page). Delete it as soon as you finish.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Choose a unique name: `REDIS=redis-ai200-$RANDOM; echo $REDIS`
- The embeddings here have only 3 numbers, so no model is needed; real embeddings have hundreds of dimensions and the code is the same.

## 1. Create the instance with RediSearch

```bash
az provider register -n Microsoft.Cache --wait
az extension add --name redisenterprise --upgrade
az redisenterprise create -g rg-ai200-labs -n $REDIS --location eastus --sku Balanced_B0 \
  --public-network-access Enabled --clustering-policy EnterpriseCluster --eviction-policy NoEviction \
  --modules name=RediSearch
az redisenterprise show -g rg-ai200-labs -n $REDIS --query "{state:provisioningState, host:hostName}" -o table
```

Creation takes up to 15 minutes. Expected: state `Succeeded` and a host name ending in `.redis.azure.net`. Modules can only be chosen at create time, and RediSearch needs the **Enterprise** (or non-clustered) clustering policy and **NoEviction**. Access keys are disabled by default, so clients sign in with Microsoft Entra ID. (Public network access is fine for a short lab; production instances use private endpoints.)

## 2. Give your identity data access

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
az redisenterprise database access-policy-assignment create -g rg-ai200-labs --cluster-name $REDIS \
  --database-name default -n learner --access-policy-name default --object-id $ME
export REDIS_HOST=$(az redisenterprise show -g rg-ai200-labs -n $REDIS --query hostName -o tsv)
pip install --quiet redis redis-entraid
```

The `default` access policy gives full data access. The `redis-entraid` package gets a Microsoft Entra token with `DefaultAzureCredential` and refreshes it before it expires; the token is the password, and your object ID is the user name.

## 3. Cache-aside with expiry and invalidation

```bash
cat > conn.py <<'PY'
import os, redis
from redis_entraid.cred_provider import create_from_default_azure_credential

def connect():
    provider = create_from_default_azure_credential(("https://redis.azure.com/.default",))
    return redis.Redis(host=os.environ["REDIS_HOST"], port=10000, ssl=True,
                       credential_provider=provider, decode_responses=True)
PY
cat > cache.py <<'PY'
import time, json
from conn import connect

r = connect()
print("PING:", r.ping())

def slow_db_lookup(product_id):
    time.sleep(2)  # pretend this is an expensive database query
    return {"id": product_id, "name": "Trail helmet", "price": 89.0}

def get_product(product_id):
    key = f"product:{product_id}"
    cached = r.get(key)
    if cached:
        return json.loads(cached), "cache hit"
    value = slow_db_lookup(product_id)
    r.set(key, json.dumps(value), ex=30)   # time to live: 30 seconds
    return value, "cache miss"

for attempt in range(2):
    t = time.time(); value, how = get_product(42)
    print(f"{how}: {value['name']} in {time.time()-t:.2f}s, TTL {r.ttl('product:42')}s")

r.delete("product:42")                     # invalidate after the price changes
print("after invalidation:", get_product(42)[1])
PY
python cache.py
```

Expected: `PING: True`, a cache miss taking about 2 seconds, a cache hit in a few milliseconds with a TTL just under 30, then a miss again after the explicit `delete`. A TTL bounds how stale data can get; deleting (or overwriting) the key when the source changes keeps it fresh.

## 4. Build a vector index and query it

```bash
cat > vectors.py <<'PY'
import numpy as np
from redis.commands.search.field import TagField, TextField, VectorField
from redis.commands.search.index_definition import IndexDefinition, IndexType
from redis.commands.search.query import Query
from conn import connect

r = connect()
docs = [
    ("doc:1", "Reset your password from the sign-in page", "account", [0.9, 0.1, 0.0]),
    ("doc:2", "Change the email address on your account", "account", [0.8, 0.2, 0.1]),
    ("doc:3", "Track an order that hasn't arrived", "orders", [0.1, 0.9, 0.1]),
    ("doc:4", "Return a damaged item for a refund", "orders", [0.0, 0.7, 0.6]),
]
try:
    r.ft("idx:docs").dropindex(delete_documents=True)
except Exception:
    pass
r.ft("idx:docs").create_index(
    [TextField("text"), TagField("category"),
     VectorField("embedding", "HNSW", {"TYPE": "FLOAT32", "DIM": 3, "DISTANCE_METRIC": "COSINE"})],
    definition=IndexDefinition(prefix=["doc:"], index_type=IndexType.HASH))
for key, text, cat, vec in docs:
    r.hset(key, mapping={"text": text, "category": cat,
                         "embedding": np.array(vec, dtype=np.float32).tobytes()})

question = np.array([0.85, 0.15, 0.05], dtype=np.float32).tobytes()   # "I forgot my password"
for label, flt in [("all", "*"), ("orders only", "@category:{orders}")]:
    q = (Query(f"({flt})=>[KNN 2 @embedding $vec AS score]").sort_by("score")
         .return_fields("text", "category", "score").dialect(2))
    print(label)
    for d in r.ft("idx:docs").search(q, query_params={"vec": question}).docs:
        print(f"  {float(d.score):.3f}  [{d.category}] {d.text}")
PY
pip install --quiet numpy
python vectors.py
```

Expected: for `all`, the two `account` documents (password reset first) with the smallest cosine distances; for `orders only`, the two `orders` documents, because the tag filter is applied before the KNN search (a hybrid query). Each hash stores the vector as raw `FLOAT32` bytes, and the HNSW index finds approximate nearest neighbours quickly; `FLAT` would compare every vector exactly.

## Check your work

- `cache.py` shows miss, hit (with a TTL), then miss after invalidation.
- `vectors.py` returns the account documents first unfiltered and only order documents with the filter.

## Clean up

```bash
az redisenterprise delete -g rg-ai200-labs -n $REDIS --yes --no-wait
```

If Cloud Shell lost `$REDIS`, find it with `az redisenterprise list -g rg-ai200-labs --query "[].name" -o tsv`. Check a few minutes later that it's gone.

## Troubleshooting

- **`az redisenterprise create` fails for B0 or the module:** use `--sku Balanced_B1` (about twice the price) or another region.
- **`WRONGPASS` or `invalid username-password pair`:** the access policy assignment hasn't applied yet, or `DefaultAzureCredential` picked another identity. Wait a minute; check with `az redisenterprise database access-policy-assignment list -g rg-ai200-labs --cluster-name $REDIS --database-name default -o table`.
- **`ModuleNotFoundError: redis.commands.search.index_definition`:** an older `redis` package uses `redis.commands.search.indexDefinition`; run `pip install --upgrade redis`.
- **`unknown command 'FT.CREATE'`:** the instance was created without RediSearch; modules can't be added later, so delete and recreate it.
