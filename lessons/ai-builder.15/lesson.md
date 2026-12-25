# Better retrieval with hybrid search and metadata filters

TrailMart's help centre has a notice about a faulty batch of camping stoves, listing the affected orders: TM-51842, TM-51843 and TM-51907. A customer asks, "Is there a problem with my order TM-51843?" Vector search returns a notice about *delayed* orders first, because to an embedding model, one list of order numbers looks much like another. The right passage was in the index all along.

## Two kinds of search, two blind spots

- **Vector search** compares embeddings, so it finds **meaning**: "return policy" matches "send it back", and "my boots leak" matches "waterproofing". It is weak on **exact tokens**: order numbers like `TM-51843`, product codes, error codes and rare names, because their embeddings are fuzzy.
- **Keyword search** with **BM25** (a classic ranking formula that scores documents by how often the query's words appear, weighted by how rare those words are) finds **exact terms** reliably. A rare token such as `TM-51843` gets a high weight. It misses **paraphrases**: "send it back" doesn't match "returns".

Support questions mix both kinds, often in one sentence.

## Hybrid search and reciprocal rank fusion

**Hybrid search** runs both searches and merges the two ranked lists. The usual way to merge is **reciprocal rank fusion (RRF)**:

```text
score(chunk) = sum over the lists of  1 / (k + rank of the chunk in that list)
```

with `k` commonly set to 60. A chunk ranked high in either list scores well; a chunk ranked high in both scores best. RRF uses only ranks, not raw scores, which is useful because BM25 scores and cosine similarities are on completely different scales.

```python
def hybrid_search(q, k=8):
    fused = {}
    for results in (vector_search(q, k), bm25_search(q, k)):
        for rank, chunk in enumerate(results, start=1):
            fused[chunk["id"]] = fused.get(chunk["id"], 0) + 1 / (60 + rank)
    return sorted(fused, key=fused.get, reverse=True)[:k]
```

Most vector databases and search engines support hybrid search directly, for example **PostgreSQL** with the pgvector extension plus full-text search, **OpenSearch**, **Elasticsearch**, **Weaviate** and **Qdrant**. Check how each one merges the lists and which options it offers.

## Metadata filters

A **metadata filter** narrows the search **before** ranking, using fields stored with each chunk:

- product line or category ("tents", "footwear");
- language;
- document type (policy, FAQ, manual);
- date (only current policies);
- the customer's own records (only this customer's orders and tickets).

Filters remove whole classes of wrong answers: a question about tent care can't retrieve a boots page if the filter says `product_line: tents`, because the router knows the question is about tents. A broad filter such as `category: product` would not be enough, since boots are products too. The last item on the list is different in kind: filtering by customer is not just for quality, it is **access control**, and it must happen in retrieval, never only in the prompt.

## Query rewriting

Follow-up questions are often useless as search queries: "What about the blue one?" or "And for boots?" Before searching, **rewrite the question into a standalone query** using the conversation: "What is the return window for the blue Monsoon rain jacket?" A small, cheap model call usually does this well.

## Measure retrieval on its own

Don't judge retrieval only by the final answers. For a set of questions with known right chunks, measure **hit rate at k**: how often the right chunk appears in the top k results. Compare vector, BM25 and hybrid on the same set. If the right chunk isn't retrieved, no prompt or model can fix the answer.

## Worked example: the stove notice

Question: "Is there a problem with my order TM-51843?"

| Rank | Vector search | BM25 | Hybrid (RRF) |
|---|---|---|---|
| 1 | Notice: delayed orders | Payments > Invoices (shares "order" and "my") | **Notice: camping stoves** |
| 2 | **Notice: camping stoves** | **Notice: camping stoves** | Notice: rain jackets |
| 3 | Notice: tent poles | Payments > Failed payments | Returns > Damaged or wrong items |

Only the top three of each list are shown. Each list is 8 deep, so the hybrid ranks also count chunks that both lists place further down, such as the rain-jackets notice and the damaged-items page.

Vector search ranks the stove notice second, behind another list of order numbers. BM25 finds the exact token but also ranks an unrelated page first. RRF rewards the chunk that both lists rank well, so the stove notice comes first. With a reranker after it (the next step in the pipeline), the order of the rest matters even less.

## Try it

1. Index a few documents that contain codes or ids (product codes, order numbers, error codes).
2. Ask three questions that quote a code exactly and three that paraphrase a topic.
3. Run vector search, BM25 and a simple RRF merge, and note the rank of the right chunk each time.
4. Add one metadata filter and see which wrong results disappear. Nothing to clean up.

## Common mistakes

- Relying on vector search alone in a domain full of codes and ids.
- Merging raw BM25 and cosine scores directly, although they use different scales.
- Enforcing customer data access in the prompt instead of in a retrieval filter.
- Searching with "what about the blue one?" instead of a rewritten query.
- Never measuring retrieval separately from answers.

## Key terms

- **BM25**: a keyword ranking formula based on term frequency and rarity.
- **Hybrid search**: combining keyword and vector search results.
- **Reciprocal rank fusion (RRF)**: merging ranked lists by summing 1 / (k + rank).
- **Metadata filter**: a condition on stored fields that narrows the search before ranking.
- **Hit rate at k**: the share of questions whose right chunk appears in the top k results.
