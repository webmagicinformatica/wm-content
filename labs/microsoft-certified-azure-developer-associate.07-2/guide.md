# Lab: Process new and updated items from the Cosmos DB change feed in Python

**Goal:** react to changes in Azure Cosmos DB: read the change feed from the beginning, save the continuation token like a lease, then insert and update items and process only what changed since your last read, the pattern a change feed processor automates.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 25 minutes. A serverless account bills per RU consumed: a few hundred RU, a fraction of a cent. Delete the account at the end.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment (`source ~/ai200/bin/activate`).
- Choose a unique account name: `COSMOS=cosmos-ai200cf-$RANDOM; echo $COSMOS`

## 1. Create the account, a container and data access

```bash
az cosmosdb create -g rg-ai200-labs -n $COSMOS --locations regionName=eastus --capabilities EnableServerless
az cosmosdb sql database create -g rg-ai200-labs -a $COSMOS -n shop
az cosmosdb sql container create -g rg-ai200-labs -a $COSMOS -d shop -n orders --partition-key-path /customerId
ME=$(az ad signed-in-user show --query id -o tsv)
az cosmosdb sql role assignment create -g rg-ai200-labs -a $COSMOS \
  --role-definition-id 00000000-0000-0000-0000-000000000002 --principal-id $ME --scope "/"
export COSMOS_ENDPOINT=$(az cosmosdb show -g rg-ai200-labs -n $COSMOS --query documentEndpoint -o tsv)
pip install --quiet "azure-cosmos>=4.7"
```

## 2. Write some orders

```bash
cat > orders.py <<'PY'
import os, sys
from azure.cosmos import CosmosClient
from azure.identity import DefaultAzureCredential

c = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential()) \
    .get_database_client("shop").get_container_client("orders")
action = sys.argv[1]
if action == "create":
    for i, cust in enumerate(["c1", "c2", "c3"], start=1):
        c.upsert_item({"id": f"o{i}", "customerId": cust, "status": "new", "total": 10 * i})
    print("created o1, o2, o3")
elif action == "update":
    item = c.read_item("o2", partition_key="c2"); item["status"] = "shipped"; c.upsert_item(item)
    c.upsert_item({"id": "o4", "customerId": "c1", "status": "new", "total": 99})
    print("updated o2, created o4")
PY
python orders.py create
```

## 3. Read the change feed and keep a lease

```bash
cat > feed.py <<'PY'
import os, json, pathlib
from azure.cosmos import CosmosClient
from azure.identity import DefaultAzureCredential

c = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential()) \
    .get_database_client("shop").get_container_client("orders")
lease = pathlib.Path("lease.json")
if lease.exists():
    token = json.loads(lease.read_text())["continuation"]
    changes = c.query_items_change_feed(continuation=token)
    print("reading changes since the saved continuation")
else:
    changes = c.query_items_change_feed(start_time="Beginning")
    print("first run: reading from the beginning")
count = 0
for item in changes:
    count += 1
    print(f"  handle {item['id']} customer={item['customerId']} status={item['status']}")
token = c.client_connection.last_response_headers["etag"]
lease.write_text(json.dumps({"continuation": token}))
print(f"processed {count} change(s); lease saved")
PY
python feed.py
python feed.py
```

Expected: the first run prints the three orders and saves `lease.json`; the second run processes `0` changes, because nothing changed since the saved continuation.

## 4. Change data and process only the changes

```bash
python orders.py update
python feed.py
```

Expected: exactly two changes: `o2` with status `shipped` (the latest version of an updated item) and the new `o4`. Orders `o1` and `o3` aren't processed again.

Read what you've built and what the managed options add:

- The change feed shows inserts and updates in order within each partition key; in the default **latest version** mode it doesn't show deletes (use a soft-delete flag with a TTL, or the **all versions and deletes** mode).
- `lease.json` is your lease. A **change feed processor** (in the .NET and Java SDKs) or an **Azure Functions Cosmos DB trigger** stores leases in a lease container, splits the work across instances and retries failed batches for you. In Python, the Functions trigger is the usual choice.

## Check your work

- The first `feed.py` run processed 3 changes, the second 0, and the run after `orders.py update` exactly 2.

## Clean up

```bash
az cosmosdb delete -g rg-ai200-labs -n $COSMOS --yes
rm -f lease.json orders.py feed.py
```

## Troubleshooting

- **`TypeError` about `start_time`:** your `azure-cosmos` is older than 4.7. Run `pip install --upgrade azure-cosmos`.
- **The second run shows the items again:** the continuation wasn't saved; check `lease.json` exists and holds a token.
- **`Forbidden` with RBAC permissions:** wait a few minutes for the data-plane role assignment to apply.
