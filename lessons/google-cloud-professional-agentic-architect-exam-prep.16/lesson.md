# RAG for agents: embeddings, similarity scoring and reranking

A customer asks your support-desk agent how to reset a password. The agent answers fluently, and the steps are wrong. The model was never trained on your help centre, so it filled the gap with something that sounds right. Retrieval-augmented generation (RAG) fixes this. Before the model answers, the agent fetches the passages from your own documents that hold the answer, and passes them to the model as context.

For an agent, retrieval is usually a tool. The agent decides it needs facts and calls the retrieval tool with the question. Then it writes its answer from what comes back, with citations to the source.

## The RAG loop

| Step | When | What happens |
|---|---|---|
| Chunk | Ahead of time | Split documents into passages |
| Embed | Ahead of time | Turn each chunk into a vector with an embedding model |
| Store | Ahead of time | Save the vectors and their metadata in a vector store |
| Retrieve | At question time | Embed the question with the same model and fetch the nearest chunks |
| Rerank | At question time | Reorder the candidates so the best come first |
| Generate | At question time | The model answers from the top passages and cites them |

Each step is a place where quality can be won or lost.

## Chunking

- Split on the document's own structure (headings, paragraphs, list items), so each chunk holds one idea.
- Chunks that are too large blur several topics together. Chunks that are too small lose the context around them. A small overlap between neighbouring chunks helps keep sentences that cross a boundary.
- Keep metadata with every chunk: the source, the title and who may see it. Metadata lets you cite the source and filter results later, for example by permissions.

## Embeddings: one model for both sides

An embedding is a list of numbers (a vector) that captures the meaning of a piece of text. Think of a map: passages with similar meaning land close together, and a query drops a pin among them. Retrieval collects the passages nearest the pin.

This only works if one embedding model builds the whole map. Vectors from a different model live on a different map, and their numbers are not comparable, even when the vectors have the same length. So:

- Embed documents and queries with the same model.
- If you change embedding models, re-embed every document.
- Some embedding models accept a task type that says whether the text is a document or a query. Check the current documentation for the model you use.

## Similarity scoring, top-k and thresholds

- **Cosine similarity** compares the direction of two vectors and ignores their length.
- **Dot product** also multiplies in the length, so longer vectors can score higher.
- If your vectors are normalised to unit length, both give the same ranking.
- Some systems report a **distance** instead of a similarity, where lower means closer. In BigQuery, for example, cosine distance is one minus the cosine similarity.

Two settings shape what comes back:

- **Top-k** caps how many passages are returned.
- A **threshold** drops passages whose score is too low to be useful, so a weak match never reaches the model.

## Reranking

Vector search is fast because it compares vectors that were computed separately: one for the question and one for each chunk. The closest vector is not always the best answer. A **reranker** reads the question and each candidate passage together, and scores how well that passage answers the question. It is slower, so it runs only on the candidates.

A common pattern is to retrieve a wide shortlist, rerank it, and pass only the best few passages to the model. Managed ranking options exist on Google Cloud; check the current documentation for their names and the current pricing page for cost.

## Measure retrieval before blaming the model

When an agent gives a wrong answer, it is tempting to blame the model or rewrite the prompt. Check retrieval first. Take questions where you know which passage holds the answer, and see whether that passage appears in the top-k results. The share of questions where it does is often called the **hit rate**, or **recall at k**.

If the right passage never arrives, no prompt and no larger model can produce the right answer. Fix chunking, embeddings, k or reranking first. Tune the prompt or the model only when the right passages arrive.

## Worked example

This small Python script scores three help articles against one question with cosine similarity, keeps the top three and drops anything under 0.8. The vectors are toy vectors of three numbers; real embeddings are much longer.

```python
import math
docs = {'reset-password': [0.9, 0.1, 0.0],
        'refund-policy': [0.1, 0.9, 0.2],
        'change-email': [0.7, 0.3, 0.1]}
query = [0.8, 0.2, 0.0]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))

scores = sorted(((cosine(query, v), k) for k, v in docs.items()), reverse=True)
hits = [(k, round(s, 3)) for s, k in scores[:3] if s >= 0.8]
print(hits)
```

It prints `[('reset-password', 0.991), ('change-email', 0.979)]`. The refund policy scores about 0.34, so the threshold removes it.

In BigQuery the same idea is a `VECTOR_SEARCH` query. This one assumes a `helpdesk.article_embeddings` table with an `embedding` column and a remote embedding model `helpdesk.embedding_model`, as built in the BigQuery retrieval lab:

```sql
SELECT base.id, base.title, distance
FROM VECTOR_SEARCH(
  TABLE helpdesk.article_embeddings, 'embedding',
  (SELECT ml_generate_embedding_result AS embedding
   FROM ML.GENERATE_EMBEDDING(
     MODEL helpdesk.embedding_model,
     (SELECT 'How do I reset my password?' AS content))),
  top_k => 3,
  distance_type => 'COSINE');
```

The question is embedded with the same model as the articles, and `distance` is a cosine distance, so lower values are closer.

## Try it

1. Open Cloud Shell in your lab project, or any terminal with Python 3.8 or later.
2. Create the script:

```bash
cat > rag_demo.py <<'EOF'
import math
docs = {'reset-password': [0.9, 0.1, 0.0],
        'refund-policy': [0.1, 0.9, 0.2],
        'change-email': [0.7, 0.3, 0.1]}
query = [0.8, 0.2, 0.0]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))

scores = sorted(((cosine(query, v), k) for k, v in docs.items()), reverse=True)
hits = [(k, round(s, 3)) for s, k in scores[:3] if s >= 0.8]
print(hits)
EOF
```

3. Run `python3 rag_demo.py`. You should see `[('reset-password', 0.991), ('change-email', 0.979)]`.
4. Open the file with `nano rag_demo.py`, change the query line to `query = [0.1, 0.8, 0.3]`, save, and run it again. Only `refund-policy` comes back, at about 0.99.
5. Change `0.8` in the `hits` line to `0.2` and run again. All three articles come back, including `reset-password` at about 0.218: a low threshold lets weak matches through.
6. Clean up: `rm rag_demo.py`.

## Exam tips

- When a RAG answer is wrong, first check whether the right passage is in the top-k results. If it is not, options that switch to a larger model or add prompt examples do not fix the cause.
- Documents and queries must use the same embedding model. Changing the model means re-embedding every document.
- Cosine similarity ignores vector length and the dot product does not; on normalised vectors they rank the same.
- Top-k limits how many passages return; a threshold limits how weak they may be.
- Reranking improves the order of a shortlist. It cannot recover a passage that retrieval never returned.

## Key terms

- **Retrieval-augmented generation (RAG):** fetching relevant passages and giving them to the model as context before it answers.
- **Chunk:** a passage cut from a document, small enough to hold one idea.
- **Embedding:** a vector of numbers that captures the meaning of text.
- **Vector store:** a store that holds vectors and finds the nearest ones to a query.
- **Cosine similarity / dot product:** two ways to score how close two vectors are.
- **Top-k:** the number of results retrieval returns.
- **Threshold:** the minimum score a passage needs to be kept.
- **Reranker:** a model that reads the question and each candidate together and reorders them.
- **Hit rate (recall at k):** the share of test questions whose right passage appears in the top-k results.
