# Amazon Bedrock Knowledge Bases and vector stores on AWS

Your support team keeps its answers in hundreds of documents: policies, how-to guides and product notes. You want a chat assistant that answers from those documents, not from what a model remembers, and that shows where each answer came from. That pattern is retrieval-augmented generation (RAG). The system finds the relevant text first, then gives it to the model together with the question.

You could build RAG yourself. You would write code to split documents, call an embedding model, store the vectors, search them and build prompts. Amazon Bedrock Knowledge Bases does that work for you as a managed service.

## What a knowledge base is made of

A knowledge base joins four parts:

| Part | What it does | Example |
|---|---|---|
| Data source | Where your documents live | An Amazon S3 bucket (other connectors exist; check the current documentation) |
| Chunking | Splits long documents into smaller pieces | Default or fixed-size chunks; other strategies are available |
| Embedding model | Turns each chunk into a vector, a list of numbers that captures meaning | Amazon Titan Text Embeddings V2 |
| Vector store | Keeps the vectors with the chunk text and its source, and finds the nearest ones to a question | Amazon S3 Vectors, Amazon OpenSearch Serverless |

Chunk size matters. Small chunks are precise, but they can lose context. Large chunks keep context, but they add tokens to every prompt.

## How it works

### Ingestion: sync

Nothing is searchable until you **sync** the data source. A sync starts an ingestion job. The job:

1. reads the documents in the data source,
2. splits them into chunks,
3. sends each chunk to the embedding model, which returns its vector,
4. writes the vectors, the chunk text and a pointer back to the source file into the vector store.

When documents change, you sync again. The job processes files that were added, changed or deleted, so the store matches the source. No model is retrained.

### Query: two operations

- **Retrieve** searches the vector store and returns the matching chunks, each with a relevance score and its source location. Your own code then builds the prompt.
- **RetrieveAndGenerate** does the search, adds the chunks to a prompt, calls the foundation model you choose and returns an answer with **source citations**.

The console also has a test panel, so you can try both without writing code.

## Vector stores on AWS

The vector store is your choice. AWS services that can store and search embeddings include:

- **Amazon OpenSearch Service**, including OpenSearch Serverless: a search engine with vector search built in.
- **Amazon Aurora PostgreSQL** and **Amazon RDS for PostgreSQL**, using the pgvector extension. This suits teams that already run PostgreSQL.
- **Amazon Neptune Analytics**: vectors kept next to a graph of connected data.
- **Amazon S3 Vectors**: vectors stored in S3, where you pay for storage and queries instead of running a cluster.
- Partner vector stores.

Which stores a knowledge base connects to directly, and in which Regions, changes over time. Check the current Amazon Bedrock Knowledge Bases documentation. The console can create a new store for you (quick create), or you can connect a store you already have.

## Cost: what keeps billing

A knowledge base has several cost parts: embedding tokens when you sync, model tokens when someone asks a question, and the vector store itself.

Some vector stores bill by the hour for as long as they exist, even if nobody asks a single question. OpenSearch Serverless is the usual example: it charges for capacity units every hour the collection is up. For tests and labs:

- pick a low-cost store such as Amazon S3 Vectors,
- set a budget alert in AWS Budgets,
- delete the knowledge base **and** its vector store when you finish.

For actual prices, check the current Amazon Bedrock and vector store pricing pages.

## Business applications

- **Employee assistants**: answers about HR policies, IT procedures or internal guides.
- **Customer self-service**: answers on a help site or in an app, citing the page they came from.
- **Agents**: an agent can use a knowledge base as one of its sources when a task needs company information.

## Worked example: an HR policy assistant

An HR team uploads its leave policies to an S3 bucket and creates a knowledge base with S3 Vectors. After uploading, it starts an ingestion job. This is what the console's Sync button does:

```bash
aws bedrock-agent start-ingestion-job \
  --knowledge-base-id KB12345678 \
  --data-source-id DS12345678
```

The response is JSON with an `ingestionJob` object and its `ingestionJobId`, and the status starts as `STARTING`. You can check progress with `aws bedrock-agent get-ingestion-job` and the same IDs plus `--ingestion-job-id`.

An employee then asks how many leave days they can carry over. One call sends the question, the knowledge base ID and the model to use:

```bash
aws bedrock-agent-runtime retrieve-and-generate \
  --input '{"text": "How many leave days can I carry over?"}' \
  --retrieve-and-generate-configuration '{
    "type": "KNOWLEDGE_BASE",
    "knowledgeBaseConfiguration": {
      "knowledgeBaseId": "KB12345678",
      "modelArn": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-lite-v1:0"
    }
  }'
```

Replace `KB12345678` and `DS12345678` with your own IDs from the console. The CLI needs credentials that are allowed to use Bedrock. The response contains `output.text`, which is the answer, and a `citations` list. Each citation has `retrievedReferences` with the S3 location of the file the text came from. If the model you choose isn't supported for this call in your Region, check the current documentation for supported models.

## Try it

This takes about 15 minutes and should cost a few cents. Check the current pricing pages, and have a budget alert in place first.

1. In the Amazon S3 console, in a Region where Bedrock Knowledge Bases is available (for example US East (N. Virginia) us-east-1), create a bucket. Give it a unique name such as `kb-demo-docs-` followed by a few digits of your own. Upload two or three short text files that you write yourself, for example a leave policy and a VPN guide. Don't upload personal or confidential data.
2. Open Amazon Bedrock > Knowledge Bases and create a knowledge base with a vector store. Menu labels change, so check the current documentation if yours differ. Data source: Amazon S3, your bucket. Embedding model: Amazon Titan Text Embeddings V2 (request model access if the console asks). Vector store: quick create with Amazon S3 Vectors, if it is offered. If it isn't, read the cost section above before you choose another store.
3. When creation finishes, select the data source and choose **Sync**. Wait until the sync shows as complete.
4. In the test panel, choose a text model such as Amazon Nova Lite. Ask a question that one of your files answers, then open the source details to see the citation.
5. Clean up: delete the knowledge base. Then confirm that its vector store is gone too (the S3 vector bucket, or the OpenSearch Serverless collection if you chose one), and delete it if it is not. Finally, empty and delete the S3 bucket.

## Exam tips

- "Answer from company documents, with citations, without retraining a model" points to RAG with Amazon Bedrock Knowledge Bases.
- Know the four parts: data source, chunking, embedding model, vector store. Vectors come from an embedding model, not from the text-generation model.
- AWS services that can store embeddings: Amazon OpenSearch Service, Amazon Aurora, Amazon Neptune and Amazon RDS for PostgreSQL. Amazon S3 Vectors is a low-cost option.
- Documents changed and answers are stale? The fix is to sync the data source again, not to fine-tune.
- Retrieve returns chunks. RetrieveAndGenerate returns a finished answer with citations.

## Key terms

- **Knowledge base**: a managed RAG pipeline in Amazon Bedrock that connects a data source, chunking, an embedding model and a vector store.
- **Chunking**: splitting documents into smaller pieces before embedding them.
- **Embedding**: a vector (a list of numbers) that represents the meaning of a piece of text.
- **Vector store**: a database that stores embeddings and finds the nearest ones to a query.
- **Sync (ingestion job)**: the process that reads, chunks, embeds and stores your documents.
- **Retrieve / RetrieveAndGenerate**: the two query operations, one for chunks only and one for a cited answer.
- **pgvector**: a PostgreSQL extension that adds vector storage and similarity search.
- **Source citation**: a reference from an answer back to the document it came from.
