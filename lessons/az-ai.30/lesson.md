# Keyword, vector, hybrid and semantic search for grounding

A travel company's assistant answers questions from its help articles. One customer asks about "booking reference TX-4471". Another asks "can I bring my dog on the train?", while the article says "pets on rail journeys". The first question needs exact words; the second needs meaning. In Foundry IQ (Azure AI Search) you choose how each query finds results, and for grounding a model that choice decides whether the right chunks reach it at all.

## Keyword search

**Full-text (keyword) search** matches the words of the query against searchable fields. Results are scored with **BM25**, which rewards documents that contain the query terms often, weighted by how rare each term is across the index.

- Strong at: exact terms, product codes, error codes, names, booking references.
- Weak at: synonyms and different wording. "Dog" doesn't match "pets".

## Vector search

**Vector search** compares embeddings. The query is turned into a vector with the same embedding model used for the documents, and the service returns the **nearest neighbours**, the chunks closest in meaning.

- Strong at: paraphrases and questions written in the user's own words.
- Weak at: exact identifiers. A booking code has little meaning to an embedding model.

You can embed the query yourself and send the vector, or add a **vectorizer** to the index. A vectorizer points at your embedding deployment, so you send text and the service embeds it at query time.

## Hybrid search

**Hybrid search** runs a keyword query and a vector query in one request and merges the two ranked lists with **Reciprocal Rank Fusion (RRF)**. RRF scores each document by its position in each list, so a chunk that ranks well in both rises to the top. Hybrid is the usual default for retrieval-augmented generation (RAG), because real questions mix exact terms and meaning.

## Semantic ranker

The **semantic ranker** is a second stage. After the first query, a language-understanding model re-reads the top results against the question and re-orders them. It can also return **captions** (the most relevant passage) and **answers** (a short extract that answers the question).

To use it, add a **semantic configuration** to the index that names the title field, the content fields and, optionally, keyword fields. Then send `query_type="semantic"` with the configuration's name. Every search service starts on the semantic ranker's free plan, a monthly request allowance available on all tiers, including Free; the pay-as-you-go standard plan needs the Basic tier or higher. Check the pricing page for the allowance.

```python
from azure.search.documents.models import VectorizableTextQuery

results = search.search(
    search_text=question,                       # keyword part
    vector_queries=[VectorizableTextQuery(      # vector part, embedded by the vectorizer
        text=question, k_nearest_neighbors=50, fields="content_vector")],
    query_type="semantic",                      # re-rank with the semantic ranker
    semantic_configuration_name="default",
    filter="language eq 'en'",
    select=["title", "content"],
    top=5)
for r in results:
    print(r["@search.reranker_score"], r["title"])
```

If you embed the query yourself, use `VectorizedQuery(vector=..., k_nearest_neighbors=..., fields=...)` instead.

## Filters, scoring profiles and top-k

- **Filters** narrow results before ranking: language, product line, region, or the user's permissions. Fields must be **filterable**.
- **Scoring profiles** boost results, for example matches in the title, or newer documents.
- **Top-k** (`top`) decides how many chunks go to the model. Too few and the answer may be missing; too many and you add cost, latency and noise. Start with a small number, such as three to five, and measure.

## Comparing the four

| Query type | Finds | Watch out for |
|---|---|---|
| Keyword | Exact terms and codes | Misses different wording |
| Vector | Meaning and paraphrases | Misses exact identifiers |
| Hybrid | Both, merged with RRF | Needs a vector field and embeddings |
| Hybrid + semantic | Best ordering of the top results | Extra cost and latency; check tier support |

## Measure, don't guess

Build a **labelled question set**: real questions, each with the chunk or document that should come back. Run it before and after every change, and count how often the right chunk appears in the top results. Change one thing at a time: the query type, the chunk size, a filter, top-k.

## Worked example

The travel company runs its fifty labelled questions four ways. Keyword finds "TX-4471" but misses "dog on the train". Vector finds the pets article but ranks a general luggage article above it for the booking code. Hybrid gets both right more often than either alone. Hybrid with the semantic ranker puts the best chunk first most often, so the assistant uses it, with `top=5` and a language filter.

## Try it

1. Use an index that has a text field and a vector field, and an embedding deployment.
2. Run one question as keyword only (`search_text`), vector only (`search_text=None` with a vector query) and hybrid (both).
3. If your service supports the semantic ranker, add a semantic configuration and run the hybrid query with `query_type="semantic"`.
4. Compare the top three results for five questions and note which type wins.
5. Nothing new was created beyond the semantic configuration; remove it if you don't need it.

## Exam tips

- "Exact product codes or names" points to **keyword**; "questions in different words" points to **vector**.
- "Combine keyword and vector results in one query" means **hybrid**, merged with **Reciprocal Rank Fusion**.
- "Re-rank the top results and return captions or answers" means the **semantic ranker** with a **semantic configuration**.
- "Let the service embed the query text" points to a **vectorizer** on the index.
- "Prove a change improved retrieval" points to a **labelled question set** run before and after.

## Key terms

- **BM25**: the scoring function for keyword search.
- **Embedding**: a vector of numbers representing the meaning of text.
- **Reciprocal Rank Fusion**: a way to merge ranked lists by position.
- **Semantic configuration**: the title, content and keyword fields the semantic ranker reads.
- **Top-k**: how many results are returned and passed to the model.
