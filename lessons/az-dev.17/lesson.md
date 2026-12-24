# RAG with PostgreSQL: semantic retrieval with metadata filters

A customer of a software company asks the support assistant, "How do I reset the router to factory settings?" The company sells three routers, serves hundreds of customers, and keeps old and current manuals. A good answer must come from the right product's current manual, from documents this customer may see, and must say where it came from. In PostgreSQL, that is one query: a vector similarity search with metadata filters.

## The retrieval flow

The general retrieval-augmented generation (RAG) pattern has two halves.

**Ingestion**, ahead of time:

1. Split each document into chunks.
2. Embed each chunk with an embedding model.
3. Store the chunk's text, embedding and metadata (tenant, product, version, document) in a `chunks` table.

**Question time**:

1. Embed the question with the **same** model.
2. Retrieve the top *k* chunks that are closest to the question **and** match the filters.
3. Put those chunks, with their source ids, into the prompt.
4. Ask the model to answer only from them and to cite the sources.

## The filtered query

```python
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb
import numpy as np

register_vector(conn)
rows = conn.execute(
    """
    SELECT c.id, c.content, d.title
    FROM chunks AS c JOIN documents AS d ON d.id = c.document_id
    WHERE c.tenant_id = %s
      AND c.metadata @> %s
    ORDER BY c.embedding <=> %s
    LIMIT 5
    """,
    (tenant_id, Jsonb({"product": "router-x", "status": "current"}),
     np.array(question_embedding))).fetchall()
```

- `tenant_id = %s` restricts the search to this customer's chunks.
- `metadata @> %s` keeps only chunks whose metadata **contains** the given keys and values. A GIN index on `metadata` helps when the filter is selective.
- `ORDER BY embedding <=> %s LIMIT 5` ranks by cosine distance and keeps five.
- Every value is a parameter. The question text and filters come from users, so they never go into the SQL string.

## Filters and approximate indexes

With an HNSW or IVFFlat index, PostgreSQL can walk the index to find the nearest candidates and then apply the `WHERE` filter to them. The index scan only produces a limited number of candidates (for HNSW, up to `hnsw.ef_search`). If the filter is strict, most candidates are thrown away, and you can get **fewer than k rows**, or none, even though matching chunks exist.

Ways to handle it:

- **Iterative index scans** (pgvector 0.8 and later): the scan keeps going until enough rows pass the filter.

```sql
SET hnsw.iterative_scan = strict_order;   -- or relaxed_order, which is faster
```

  `relaxed_order` may return results slightly out of order; re-sort them in an outer query if that matters. `hnsw.max_scan_tuples` limits how far the scan goes. Check which pgvector version your server offers.
- **Partial indexes** for a common, fixed filter, such as `WHERE (metadata ->> 'status') = 'current'`.
- **Partitioning** by tenant, so each tenant's search uses a smaller index.
- For very selective filters, such as one small tenant, an exact search over the filtered rows with a B-tree index on `tenant_id` can be both fast and complete.

## Hybrid search

Vector search finds meaning; keyword search finds exact words, such as product codes and error numbers. **Hybrid search** runs both and merges the lists. **Reciprocal rank fusion (RRF)** scores each chunk by its position in each list, with a constant (commonly 60) that keeps the top few from dominating:

```sql
WITH semantic AS (
  SELECT id, row_number() OVER (ORDER BY dist) AS rnk FROM (
    SELECT id, embedding <=> %(qvec)s AS dist FROM chunks
    WHERE tenant_id = %(tenant)s ORDER BY dist LIMIT 20) s
),
keyword AS (
  SELECT id, row_number() OVER (ORDER BY ts_rank(content_tsv, q) DESC) AS rnk
  FROM chunks, websearch_to_tsquery('english', %(qtext)s) AS q
  WHERE tenant_id = %(tenant)s AND content_tsv @@ q
  ORDER BY rnk LIMIT 20
)
SELECT coalesce(s.id, k.id) AS id,
       coalesce(1.0 / (60 + s.rnk), 0) + coalesce(1.0 / (60 + k.rnk), 0) AS score
FROM semantic s FULL OUTER JOIN keyword k ON s.id = k.id
ORDER BY score DESC LIMIT 5;
```

A chunk found by both searches gets two contributions and rises to the top.

## Embedding inside the database

The **azure_ai** extension lets SQL call Azure OpenAI. After you allow-list and create it, and configure the endpoint and authentication with `azure_ai.set_setting`, `azure_openai.create_embeddings` returns an embedding for text:

```sql
UPDATE chunks
SET embedding = azure_openai.create_embeddings('my-embedding-deployment', content)::vector
WHERE embedding IS NULL;
```

The first argument is your model deployment's name. This is handy for back-filling embeddings without a separate job. Each call goes to the model, so watch the model's rate limits and cost. Check the documentation for the supported authentication options.

## Keep it safe

- **Filter by tenant on every query.** Make the tenant a required argument of your retrieval function, never optional.
- **Row-level security** adds a second guard in the database itself:

```sql
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON chunks
    USING (tenant_id = current_setting('app.tenant_id')::bigint);
```

  The app sets `app.tenant_id` for each transaction with `SELECT set_config('app.tenant_id', %s, true)` with `str(tenant_id)`, because `set_config` needs text. Table owners bypass policies unless you also use `FORCE ROW LEVEL SECURITY`, so the app should connect as a separate role.
- **Prompt with retrieved text only.** Tell the model to answer from the supplied chunks, to say when they don't contain the answer, and to cite chunk or document ids.

## Try it

1. Load chunks for two tenants and two products into a test table with an HNSW index.
2. Run the filtered query for one tenant and product, and check that only matching rows return.
3. Make the filter very strict and compare the row count with `hnsw.iterative_scan` off and on.
4. Clean up: drop the test table, or delete the test server.

## Exam tips

- Filtered vector search: `WHERE` filters plus `ORDER BY embedding <=> %s LIMIT k`, all parameterised.
- Strict filters with an approximate index can return fewer than k rows; iterative index scans address it.
- Hybrid search merges full-text and vector results, for example with reciprocal rank fusion.
- `azure_ai` and `azure_openai.create_embeddings` embed text from SQL.

## Key terms

- **Metadata filter**: a condition on non-vector columns that limits which chunks can be returned.
- **Iterative index scan**: an index scan that continues until enough rows pass the filter.
- **Reciprocal rank fusion**: a way to merge ranked lists by position.
