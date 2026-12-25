# Lab: Create a Firestore database, query it, schedule backups and recover a deleted document with a clone

**Goal:** run a serverless document database day to day. You create a Firestore database in Native mode, write and query documents with the Python client, add a daily backup schedule, then "lose" a document and get it back by cloning the database as it was a few minutes earlier.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. A named Firestore database is billed per operation and per GB stored; this lab's few dozen reads and writes and a clone of a few kilobytes cost a fraction of a cent. Delete both databases at the end.

**Before you start:** watch the lesson "AlloyDB, Spanner, Firestore and Bigtable: querying, backing up and restoring". Continue in the project from the first lab. This lab creates a database named `ace-orders`, so it doesn't touch a `(default)` database you may use elsewhere.

## Step 1: Create the database

```bash
gcloud services enable firestore.googleapis.com
export PROJECT_ID=$(gcloud config get-value project)
gcloud firestore databases create --database=ace-orders --location=us-central1 \
  --type=firestore-native --enable-pitr
gcloud firestore databases describe --database=ace-orders \
  --format="yaml(name,type,locationId,pointInTimeRecoveryEnablement)"
```

The output shows `type: FIRESTORE_NATIVE`, `locationId: us-central1` and `POINT_IN_TIME_RECOVERY_ENABLED`. Point-in-time recovery keeps 7 days of versions, so you can read or clone the database as it was at any whole minute in that window.

## Step 2: Write and query documents

1. Set up the Python client:

   ```bash
   mkdir -p ~/fs-lab && cd ~/fs-lab
   python3 -m venv .venv && source .venv/bin/activate
   pip install --quiet google-cloud-firestore
   ```

2. Write five orders:

   ```bash
   cat > write.py <<'EOF'
   import os
   from google.cloud import firestore

   db = firestore.Client(project=os.environ["PROJECT_ID"], database="ace-orders")
   orders = [
       ("o-1001", "alice", 120, "shipped"),
       ("o-1002", "bob", 45, "pending"),
       ("o-1003", "alice", 300, "pending"),
       ("o-1004", "chen", 80, "shipped"),
       ("o-1005", "dina", 15, "cancelled"),
   ]
   for order_id, customer, total, status in orders:
       db.collection("orders").document(order_id).set(
           {"customer": customer, "total": total, "status": status})
   print("Wrote", len(orders), "orders")
   EOF
   python write.py
   ```

   It prints `Wrote 5 orders`.

3. Query the pending orders over 40:

   ```bash
   cat > query.py <<'EOF'
   import os
   from google.cloud import firestore
   from google.cloud.firestore_v1.base_query import FieldFilter

   db = firestore.Client(project=os.environ["PROJECT_ID"], database="ace-orders")
   q = (db.collection("orders")
          .where(filter=FieldFilter("status", "==", "pending"))
          .where(filter=FieldFilter("total", ">", 40)))
   for doc in q.stream():
       print(doc.id, doc.to_dict())
   EOF
   python query.py
   ```

   It prints `o-1002` and `o-1003`. A query that combines an equality and a range filter on different fields needs a composite index. If you see an error with a link to create one, open the link, select **Create index**, wait until it is ready (a minute or two) and run the query again.

**UI alternative:** **Firestore > ace-orders > Firestore Studio** shows the `orders` collection, its documents, and a query builder.

## Step 3: Schedule backups

```bash
gcloud firestore backups schedules create --database=ace-orders \
  --recurrence=daily --retention=7d
gcloud firestore backups schedules list --database=ace-orders
```

The list shows one daily schedule with a retention of `604800s`. The first backup runs within a day; restoring a backup creates a new database with `gcloud firestore databases restore`. For the last few minutes, point-in-time recovery is quicker, as the next step shows.

## Step 4: Delete a document by mistake

1. Note the current time to the minute, then wait a minute:

   ```bash
   export BEFORE=$(date -u +%Y-%m-%dT%H:%M:00Z)
   echo $BEFORE
   sleep 70
   ```

2. Delete an order:

   ```bash
   python - <<'EOF'
   import os
   from google.cloud import firestore
   firestore.Client(project=os.environ["PROJECT_ID"], database="ace-orders").collection("orders").document("o-1003").delete()
   print("Deleted o-1003")
   EOF
   python query.py
   ```

   Only `o-1002` is left in the query result.

## Step 5: Recover it from a clone

Clone the database as it was at `$BEFORE` into a new database:

```bash
gcloud firestore databases clone \
  --source-database=projects/${PROJECT_ID}/databases/ace-orders \
  --snapshot-time=$BEFORE \
  --destination-database=ace-orders-recovered
```

The command starts a long-running operation and returns at once, before the clone is ready. Wait until the new database can be described (a tiny database clones in a few minutes):

```bash
until gcloud firestore databases describe --database=ace-orders-recovered --format="value(name)" 2>/dev/null; do sleep 20; done
```

Then read the lost document from the clone and copy it back:

```bash
python - <<'EOF'
import os
from google.cloud import firestore
src = firestore.Client(project=os.environ["PROJECT_ID"], database="ace-orders-recovered").collection("orders").document("o-1003").get()
print("In the clone:", src.to_dict())
firestore.Client(project=os.environ["PROJECT_ID"], database="ace-orders").collection("orders").document("o-1003").set(src.to_dict())
print("Restored o-1003")
EOF
python query.py
```

The clone has `o-1003` with `total` 300, and the query on `ace-orders` shows both orders again. Cloning didn't touch the live database: you chose what to copy back.

Write down for your notes the three recovery tools: point-in-time reads and clones for the last 7 days, scheduled backups for longer, and exports to Cloud Storage (`gcloud firestore export`) for copies outside Firestore or for analytics.

## Check your work

- `ace-orders` has point-in-time recovery on and a daily backup schedule.
- The query returned `o-1002` and `o-1003`, then only `o-1002`, then both again.
- `ace-orders-recovered` held the deleted document.

## Clean up

```bash
SCHEDULE=$(gcloud firestore backups schedules list --database=ace-orders --format="value(name)")
gcloud firestore backups schedules delete --database=ace-orders --backup-schedule=${SCHEDULE##*/} --quiet
gcloud firestore databases delete --database=ace-orders-recovered --quiet
gcloud firestore databases delete --database=ace-orders --quiet
deactivate; rm -rf ~/fs-lab
```

If a backup was already taken, list it with `gcloud firestore backups list --location=us-central1` and delete it with `gcloud firestore backups delete`.

## Troubleshooting

- **`The query requires an index`.** Open the link in the error and create the composite index, or create it in **Firestore > ace-orders > Indexes**.
- **The clone fails with `snapshot time ... must be a whole minute`.** `$BEFORE` must end in `:00Z`. Check it with `echo $BEFORE`; if you opened a new tab, set it again to a time before the delete.
- **The read of the clone says the database is not found.** The clone is still being created. Run the `until` loop again and wait.
- **`Database ID ... already exists` when creating.** Database IDs can't be reused for a while after a delete. Use another name, for example `ace-orders-2`, in every command.
