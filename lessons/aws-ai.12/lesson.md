# Amazon Bedrock Knowledge Bases in depth: parsing, chunking, sync and retrieval APIs

An insurance company loads its policy manuals into a knowledge base with every setting left at its default. Simple questions work. But questions about the premium tables come back wrong, answers about one clause lose the paragraph that explains it, and a withdrawn product still appears in answers a week after its manual was deleted. Each problem maps to one setting: parsing, chunking or sync.

## The pipeline, end to end

A knowledge base runs the same steps for every document:

1. **Data source**: where the documents come from.
2. **Parsing**: turning each file into text (and descriptions of visual content).
3. **Chunking**: splitting that text into pieces.
4. **Embedding**: an embedding model turns each chunk into a vector.
5. **Vector store**: vectors, chunk text and metadata are stored for search.

Then two APIs query it: **Retrieve** and **RetrieveAndGenerate**.

## Data sources

| Source | Notes |
|---|---|
| **Amazon S3** | The most common; supports `.metadata.json` files for filtering |
| **Web crawler** | Crawls public or internal pages from seed URLs, within the scope you set |
| **Confluence**, **SharePoint**, **Salesforce** | Connectors that use credentials stored in AWS Secrets Manager |
| **Custom** | Your code sends documents with **direct ingestion**, adding or deleting single documents through the API without a full sync |

> **2026 status:** since 30 September 2026 you can no longer create new Confluence, SharePoint, Salesforce or web crawler data sources on a customer-managed knowledge base (one that uses a vector store you choose). Existing data sources of these types keep working, including syncs and retrieval. For a new build that needs these sources, AWS recommends an Amazon Bedrock managed knowledge base. Check the current AWS documentation.

## Parsing: getting the content out

- **Default parser**: extracts the text. Fast and cheap, but tables, charts and images lose their meaning.
- **Amazon Bedrock Data Automation**: handles visually rich documents, such as scanned pages, tables, charts and images, and returns structured text.
- **A foundation model as parser**: a multimodal model reads each page and describes tables and figures, guided by a parsing prompt you can edit.

The advanced options cost more per page. Use them where the content needs it, for example in a separate data source for table-heavy documents.

## Chunking strategies

| Strategy | How it splits | Choose it when |
|---|---|---|
| **Default** | Chunks of about 300 tokens | A sensible start for plain prose |
| **Fixed-size** | A maximum number of tokens per chunk, with an overlap percentage | You want control over size and overlap |
| **Hierarchical** | Large parent chunks split into small child chunks; search matches children, and the **parent** is returned | Precise matching but answers need the surrounding context |
| **Semantic** | Splits where the meaning changes, using a buffer and a breakpoint threshold | Documents whose topics shift at irregular points; costs extra model calls during ingestion |
| **None** | Each file is one chunk | You have already split the documents yourself |
| **Custom AWS Lambda** | Your function chunks or enriches the content during ingestion | Domain rules, such as one chunk per contract clause, or adding metadata |

You set the chunking strategy when you create the data source, and it can't be changed afterwards. To try another strategy, create a new data source (or knowledge base) and compare the results.

## Sync: keeping the store current

A **sync** starts an ingestion job. It is incremental: it processes files that were **added**, **changed** or **deleted** since the last sync. New and changed files are parsed, chunked and embedded; the vectors of deleted files are **removed**. Unchanged files are skipped.

The withdrawn product kept appearing because no sync ran after the deletion. Each job reports documents scanned, indexed, deleted and failed.

## The two retrieval APIs

Both live on the `bedrock-agent-runtime` endpoint.

- **Retrieve** returns the ranked chunks: text, a relevance score, the source location and metadata. You build the prompt yourself, choose any model and control the format. You can set `numberOfResults`, add a metadata filter and, for supported stores such as OpenSearch, ask for hybrid search.
- **RetrieveAndGenerate** retrieves, builds the prompt, calls the model you name and returns an answer with **citations** that point to the source chunks. It returns a `sessionId`; send it with the next question and the service keeps the conversation context. A streaming version exists too.

| Need | Use |
|---|---|
| Your own prompt, model routing or post-processing | Retrieve |
| A cited answer with the least code | RetrieveAndGenerate |
| An agent that decides when to search | Retrieve, exposed as a tool |

## Vector stores

You can let the console **quick create** a store, such as Amazon S3 Vectors, Amazon OpenSearch Serverless or Amazon Aurora PostgreSQL Serverless, or connect a store you already run. Amazon Bedrock also offers fully managed knowledge bases where it owns the storage and the index. All of them use the same Retrieve and RetrieveAndGenerate APIs. Check the current documentation for the supported stores and Regions.

## Worked example

```python
import boto3

rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
KB_ID = "<knowledge-base-id>"
QUESTION = "How many leave days can I carry over?"

chunks = rt.retrieve(
    knowledgeBaseId=KB_ID,
    retrievalQuery={"text": QUESTION},
    retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 5}},
)
for r in chunks["retrievalResults"]:
    print(round(r["score"], 3), r["location"]["s3Location"]["uri"])

answer = rt.retrieve_and_generate(
    input={"text": QUESTION},
    retrieveAndGenerateConfiguration={
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {"knowledgeBaseId": KB_ID, "modelArn": "<model-or-inference-profile-arn>"},
    },
)
print(answer["output"]["text"])
for citation in answer["citations"]:
    for ref in citation["retrievedReferences"]:
        print("source:", ref["location"]["s3Location"]["uri"])
```

The first call prints five scores and source files; the second prints an answer, then its sources. Use your knowledge base ID and the ARN of a generation model that Knowledge Bases supports.

## Try it

You need a knowledge base with an Amazon S3 data source of a few short documents (quick create with Amazon S3 Vectors costs cents for a small test).

1. Open Amazon Bedrock > Knowledge Bases, select the knowledge base and choose **Test**.
2. Turn off response generation and ask a question; read the chunks and their scores.
3. Turn generation on, choose a low-cost model the console lists as supported, ask again and open the citations.
4. Delete one document from the bucket, choose **Sync** on the data source and ask about it again. Read the sync statistics: one document deleted.
5. Clean up: delete the knowledge base and its vector store (an S3 vector bucket you created must be deleted too), then empty and delete the S3 bucket.

## Exam tips

- Retrieve returns chunks for your own prompt; RetrieveAndGenerate returns an answer with citations and a session.
- Tables, charts and scanned pages need Bedrock Data Automation or a foundation model as parser, not the default parser.
- Hierarchical chunking: match small child chunks, return the larger parent for context.
- Semantic chunking splits by meaning but adds ingestion cost.
- A sync is incremental and removes vectors of deleted files; stale answers after a deletion mean no sync ran.

## Key terms

- **Parsing**: extracting text and visual content from source files.
- **Chunking strategy**: the rule that splits parsed text into chunks.
- **Parent and child chunks**: the two levels of hierarchical chunking.
- **Ingestion job (sync)**: the incremental process that updates the vector store.
- **Direct ingestion**: adding or deleting single documents through the API.
- **Citation**: a link from a generated answer back to its source chunk.
