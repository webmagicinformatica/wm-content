# Choosing a retrieval service: Vector Search, Agent Retrieval and RAG Engine

Your support agent needs to look things up: help articles, policy documents, maybe millions of past tickets. You already know how chunks, embeddings and similarity scoring work. Now you have to decide where the vectors live and which service searches them. Google Cloud gives you several options, and they sit at different levels of the stack. A few questions about your data usually make the choice clear.

## The options

### Vector Search

Vector Search is a managed service for **approximate nearest neighbour (ANN)** search. ANN means it finds vectors close to a query vector very quickly, without comparing the query against every stored vector. It is built for very large collections, up to billions of vectors, with low latency and high query rates.

- You bring your own chunks and embeddings.
- You build an index and deploy it to an **index endpoint**.
- You can filter results with **restricts** that you attach to each vector.
- It supports streaming updates when data must stay fresh at scale.
- Deployed endpoints run on nodes that bill the whole time they are deployed. Check the current pricing page.

You get the most control, and you also do the most work.

### RAG Engine

RAG Engine sits one level higher. You create a **corpus**, import files (for example from Cloud Storage), and it handles chunking, embedding, storage and retrieval for you. It can use its own managed store or a vector database you choose, including Vector Search. Check the current documentation for the supported stores. ADK can query a RAG Engine corpus through a retrieval tool; check the ADK documentation for the current tool name.

### Agent Retrieval

The exam guide lists Agent Retrieval next to Vector Search as a managed retrieval service for agents. Because it is new, its features and its relationship to RAG Engine may still change. Check the current documentation before you design around it.

### Agent Search

Agent Search (formerly Vertex AI Search) is ready-made enterprise search. It connects to sources such as Cloud Storage, BigQuery, websites and third-party connectors, ranks results, cites them, and respects each user's own permissions. It decides chunking and ranking for you, so you have the least control and the least work.

### Vector features in databases you already run

| Database | How it searches vectors |
|---|---|
| BigQuery | `VECTOR_SEARCH` function, optional vector index, embeddings from `ML.GENERATE_EMBEDDING` with a remote model |
| Cloud SQL for PostgreSQL | the `pgvector` extension (`CREATE EXTENSION IF NOT EXISTS vector;`) |
| Firestore | vector fields in documents, a vector index and nearest-neighbour queries |

The vectors live next to the data, so there is no second copy to keep in sync.

## Five decision points

| Question | What it points to |
|---|---|
| **Scale**: how many vectors, how many queries? | A modest collection works well in a database or a managed pipeline. Billions of vectors with heavy traffic point to Vector Search. |
| **Freshness**: how fast does data change? | Rows that change all day stay current when vectors sit in the same database. Vector Search offers streaming updates at scale. |
| **Filtering**: by fields or by user? | Databases combine similarity with ordinary filters on the same rows. Vector Search uses restricts. Agent Search filters by who is asking. |
| **Control**: who decides chunking, embeddings and index settings? | Agent Search decides for you. Vector Search lets you choose everything. |
| **Cost**: how does it bill? | Each service bills differently. Check the current pricing page for each. |

## A decision tree

1. **Documents and permissions?** People search company documents and must only see what they may open: **Agent Search**.
2. **Data already in a database?** Moderate volume in BigQuery, Cloud SQL or Firestore: use **that database's vector features**.
3. **Want a managed pipeline from files to chunks for an agent?** Use **RAG Engine**, or check whether **Agent Retrieval** fits.
4. **Billions of vectors, strict latency, a team to run it?** Use **Vector Search**.

## Worked example

The support desk keeps its help articles in BigQuery, and the collection is small. That is the database route. Here it is in its smallest form, with tiny three-number embeddings so you can read them. In real use, a remote embedding model fills the column and the vectors have far more dimensions, but the search works the same way.

```sql
CREATE TABLE retrieval_demo.items AS
SELECT 1 AS id, 'refund policy' AS title, [0.9, 0.1, 0.0] AS embedding
UNION ALL SELECT 2, 'password reset', [0.1, 0.9, 0.1]
UNION ALL SELECT 3, 'shipping times', [0.0, 0.2, 0.9];

SELECT base.title, distance
FROM VECTOR_SEARCH(
  TABLE retrieval_demo.items, 'embedding',
  (SELECT [0.8, 0.2, 0.0] AS embedding),
  top_k => 2, distance_type => 'COSINE');
```

The query asks for the top two matches by cosine distance. The refund article comes back first, because its vector points the same way as the query vector.

## Vector Search vs RAG Engine

These two are often mixed up. Vector Search is the index and the endpoint: you chunk and embed yourself. RAG Engine is the whole pipeline around an index, and it can use Vector Search as its store. They are layers, not rivals. The real question is how much of the pipeline you want to own.

## Try it

This uses BigQuery in your lab project and processes only a few bytes.

1. Open Cloud Shell with your lab project set as the default.
2. Create a dataset: `bq mk --dataset retrieval_demo`. You should see a message that the dataset was created.
3. Create the table:

```bash
bq query --use_legacy_sql=false 'CREATE TABLE retrieval_demo.items AS SELECT 1 AS id, "refund policy" AS title, [0.9, 0.1, 0.0] AS embedding UNION ALL SELECT 2, "password reset", [0.1, 0.9, 0.1] UNION ALL SELECT 3, "shipping times", [0.0, 0.2, 0.9]'
```

4. Run the search:

```bash
bq query --use_legacy_sql=false 'SELECT base.title, distance FROM VECTOR_SEARCH(TABLE retrieval_demo.items, "embedding", (SELECT [0.8, 0.2, 0.0] AS embedding), top_k => 2, distance_type => "COSINE")'
```

You should see two rows: `refund policy` with the smaller distance, then `password reset`.
5. Change the query vector to `[0.0, 0.1, 1.0]` and run it again. `shipping times` should now come first.
6. Clean up: `bq rm -r -f -d retrieval_demo`.

## Exam tips

- Documents plus "users must only see what they can access" points to **Agent Search**.
- "Billions of vectors" and "low latency at high query rates" point to **Vector Search**.
- Data already in BigQuery, Cloud SQL or Firestore, with modest volume and changing rows, points to **the database's own vector features**.
- "Managed pipeline, less operational work" points to **RAG Engine** (or Agent Retrieval). Remember RAG Engine can sit on top of Vector Search.
- Vector Search endpoints bill while deployed. Watch for cost clues in the question.

## Key terms

- **Approximate nearest neighbour (ANN)**: finding close vectors quickly without checking every one.
- **Index endpoint**: the deployed resource that serves Vector Search queries.
- **Restricts**: labels on vectors in Vector Search used to filter results.
- **Corpus**: a collection of imported files that RAG Engine chunks, embeds and retrieves from.
- **pgvector**: a PostgreSQL extension that adds a vector type and similarity search.
- **`VECTOR_SEARCH`**: the BigQuery function that finds the nearest rows to a query vector.
