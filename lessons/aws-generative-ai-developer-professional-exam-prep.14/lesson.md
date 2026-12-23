# Choosing a vector store on AWS: OpenSearch, Aurora pgvector, S3 Vectors and more

Three teams ask the same question in the same week. A legal firm wants to search 800 million archived contract chunks, but lawyers only run a few hundred searches a day. A shop wants product search that matches both "waterproof hiking boots" and the exact code "HB-2291" in under 100 milliseconds. A bank already keeps its customer data in PostgreSQL and wants vectors next to it. Each team needs a different vector store. Exam questions are built exactly like this: the deciding clue is scale, latency, search features, cost or the skills a team already has.

## Amazon OpenSearch Service and OpenSearch Serverless

OpenSearch is a search engine with **k-NN** (k-nearest neighbour) vector search built in.

- **Hybrid search**: one query combines keyword (BM25) scores and vector scores, so exact terms such as product codes, names and error numbers still match.
- **Filters** on metadata fields during the vector search, plus aggregations and highlighting.
- The **neural plugin** with connectors to Amazon Bedrock: OpenSearch can call an embedding model itself at ingest and query time, so your app sends text, not vectors.
- **Managed domains** (you choose instances) or **OpenSearch Serverless** (capacity scales for you, billed in capacity units by the hour while the collection exists).

Choose it for low latency, high query volume and rich search features.

## Amazon Aurora PostgreSQL with pgvector

**pgvector** is a PostgreSQL extension that adds a vector column type and similarity operators. With Amazon Aurora PostgreSQL (or Amazon RDS for PostgreSQL):

- vectors live **in the same rows** as your relational data;
- one SQL query can join, filter by `WHERE` clauses and order by vector distance;
- transactions, backups and access control are the ones your team already runs.

Choose it when the data is already in PostgreSQL and the team knows SQL. It is less suited to very large vector counts or advanced keyword relevance tuning.

## Amazon S3 Vectors

**Amazon S3 Vectors** stores vectors in **vector buckets**, organised into **vector indexes**. There is no cluster to size.

- Very large scale: up to 2 billion vectors per index and up to 10,000 indexes per bucket.
- Dimensions from 1 to 4,096, a distance metric per index (cosine or Euclidean), and metadata for filtering.
- Sub-second **semantic** queries, and the lowest cost of the options for large vector sets that are queried infrequently: you pay for storage, uploads and queries.
- No keyword or hybrid search. OpenSearch can export to or tier data into S3 Vectors when you need both.

Choose it for huge, rarely queried archives and for low-cost knowledge bases.

## Other AWS options

| Service | When it fits |
|---|---|
| **Amazon Neptune Analytics** | Graph plus vectors: GraphRAG, where relationships between entities matter as much as similarity |
| **Amazon DocumentDB** | Vector search next to JSON documents your app already stores |
| **Amazon ElastiCache** | In-memory vector search for the lowest latency, for example a semantic cache |
| **Amazon DynamoDB** | Not a vector index itself: it holds metadata, permissions or chat state next to a vector store, keyed by the same document ID |

## Third-party stores

Amazon Bedrock Knowledge Bases can also connect to **Pinecone**, **Redis Enterprise Cloud** and **MongoDB Atlas**. Pick one when your organisation already runs it. You store the credentials in AWS Secrets Manager. Check the current list of supported stores.

## A decision table

| Requirement | Good fit | Why |
|---|---|---|
| Billions of vectors, few queries, lowest cost | Amazon S3 Vectors | Pay for storage and queries, no cluster |
| Low-latency hybrid search with exact terms | Amazon OpenSearch Service or Serverless | k-NN plus keyword scoring |
| Data already in PostgreSQL, SQL joins and filters | Aurora PostgreSQL with pgvector | Vectors in the same rows |
| Relationships between entities | Amazon Neptune Analytics | Graph plus vectors |
| Team already standardised on a partner store | Pinecone, Redis Enterprise Cloud or MongoDB Atlas | Existing skills and contracts |

## Worked example

The bank adds a vector column to its existing table and searches with SQL:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

ALTER TABLE support_notes ADD COLUMN embedding vector(256);

SELECT note_id, title
FROM support_notes
WHERE customer_tier = 'gold'
ORDER BY embedding <=> '[0.012, -0.044, ...]'
LIMIT 5;
```

`vector(256)` matches a 256-dimension embedding model. The `<=>` operator is cosine distance, so the closest notes come first, and the `WHERE` clause filters on an ordinary column in the same query. Replace the shortened vector literal with the full query embedding from your application.

## Try it

1. Open the Amazon S3 console in us-east-1 and choose **Vector buckets** in the left menu.
2. Choose **Create vector bucket** and look at the fields, then open **Create vector index** and note the settings it asks for: dimension, distance metric and non-filterable metadata keys.
3. Open Amazon Bedrock > Knowledge Bases > Create and look at the vector store choices offered, without finishing.
4. Clean up: if you created a vector bucket or index, delete the index first, then the bucket. An empty bucket costs nothing.

## Exam tips

- "Billions of vectors, infrequent queries, lowest cost" points to Amazon S3 Vectors.
- "Exact product codes or names must match as well as meaning" points to hybrid search in OpenSearch.
- "Existing PostgreSQL data, SQL filters and joins" points to Aurora PostgreSQL with pgvector.
- "Relationships between entities" or GraphRAG points to Amazon Neptune Analytics.
- Watch the cost trap: OpenSearch Serverless bills for capacity while it exists, even with no queries.

## Key terms

- **k-NN search**: finding the k vectors closest to a query vector.
- **Hybrid search**: combining keyword and vector scores in one query.
- **pgvector**: a PostgreSQL extension for vector columns and similarity search.
- **Vector bucket / vector index**: the storage containers of Amazon S3 Vectors.
- **GraphRAG**: retrieval that uses a knowledge graph as well as vector similarity.
