# pgvector indexes: HNSW, IVFFlat, DiskANN and cutting query latency

A search over a few thousand chunks returns in milliseconds. Six months later the table holds millions of rows, the same query takes seconds, and the database CPU is busy all day. Nothing is broken. Every query is comparing the question's embedding with every stored embedding. An approximate vector index fixes that, as long as you choose and tune it with care.

## Distance operators

After `CREATE EXTENSION vector`, pgvector adds three main distance operators. Smaller always means closer:

| Operator | Distance | Operator class for indexes |
|---|---|---|
| `<->` | Euclidean (L2) | `vector_l2_ops` |
| `<=>` | Cosine distance | `vector_cosine_ops` |
| `<#>` | Negative inner product | `vector_ip_ops` |

`<#>` returns the inner product multiplied by minus one, so that ascending order still puts the best match first. Many embedding models return normalised vectors, and for those cosine distance and inner product give the same ranking. A nearest-neighbour query looks like this:

```python
rows = conn.execute(
    "SELECT id, content FROM chunks ORDER BY embedding <=> %s::vector LIMIT 5",
    (str(question_embedding),)).fetchall()
```

The `pgvector` Python package can register the type with `register_vector(conn)`, so you can pass a NumPy array instead of a string.

## Exact or approximate

With no vector index, PostgreSQL computes the distance to every row and sorts them. The result is **exact**: perfect recall. But the work grows with the table, and a large table means a slow, CPU-heavy query.

An **approximate nearest neighbour (ANN)** index looks at only a small part of the data. It is far faster, and it may occasionally miss a true neighbour. The share of true neighbours it finds is called **recall**. Tuning is a trade between recall and latency.

## HNSW

**HNSW** (hierarchical navigable small world) builds a layered graph. Each vector is linked to nearby vectors; a search enters at the sparse top layer and hops toward the query, layer by layer, until it reaches the closest neighbours.

```sql
CREATE INDEX chunks_embedding_hnsw ON chunks
USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);

SET hnsw.ef_search = 100;
```

- `m`: links per node. More links, better recall, bigger index. The default is 16.
- `ef_construction`: how many candidates are considered while building. Higher means a better graph and a slower build. The default is 64.
- `hnsw.ef_search`: candidates kept during a query. Higher means better recall and more latency. The default is 40, and it also caps how many rows one index scan can return (unless iterative index scans, pgvector 0.8+, are turned on). Set it per session, or per transaction with `SET LOCAL`.

HNSW gives the best speed and recall trade-off in most cases, and you can build it on an empty table. It uses more memory and builds more slowly than IVFFlat.

## IVFFlat

**IVFFlat** divides the vectors into `lists` clusters around centre points. A query compares against the centres, then searches only the closest `ivfflat.probes` lists.

```sql
CREATE INDEX chunks_embedding_ivf ON chunks
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 1000);

SET ivfflat.probes = 30;
```

The centres are learned from the rows present at build time, so **build it after the data is loaded**. An IVFFlat index built on an empty or tiny table gives poor recall. The pgvector documentation suggests starting points for `lists` and `probes` based on the row count. IVFFlat builds faster and uses less memory than HNSW, but its recall at the same speed is usually lower, and it may need rebuilding after large changes in the data.

## DiskANN on Azure

Azure Database for PostgreSQL offers the **pg_diskann** extension, which adds a **DiskANN** index. DiskANN is a graph index designed to keep most of its structure on disk while staying fast, so it suits very large sets of vectors and servers where memory is the limit. Allow-list `pg_diskann` in `azure.extensions`, create the extension, then:

```sql
CREATE INDEX chunks_embedding_diskann ON chunks USING diskann (embedding vector_cosine_ops);
```

Queries use the same `<=>` operator. Check the current documentation for its tuning parameters and the regions and versions that support it.

## Match the operator class

An index serves one distance. A `vector_cosine_ops` index serves `ORDER BY embedding <=> ...`, not `<->`. If the operator in the query doesn't match the index, PostgreSQL falls back to a full scan without an error. The query also needs `ORDER BY` with the operator and a `LIMIT`.

## Reduce memory and compute

- **halfvec**: index a half-precision copy, for example `USING hnsw ((embedding::halfvec(1536)) halfvec_cosine_ops)`, and use the same expression in the query. The index is about half the size.
- **Binary quantization**: index `binary_quantize(embedding)` as a `bit` value with `bit_hamming_ops`, fetch extra candidates, then re-rank them by the full vector. Very small and fast, with a re-ranking step.

## Measure

- `EXPLAIN ANALYZE` should show **Index Scan using chunks_embedding_hnsw**, not **Seq Scan**.
- **Recall check**: for a sample of questions, compare the indexed results with exact results. To get exact results, run the query inside a transaction with `SET LOCAL enable_indexscan = off`.
- **Faster builds**: raise `maintenance_work_mem` so the graph fits in memory during the build, and raise `max_parallel_maintenance_workers` for parallel builds. Use `CREATE INDEX CONCURRENTLY` on a live table so writes are not blocked.

## Try it

1. Load a few thousand embeddings into a test table.
2. Run a top 5 query with `EXPLAIN ANALYZE` and note the Seq Scan and time.
3. Create the HNSW index with `vector_cosine_ops` and run the query again.
4. Try `hnsw.ef_search` at 20 and at 200 and compare time and results with an exact query.
5. Clean up: drop the index and table, or delete the test server.

## Exam tips

- Know the operators: `<->` L2, `<=>` cosine, `<#>` negative inner product; the operator class must match.
- HNSW: `m`, `ef_construction`, query-time `hnsw.ef_search`; best recall, more memory.
- IVFFlat: `lists`, `ivfflat.probes`; build after loading data.
- DiskANN on Azure comes from the `pg_diskann` extension and suits large sets under memory limits.

## Key terms

- **ANN index**: an index that finds most, not always all, nearest neighbours, quickly.
- **Recall**: the share of true nearest neighbours a search returns.
- **Operator class**: tells an index which distance it serves.
