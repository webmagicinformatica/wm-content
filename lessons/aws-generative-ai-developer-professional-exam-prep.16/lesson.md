# Metadata and freshness: tagging documents and keeping vector stores up to date

HR updates the travel policy on Monday. On Wednesday, the assistant still quotes the old meal allowance, and when a sales manager asks about expenses, it answers from the engineering team's draft guide. Two separate failures: the vector store is **stale**, and retrieval has **no metadata** to tell an official policy from a draft. Both are design problems, and both appear in exam scenarios.

## Metadata that matters

Metadata is data about each document, stored with its chunks so a search can filter or sort on it. Useful fields:

| Field | Why it helps |
|---|---|
| Source and document type | Search only policies, or only manuals |
| Department or product | Keep sales questions out of engineering content |
| Author and timestamp | Prefer the newest version; audit where an answer came from |
| Language | Answer in the user's language from matching content |
| Access level or tenant | Return only what the caller may see |

Pick fields you will actually filter on. Every field must be filled in consistently, or the filter silently drops documents.

## Metadata in Amazon S3 and Knowledge Bases

- **S3 object metadata and tags** describe objects for your own pipelines: lifecycle rules, access policies and custom ingestion code can read them.
- **Amazon Bedrock Knowledge Bases** reads metadata from a sidecar file next to each document, named after it with `.metadata.json` added, for example `travel-policy.pdf.metadata.json`:

```json
{
  "metadataAttributes": {
    "department": "HR",
    "doc_type": "policy",
    "year": 2026
  }
}
```

After a sync, every chunk of that document carries these attributes. A query can then filter with operators such as `equals`, `greaterThan`, `in` and `startsWith`, combined with `andAll` and `orAll`. Filtering happens during retrieval, so only matching chunks compete for the top results.

## Connecting the sources

Documents rarely start in S3. The options:

- **Knowledge Base connectors**: Amazon S3, a web crawler, Confluence, SharePoint and Salesforce. The knowledge base pulls content during each sync. Since 30 September 2026, new Confluence, SharePoint, Salesforce and web crawler data sources can no longer be created on a customer-managed knowledge base (existing ones keep syncing); AWS recommends an Amazon Bedrock managed knowledge base for these sources.
- **Amazon AppFlow**: copies data from SaaS applications into Amazon S3 on a schedule or on events, where a knowledge base or your own pipeline picks it up.
- **Custom ingestion**: your code reads a document management system or database and uses a custom data source with **direct ingestion**, adding or deleting single documents through the API without a full sync.

## Detecting change

Freshness starts with knowing that something changed:

- **S3 event notifications** or **Amazon EventBridge** rules fire when objects are created or deleted.
- **DynamoDB Streams** report changed items when source records live in Amazon DynamoDB.
- **Scheduled syncs** with Amazon EventBridge Scheduler suit sources that can't send events, such as a wiki crawled nightly.

Events give near-real-time freshness. Schedules are simpler and batch many changes into one job.

## Incremental updates versus a full re-index

A knowledge base sync (an ingestion job) is **incremental**: it processes only files that were added, changed or deleted since the last sync, and it removes the vectors of deleted files. Unchanged files are not embedded again, so you don't pay for them again.

A **full re-index** is needed only when something global changes: the embedding model, its dimensions or the chunking strategy. Then every vector must be rebuilt.

In a custom pipeline you must handle deletions yourself. If a document is removed from the source but its vectors stay in the index, the assistant keeps quoting a document that no longer exists. Key vectors by a document ID so you can delete all of a document's chunks at once.

## Monitoring freshness

Each ingestion job reports statistics: documents scanned, new and modified documents indexed, documents deleted and **documents failed**, with failure reasons. Watch:

- **last successful sync time**, with an alarm if it gets too old;
- **failed documents**, such as files that are too large or in an unsupported format;
- **document counts** in the source versus the index.

Knowledge base logs can be delivered to Amazon CloudWatch Logs for per-document detail.

## Worked example: sync on upload

An EventBridge rule matches **Object Created** and **Object Deleted** events for the policy bucket and invokes this AWS Lambda function:

```python
import os
import boto3

agent = boto3.client("bedrock-agent")


def handler(event, context):
    key = event["detail"]["object"]["key"]
    job = agent.start_ingestion_job(
        knowledgeBaseId=os.environ["KB_ID"],
        dataSourceId=os.environ["DS_ID"],
        description=f"Triggered by {key}",
    )
    return job["ingestionJob"]["ingestionJobId"]
```

Only the changed file is embedded, so the cost is tiny and the travel policy is current within minutes. The bucket must have EventBridge notifications turned on, and the function's role needs `bedrock:StartIngestionJob`. Only one ingestion job can run per data source at a time, so for busy buckets, collect events in a queue or on a short schedule and sync once per batch.

## Try it

1. In the Amazon S3 console, open any bucket you own, choose **Properties** and find **Amazon EventBridge** under **Event notifications**; note the setting (don't change it on a production bucket).
2. Write a `.metadata.json` file for one of your own documents with `department`, `doc_type` and `year`.
3. In Amazon Bedrock > Knowledge Bases, open an existing knowledge base if you have one, select its data source and look at the sync history: scanned, indexed, deleted and failed counts.
4. Clean up: delete the local file. Nothing was created in AWS.

## Exam tips

- "Return only HR documents" or "only documents from 2026": metadata filters, with attributes in `.metadata.json` files for Knowledge Bases.
- "One document changed and answers are stale": sync again; ingestion is incremental, no full re-index or retraining.
- A new embedding model or chunking strategy requires a full re-index.
- "React to new or changed files": S3 event notifications or Amazon EventBridge; DynamoDB Streams for table changes; schedules for sources without events.
- Deleted source documents must also be deleted from the index.

## Key terms

- **Metadata attribute**: a field stored with each chunk for filtering.
- **Sidecar metadata file**: the `.metadata.json` file next to a document.
- **Ingestion job (sync)**: the incremental process that updates a knowledge base.
- **Direct ingestion**: adding or deleting single documents through the API.
- **Freshness**: how closely the index matches the current source.
