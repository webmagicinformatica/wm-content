# Lab: Store embeddings in PostgreSQL with pgvector and query them with a filter

**Goal:** create an Azure Database for PostgreSQL flexible server, allow and enable the `vector` extension, store rows with small embeddings, build an HNSW index, and run similarity queries with and without a metadata filter from `psql` and from Python.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 35 minutes. A Burstable **B1ms** server is billed by the hour while it exists, plus its storage (check the current pricing page). Delete the server at the end of the lab.

**Before you start:**

- You need `rg-ai200-labs`, an open Cloud Shell and the virtual environment from the first lab (`source ~/ai200/bin/activate`).
- Register the provider once: `az provider register -n Microsoft.DBforPostgreSQL --wait`
- Choose names and a strong password (keep it only in this shell session):

```bash
PG=pg-ai200-$RANDOM
PGADMIN=labadmin
read -s -p "Admin password: " PGPASS; echo
echo $PG
```

## 1. Create the server

```bash
MYIP=$(curl -s https://api.ipify.org)
az postgres flexible-server create -g rg-ai200-labs -n $PG --location eastus \
  --tier Burstable --sku-name Standard_B1ms --storage-size 32 --version 16 \
  --admin-user $PGADMIN --admin-password "$PGPASS" \
  --public-access $MYIP
```

This takes several minutes. `--public-access` adds a firewall rule only for your Cloud Shell's current public IP. If Cloud Shell reconnects with a new IP, add it again with `az postgres flexible-server firewall-rule create`.

## 2. Allow the vector extension

Flexible server only lets you create extensions that are on its allow-list:

```bash
az postgres flexible-server parameter set -g rg-ai200-labs -s $PG \
  --name azure.extensions --value vector
```

## 3. Create the table and load rows

```bash
export PGHOST=$PG.postgres.database.azure.com PGUSER=$PGADMIN PGPASSWORD="$PGPASS" PGDATABASE=postgres PGSSLMODE=require
psql <<'SQL'
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE chunks (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  content text NOT NULL,
  category text NOT NULL,
  embedding vector(3) NOT NULL
);
INSERT INTO chunks (content, category, embedding) VALUES
 ('How to read your invoice',      'billing', '[0.9,0.1,0.0]'),
 ('Changing your payment card',    'billing', '[0.8,0.2,0.1]'),
 ('Refund timelines',              'billing', '[0.7,0.1,0.3]'),
 ('Annual plan discounts',         'billing', '[0.6,0.3,0.2]'),
 ('Resetting your password',       'tech',    '[0.1,0.9,0.1]'),
 ('Setting up two-step sign-in',   'tech',    '[0.2,0.8,0.2]'),
 ('Fixing a slow connection',      'tech',    '[0.1,0.3,0.9]'),
 ('Exporting your data',           'tech',    '[0.5,0.4,0.4]');
SQL
```

`vector(3)` matches the 3-number embeddings. With a real model you'd use its dimension count, for example `vector(1536)`.

## 4. Index and query

```bash
psql <<'SQL'
CREATE INDEX chunks_embedding_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);

SELECT content, category, round((embedding <=> '[0.85,0.15,0.05]')::numeric, 3) AS distance
FROM chunks ORDER BY embedding <=> '[0.85,0.15,0.05]' LIMIT 3;

SELECT content, category, round((embedding <=> '[0.85,0.15,0.05]')::numeric, 3) AS distance
FROM chunks WHERE category = 'tech' ORDER BY embedding <=> '[0.85,0.15,0.05]' LIMIT 3;
SQL
```

`<=>` is cosine distance (smaller is closer), and the index uses `vector_cosine_ops` to match it. The first query returns three billing rows; the second only tech rows.

## 5. Look at the plan

On a table this small the planner prefers a sequential scan. Turn scans off for this session to see the index plan:

```bash
psql <<'SQL'
SET enable_seqscan = off;
EXPLAIN ANALYZE
SELECT content FROM chunks ORDER BY embedding <=> '[0.85,0.15,0.05]' LIMIT 3;
SQL
```

The plan shows `Index Scan using chunks_embedding_hnsw`. On a large table the index is chosen without this setting.

## 6. Query from Python with parameters

```bash
pip install --quiet "psycopg[binary]"
cat > search.py <<'PY'
import os
import psycopg

query_vector = "[0.85,0.15,0.05]"
with psycopg.connect() as conn:          # uses the PG* environment variables, with sslmode=require
    rows = conn.execute(
        "SELECT content, category FROM chunks WHERE category = %s "
        "ORDER BY embedding <=> %s::vector LIMIT 3",
        ("billing", query_vector)).fetchall()
for content, category in rows:
    print(category, "|", content)
PY
python search.py
```

The values are passed as parameters (`%s`), never pasted into the SQL text. The script prints three billing rows.

## Check your work

- Both `psql` queries return the three nearest rows; the filtered one only from `tech`.
- `EXPLAIN ANALYZE` shows an index scan on `chunks_embedding_hnsw`.
- `search.py` prints three billing rows.

## Clean up

Delete the server; it is billed by the hour while it exists:

```bash
az postgres flexible-server delete -g rg-ai200-labs -n $PG --yes
unset PGPASSWORD PGPASS
```
