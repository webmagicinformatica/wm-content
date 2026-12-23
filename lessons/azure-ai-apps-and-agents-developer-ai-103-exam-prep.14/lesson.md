# RAG in an app: embeddings, Foundry IQ (Azure AI Search) and the Responses API

A customer asks the bike shop's assistant, "Can I return a helmet I bought three weeks ago?" A model on its own will guess, and it may guess a 60-day window that the shop never offered. **Retrieval-augmented generation (RAG)** fixes this: your app first finds the shop's own policy text, then asks the model to answer only from it, with citations. This page builds that flow in Python with an embedding model, **Foundry IQ (Azure AI Search)** and the Responses API.

## The flow

1. The user asks a question.
2. Your app turns the question into a vector with an embedding model such as `text-embedding-3-small` (1,536 numbers).
3. It runs a **hybrid query** against a search index: a keyword search on the text and a vector search on the embedding, merged into one ranked list.
4. It takes the top few chunks, for example three.
5. It builds a **grounded prompt**: instructions, the numbered or titled sources, then the question.
6. The model answers from those sources and cites them.

## Querying the index in Python

The `azure-search-documents` package gives you a `SearchClient`. Pass `DefaultAzureCredential()` so the app uses Microsoft Entra ID instead of an admin key.

```python
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

search = SearchClient(os.environ["SEARCH_ENDPOINT"], "bikes-kb", DefaultAzureCredential())

def retrieve(question, k=3):
    vector = openai.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT"], input=question).data[0].embedding
    results = search.search(
        search_text=question,
        vector_queries=[VectorizedQuery(vector=vector, k_nearest_neighbors=k, fields="content_vector")],
        select=["title", "content"], top=k)
    return [(r["title"], r["content"]) for r in results]
```

- `search_text` is the keyword part of the hybrid query.
- `VectorizedQuery` is the vector part, aimed at the vector field `content_vector`.
- `select` returns only the fields you need, and `top` caps the number of results.

## The grounding prompt

The prompt does as much for quality as the search. A good one has three rules:

- **Answer only from the sources.** The model should not add facts from its training data.
- **Cite the source** after each fact, for example `[Returns policy]`.
- **Say "I don't know"** when the sources don't answer the question.

```python
INSTRUCTIONS = ("Answer using only the sources provided. Cite the source title in square brackets "
                "after each fact. If the sources don't contain the answer, say you don't know.")

def answer(question):
    context = "\n".join(f"[{t}] {c}" for t, c in retrieve(question))
    r = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT"], instructions=INSTRUCTIONS,
                                input=f"Sources:\n{context}\n\nQuestion: {question}")
    return r.output_text
```

For the helmet question, the top chunk is the returns policy, and the answer says 30 days with a receipt, followed by `[Returns policy]`.

## Alternatives with less code

You don't always need to write the retrieval yourself:

- **File search on an agent**: upload files to a vector store and attach the file search tool. The service chunks, embeds and searches for you, with citations.
- **A Foundry IQ knowledge base** (agentic retrieval): one or more knowledge sources behind a knowledge base that plans queries, runs them and returns grounded content for an agent.

Write your own pipeline when you need full control over chunking, ranking, filters and the prompt.

## Quality controls

| Control | What it changes |
|---|---|
| Chunk size and overlap | Small chunks are precise but lose context; overlap keeps sentences from being cut in half |
| Top-k | Too few chunks miss facts; too many add noise and tokens |
| Semantic ranking | A language-aware reranker reorders the top results |
| Relevance threshold | Drop results below a score, so weak matches never reach the prompt |
| Groundedness evaluation | Measures whether answers are supported by the retrieved context |

Change one control at a time and re-run the same evaluation set, so you know which change helped.

## Security

- The app's **managed identity** needs only **Search Index Data Reader** on the search service to query. Loading documents needs **Search Index Data Contributor**.
- When different users may see different documents, store the allowed groups in a filterable field and add a **filter** to each query, so a user's question can only retrieve chunks that user is allowed to read. Without it, RAG can leak a document through an answer.

## Try it

1. Complete the RAG lab so you have the `bikes-kb` index and `rag.py`.
2. Run `python rag.py "Can I return a helmet I bought three weeks ago?"` and check the citation.
3. Change `k` to 1 in `retrieve`, ask a question that needs two documents, and see what goes missing.
4. Remove the "say you don't know" rule, ask about gift cards, and compare.
5. Put the rules back. Nothing new was created, so there is nothing extra to clean up; keep the index for later labs.

## Exam tips

- Keyword plus vector in one request is **hybrid search**: `search_text` plus a `VectorizedQuery`.
- "Stop the model inventing answers" points to a **grounding prompt** and a **groundedness** evaluation.
- The query identity needs **Search Index Data Reader**, not a Foundry role.
- "Users must only see their own documents" points to **security filters** on the query.
- "Least code" for document Q&A on an agent points to **file search** or a **Foundry IQ knowledge base**.

## Key terms

- **Embedding**: a vector of numbers that represents the meaning of text.
- **Hybrid search**: keyword and vector search merged into one ranked result list.
- **Chunk**: a short piece of a document that is indexed and retrieved on its own.
- **Grounded prompt**: a prompt that tells the model to answer only from supplied sources.
- **Knowledge base**: a Foundry IQ object that plans and runs retrieval over knowledge sources.
