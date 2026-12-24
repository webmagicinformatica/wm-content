# Vector similarity search in Azure Managed Redis: indexes and semantic caching

A support chatbot gets the same question many times a day in slightly different words: "How do I reset my password?", "I forgot my password, what now?", "Password reset steps?". Each one costs a model call and a few seconds of waiting. An exact-match cache misses all of them, because the strings differ. A **semantic cache** in Azure Managed Redis compares their meanings instead, and answers the second and third from the cache.

## Modules come first

Vector search in Azure Managed Redis comes from the **RediSearch** module, which is available on the Memory Optimized, Balanced and Compute Optimized tiers but not Flash Optimized. With Redis 7.4, the default version, you choose modules **when you create the cache** and can't add them later. RediSearch also needs the **Enterprise** (or **Non-clustered**) clustering policy; it doesn't work with the OSS policy. Add **RedisJSON** at the same time if you want to store documents as JSON. Newer Redis versions, in preview, include all modules; check the current documentation.

## Create an index

`FT.CREATE` defines an index over keys with a given prefix, and a schema of the fields to index:

```text
FT.CREATE idx:faq ON HASH PREFIX 1 faq: SCHEMA
    question  TEXT
    category  TAG
    updated   NUMERIC
    embedding VECTOR HNSW 6 TYPE FLOAT32 DIM 1536 DISTANCE_METRIC COSINE
```

- **TEXT** fields support full-text search, **TAG** fields support exact filters such as a category or tenant, and **NUMERIC** fields support ranges.
- The **VECTOR** field names an algorithm: **FLAT** (exact, compares every vector; fine for small sets) or **HNSW** (an approximate graph index; fast for large sets).
- The number after the algorithm (`6`) counts the attribute words that follow.
- `TYPE FLOAT32` is the element type, `DIM` must equal your embedding model's dimensions, and `DISTANCE_METRIC` is `COSINE`, `L2` or `IP` (inner product).

Redis indexes every key with the prefix automatically, including keys written later.

## Store vectors

With `ON HASH`, the vector is a hash field holding the raw bytes of the float32 values:

```python
import numpy as np

r.hset("faq:1001", mapping={
    "question": "How do I reset my password?",
    "answer": "Open Settings, choose Security, then Reset password.",
    "category": "account",
    "updated": 1767225600,
    "embedding": np.array(embedding, dtype=np.float32).tobytes(),
})
```

With `ON JSON` (RedisJSON), the vector is a JSON array of numbers, and fields are addressed by JSONPath. Use one form per index. Create the client for binary data without `decode_responses=True`, because the vector bytes are not text.

## Query: KNN with a filter

A K nearest neighbours query combines an optional pre-filter with a KNN clause:

```text
FT.SEARCH idx:faq "(@category:{account})=>[KNN 5 @embedding $vec AS score]"
    PARAMS 2 vec <float32 bytes> SORTBY score RETURN 3 question answer score DIALECT 2
```

- `(@category:{account})` filters on the TAG field first; `*` means no filter.
- `KNN 5 @embedding $vec` returns the five nearest vectors; `AS score` names the distance.
- `PARAMS 2 vec ...` passes the query vector as a parameter; `DIALECT 2` is required for this syntax.
- With `COSINE`, the score is a distance: smaller means more similar.

In redis-py:

```python
from redis.commands.search.query import Query

q = (Query("(@category:{account})=>[KNN 5 @embedding $vec AS score]")
     .sort_by("score").return_fields("question", "answer", "score").dialect(2))
res = r.ft("idx:faq").search(q, query_params={"vec": np.array(qvec, dtype=np.float32).tobytes()})
for doc in res.docs:
    print(doc.question, doc.score)
```

redis-py also has field classes and `create_index` for building indexes from Python. The **RedisVL** library sits on top and provides schemas, vector queries and a ready-made semantic cache class; check its documentation for the current API.

## Semantic caching

Give the cache its own index, for example `idx:cache` over keys with the prefix `cache:`, with a TAG field `tenant` and a VECTOR field `embedding`. The flow for each prompt:

1. **Embed** the user's prompt.
2. **Search** the cache index for the nearest cached prompt, with KNN 1, filtered to the same tenant or model if answers differ between them.
3. If the distance is **below a threshold**, return the cached answer and skip the model.
4. Otherwise **call the model**, return its answer, and **store** the prompt, embedding and answer as a new cache entry with an expiry.

```python
import uuid

def cached_answer(prompt: str, tenant: str) -> str:
    vec = np.array(embed(prompt), dtype=np.float32).tobytes()
    q = (Query(f"(@tenant:{{{tenant}}})=>[KNN 1 @embedding $vec AS score]")
         .return_fields("answer", "score").dialect(2))
    hits = r.ft("idx:cache").search(q, query_params={"vec": vec}).docs
    if hits and float(hits[0].score) < THRESHOLD:
        return hits[0].answer
    answer = call_model(prompt)
    key = f"cache:{uuid.uuid4()}"
    r.hset(key, mapping={"prompt": prompt, "answer": answer, "tenant": tenant, "embedding": vec})
    r.expire(key, 3600)
    return answer
```

Choose the threshold from your own data: test pairs of prompts that should and shouldn't match. Too loose and users get answers to a different question; too strict and the cache rarely hits. Use only safe tenant values (for example, internal ids) inside the query string, and don't cache personalised answers or anything that depends on private data. The **expiry** keeps cached answers from outliving the facts behind them; expired keys leave the index automatically.

## Redis vectors or a database?

| Use Redis vectors for | Use Azure Cosmos DB or PostgreSQL for |
|---|---|
| Low-latency lookups held in memory | The system of record for documents and embeddings |
| Short-lived data with expiries, such as a semantic cache | Durable data, backups and transactions |
| A hot subset of a larger set | Large corpora, joins and rich metadata queries |

Many applications use both: the database for retrieval-augmented generation over all documents, and Redis as a semantic cache in front of the model.

## Try it

Azure Managed Redis has no free tier, so check the current pricing page first.

1. Create a small Balanced cache with **RediSearch** selected and the **Enterprise** clustering policy.
2. Run the `FT.CREATE` command above, store three FAQ entries with `hset`, and run the KNN query with the embedding of a reworded question.
3. Call `cached_answer` twice with two similar prompts and print the score of the second lookup.
4. Clean up: delete the cache.

## Exam tips

- RediSearch: choose it **at creation**, on an in-memory tier, with the **Enterprise** (not OSS) clustering policy.
- `FT.CREATE` with a `VECTOR` field: `FLAT` or `HNSW`, `TYPE FLOAT32`, `DIM`, `DISTANCE_METRIC`.
- KNN queries use `=>[KNN k @field $vec]`, `PARAMS`, and `DIALECT 2`.
- A semantic cache returns a stored answer when a new prompt is close enough, saving a model call.

## Key terms

- **KNN query**: a search for the k vectors nearest to a query vector.
- **TAG field**: an exact-match field used for filters.
- **Semantic cache**: a cache keyed by meaning, using vector distance.
