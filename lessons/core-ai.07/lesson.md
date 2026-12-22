# Embeddings and vector search

You search a company help site for "reset my password" and get no results. The page you needed exists, but its title is "Recover a forgotten login". A keyword search looks for matching words, and none of your words match. What you wanted was a search that matches *meaning*. Embeddings make that possible. They also power semantic search, recommendations and the retrieval step of retrieval-augmented generation (RAG).

## What an embedding is

An **embedding** is a list of numbers that represents a piece of data. That list is called a **vector**. An **embedding model** is a model trained for this one job. It reads a sentence, a paragraph, an image or another kind of data and returns a vector. The vector is often hundreds or thousands of numbers long.

No single number means something you can name. Together, the numbers place the item at a point in a space with many dimensions. During training, the model learned to place items with similar meaning near each other.

- "Recover a forgotten login" and "reset my password" get vectors that sit close together, even though they share no words.
- "Reset my password" and "Our office opening hours" sit far apart.
- Some models embed images and text into the same space, so a photo of a dog lands near the words "a dog".

One rule matters in practice: **only compare vectors made by the same embedding model**. Each model builds its own space, so you can't compare vectors from two different models. If you change the model, you must embed your documents again.

## Measuring closeness

Picture a map with words as dots. "King" and "queen" sit near each other. "Apple" and "banana" sit together in another corner. A real embedding space has far more dimensions than a map, but the idea is the same: closeness means similarity.

Two common ways to measure closeness:

- **Distance** (for example, Euclidean distance, the straight-line distance between two points): a smaller distance means more similar.
- **Cosine similarity**: compares the direction of two vectors. A score near 1 means they point the same way, so the meaning is very similar. A score near 0 means they are unrelated.

Finding the items closest to a query is called **nearest-neighbour search**, or **similarity search**.

## Vector databases

Comparing a query with every stored vector works for a handful of items. With millions of items, it gets slow. A **vector database**, also called a vector store, stores embeddings with the original text and any metadata. It builds an index so it can find the nearest vectors quickly. Most vector databases use *approximate* nearest-neighbour indexes. These give up a tiny amount of accuracy for a large gain in speed.

Vector search comes in two forms: a dedicated vector database, or a feature added to an existing database or search service. Check your provider's current documentation for the stores it supports.

## Chunking

You rarely embed a whole long document as one vector. A long manual covers many topics, and one vector would blur them together. Instead you **chunk** it: you split it into smaller pieces, then embed each chunk separately.

Chunk size is a balance:

| Chunks too large | Chunks too small |
|---|---|
| One vector mixes several topics, so matches get vague | Each chunk loses the context around it |
| Each retrieved chunk uses more tokens in a prompt | An answer may be split across several chunks |

There are three common approaches:

- fixed-size chunks (a set number of tokens);
- splitting by sentence, paragraph or heading;
- adding a small overlap between chunks, so that an idea cut at a boundary still appears whole in one chunk.

There is no single best size. Test with your own documents and questions.

## What embeddings are used for

| Use | How embeddings help |
|---|---|
| Semantic search | Find documents by meaning, not exact words |
| Recommendations | Suggest items whose vectors sit near the ones a user liked |
| Deduplication | Spot records or tickets that say the same thing |
| Retrieval for RAG | Find the chunks a model should read before it answers |

RAG works in three steps:

1. The question is embedded with the same model as the documents.
2. The vector database returns the nearest chunks.
3. Those chunks go into the prompt, so the model answers from your documents.

RAG is a topic of its own. The point here is that its retrieval step is a vector search.

## Worked example: a tiny semantic search

This Python script uses the open-source `sentence-transformers` library and a small, freely available embedding model. It embeds three help articles and one question. Then it prints the cosine similarity between the question and each article.

```python
from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer("all-MiniLM-L6-v2")

docs = ["How to recover a forgotten login",
        "Setting up a new printer",
        "Our office opening hours"]
doc_vecs = model.encode(docs)

query_vec = model.encode("reset my password")
print(util.cos_sim(query_vec, doc_vecs))
```

The output is one row of three scores, in the same order as the articles. The first article, about a forgotten login, should score clearly higher than the other two. It still wins, even though it doesn't contain "reset" or "password". That is semantic search in its smallest form. A real system works the same way, with a vector database in place of the Python list.

## Try it

You need a recent version of Python 3 on your own computer. It costs nothing. The model downloads automatically on the first run.

1. Create and activate a virtual environment (a private folder for this test's packages):
   ```bash
   python3 -m venv emb-demo
   source emb-demo/bin/activate
   ```
   On Windows, run `python -m venv emb-demo` and then `emb-demo\Scripts\activate`.
2. Install the library with `pip install sentence-transformers`. It also installs its dependencies, so this can take a few minutes.
3. Save the worked example as `search.py` and run `python search.py`. Expect one row of three numbers, with the first number the highest.
4. Change the question to `"printer not working"` and run the script again. The second article should now score highest.
5. Add a fourth article, `"I can't remember my password"`, and run the script with the original question. It should score close to the first article. Near-identical scores like this are how deduplication spots repeats.
6. Clean up: run `deactivate` and delete the `emb-demo` folder. The downloaded model is kept in a cache folder, usually `~/.cache/huggingface`. Delete that folder too if you want the disk space back.

## Exam tips

- An embedding is a numeric vector that captures meaning. If a question mentions "semantic search" or "find similar documents", look for embeddings and a vector database.
- Similar meanings sit close together. Cosine similarity and distance measure how close.
- Chunking means splitting documents *before* embedding them. Know why chunks that are too large or too small hurt retrieval.
- Don't mix up tokens and embeddings. A token is a piece of text a model reads. An embedding is a vector that represents meaning.
- Questions about where to store embeddings point to vector-capable stores: a dedicated vector database, a search service with vector search, or a relational database with a vector extension such as pgvector for PostgreSQL.

## Key terms

- **Embedding**: a vector of numbers that represents the meaning of a piece of data.
- **Vector**: an ordered list of numbers.
- **Embedding model**: a model that turns data into embeddings.
- **Cosine similarity**: a measure of how closely two vectors point in the same direction.
- **Nearest-neighbour search**: finding the stored vectors closest to a query vector.
- **Vector database**: a store that indexes embeddings and finds the nearest ones quickly.
- **Chunking**: splitting documents into smaller pieces before embedding them.
- **Semantic search**: search by meaning rather than by exact words.
