# Modelling PostgreSQL schemas for AI workloads: tables, data types and indexes

A support assistant must answer from a few thousand manuals, each split into short passages. Every answer must cite its source, show only the current product version, and never mix one customer's documents with another's. Those needs are not solved by the vector search alone. They are solved by the tables, types, constraints and ordinary indexes around the embeddings.

## Two tables: documents and chunks

A common design keeps one row per source document and one row per chunk:

```sql
CREATE TABLE documents (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id   bigint      NOT NULL,
    title       text        NOT NULL,
    source      text        NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE chunks (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id  bigint NOT NULL REFERENCES documents (id) ON DELETE CASCADE,
    tenant_id    bigint NOT NULL,
    chunk_index  integer NOT NULL CHECK (chunk_index >= 0),
    content      text   NOT NULL,
    embedding    vector(1536),
    metadata     jsonb  NOT NULL DEFAULT '{}',
    content_tsv  tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    UNIQUE (document_id, chunk_index)
);
```

The document holds what is true of the whole source: title, location, date. The chunk holds the text that is retrieved, its embedding and the metadata used to filter it. `vector(1536)` assumes a model that returns 1,536 dimensions; use your model's number. A model change usually means a new column or table and a full re-embed.

## Choosing data types

| Need | Type | Why |
|---|---|---|
| Keys | `bigint` identity, or `uuid` | Identity is compact and ordered; `uuid` suits keys generated outside the database |
| Text | `text` | Same storage as `varchar` in PostgreSQL; add a `CHECK` if you need a length limit |
| Times | `timestamptz` | Stores an absolute moment; avoids time zone confusion |
| Flexible metadata | `jsonb` | Binary JSON that can be indexed and queried with operators such as `@>` |
| Short lists | arrays, such as `text[]` | Tags or labels without a separate table |
| Embeddings | `vector(n)` | From the pgvector extension; `n` must match the model |
| Smaller embeddings | `halfvec(n)` | Half-precision values: about half the storage, usually with little loss of recall |

A `vector` stores four bytes per dimension and a `halfvec` two. For a large table that difference decides how much of the index fits in memory. pgvector also limits how many dimensions an index can cover, and the limit is higher for `halfvec`; check the pgvector documentation for the current figures.

## Constraints

Constraints keep bad rows out, so your retrieval code doesn't have to guard against them:

- **Primary keys** identify rows and get an index automatically.
- **Foreign keys** tie each chunk to its document. `ON DELETE CASCADE` removes a document's chunks when the document is deleted, so no orphan chunks remain to be retrieved.
- **NOT NULL** on content and tenant prevents empty or unowned chunks.
- **CHECK** rules express simple facts, such as a non-negative `chunk_index`.

PostgreSQL does not index foreign key columns for you. Add an index on `chunks (document_id)` so deletes and joins stay fast.

## Ordinary indexes

The vector index is only one of several. Each of these serves a specific query:

```sql
CREATE INDEX chunks_document_idx ON chunks (document_id);
CREATE INDEX documents_tenant_created_idx ON documents (tenant_id, created_at);
CREATE INDEX chunks_metadata_idx ON chunks USING gin (metadata jsonb_path_ops);
CREATE INDEX chunks_tsv_idx ON chunks USING gin (content_tsv);
CREATE INDEX chunks_current_idx ON chunks (tenant_id)
    WHERE (metadata ->> 'status') = 'current';
```

- **B-tree** (the default) serves equality and ranges: `tenant_id = %s`, `created_at > %s`, and sorting.
- A **composite** B-tree on `(tenant_id, created_at)` serves queries that filter on the tenant and then on a date range. Put the equality column first.
- **GIN** on `jsonb` serves containment, such as `metadata @> '{"product": "router"}'`. The `jsonb_path_ops` operator class is smaller and faster for `@>` but supports fewer operators.
- **GIN** on a `tsvector` serves full-text search with `@@`.
- A **partial** index covers only rows that match its `WHERE`, so it is small and fast for a common filter.

Every index costs write time and storage, so add one for a query you actually run.

## Read the plan

`EXPLAIN ANALYZE` runs a query and shows how PostgreSQL executed it:

```sql
EXPLAIN ANALYZE
SELECT id FROM chunks WHERE metadata @> '{"product": "router"}';
```

Look for **Index Scan** or **Bitmap Index Scan** on the index you expected, and compare estimated with actual rows. A **Seq Scan** on a large table, where you expected an index, means the index is missing, or the filter doesn't match it, or the planner thinks scanning is cheaper. Run `ANALYZE chunks` after a large load so the planner has fresh statistics.

## Normalise or copy metadata?

Normalised design keeps product and status on the document only. That avoids duplicates, but every filtered vector search then needs a join. For retrieval, it is common to **denormalise**: copy the few fields you filter on (tenant, product, language, status) onto each chunk, in columns or in `metadata`. The search then filters one table. The cost is keeping copies in step when a document changes, which you handle in the same transaction that updates the document.

## Partitioning, briefly

When a table grows very large, **declarative partitioning** splits it into smaller tables behind one name: by `LIST (tenant_id)` for a few large tenants, or by `RANGE (created_at)` for time-based data that you drop when it expires. Queries that filter on the partition key touch only the matching partitions, and each partition gets its own, smaller indexes. The partition key must be part of the primary key. Start without partitions and add them when size demands it.

## Try it

1. On a test server with `vector` allow-listed, run `CREATE EXTENSION vector` and create the two tables.
2. Insert a few documents and chunks with different `metadata` values.
3. Run the `EXPLAIN ANALYZE` query before and after creating the GIN index on `metadata`.
4. Delete one document and confirm its chunks are gone.
5. Clean up: drop both tables, or delete the test server.

## Exam tips

- Match `vector(n)` to the embedding model's dimensions; `halfvec` halves storage.
- `jsonb` with a **GIN** index serves `@>` metadata filters; B-tree serves equality and ranges.
- `ON DELETE CASCADE` removes chunks with their document; index the foreign key column yourself.
- Use `EXPLAIN ANALYZE` to tell an index scan from a sequential scan.

## Key terms

- **Chunk**: a short passage of a document, stored with its embedding.
- **jsonb**: binary JSON that PostgreSQL can index and query.
- **GIN index**: an inverted index for values with many parts, such as JSON and text.
- **Partial index**: an index over the rows that match a condition.
