# Monitoring retrieval: ingestion quality, index health and relevance

A RAG app answers a question about a bike's warranty with "I can't find that in the documents". The warranty PDF is in the storage account. So why can't the agent see it? Maybe the indexer skipped it, maybe the text was cut off, maybe it is indexed but ranked tenth. Answers can only be as good as what retrieval returns, so the retrieval pipeline needs monitoring of its own.

## Indexer health

An **indexer** in Foundry IQ (Azure AI Search) reads a data source, runs any skills, and writes documents into an index. Its **run history** is the first place to look:

- **status** of each run: success, transient failure or failure;
- **documents succeeded** and **documents failed**;
- **errors**, such as a file that couldn't be opened;
- **warnings**, such as text **truncated** because a document was too long, or **images skipped**;
- the **schedule**: when it last ran and when it runs next.

A run can "succeed" with warnings, and warnings are where quiet data loss hides. In the Azure portal, open the search service, choose **Indexers**, then the indexer, to see its history. In Python:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexerClient, SearchIndexClient

cred = DefaultAzureCredential()
indexers = SearchIndexerClient(os.environ["SEARCH_ENDPOINT"], cred)
status = indexers.get_indexer_status("bike-manuals-indexer")
last = status.last_result
print(last.status, last.item_count, last.failed_item_count)
for w in last.warnings:
    print("warning:", w.message)

indexes = SearchIndexClient(os.environ["SEARCH_ENDPOINT"], cred)
print(indexes.get_index_statistics("bikes-kb"))
```

The identity running this needs a role that can read service settings, such as **Search Service Contributor**.

## Index health

The index itself needs checks too:

| Check | What to compare | Why |
|---|---|---|
| **Document count** | Against the number of files or records in the source | A gap means skipped or failed content |
| **Storage size** | Against your tier's storage limit | A full index stops accepting documents |
| **Vector index size** | Against your tier's vector limit | Vectors often hit a limit before text does |
| **Freshness** | Last indexer run, last-modified dates | Stale content gives outdated answers |

Limits depend on the tier, so check the current service limits page for yours.

## Search metrics and logs

The search service sends **platform metrics** to Azure Monitor:

- **search queries per second**;
- **search latency**;
- **throttled search queries percentage**, a sign the service needs more replicas or a higher tier.

For detail, turn on **diagnostic settings** and send the logs to a **Log Analytics** workspace. You can then query individual operations, slow queries and failures, and build alerts on them.

## Relevance

Healthy ingestion doesn't prove good retrieval. To measure **relevance**, build a small **labelled set**: 20 to 50 real questions, each with the documents that *should* come back.

- Run each question through your search configuration and check whether the right documents appear near the top.
- Use **retrieval evaluators** in Foundry to score retrieved context against the query.
- Check **citations** in the final answers: does the agent cite the document that actually holds the answer?

Run the same set after every change, so you can compare before and after.

## Fixes when retrieval is weak

- **Better chunking**: chunks that are too large dilute meaning; too small lose context. Split on headings and add overlap.
- **Hybrid search**: combine keyword and vector search, so exact part numbers and meaning both count.
- **Semantic ranking**: re-rank the top results with a language model for better ordering.
- **Enrichment**: add OCR for scanned pages and layout analysis for tables, so content isn't skipped.
- **Re-index** after a schema change, such as a new field or a new vectorizer.

## A worked example

The warranty question failed. The team:

1. opened the indexer history and found a warning: the warranty PDF was a scanned image with no text;
2. added an OCR skill and reset and re-ran the indexer;
3. checked the document count now matched the source;
4. ran the labelled set: the warranty document came back, but ranked fifth;
5. turned on semantic ranking; it moved to first, and the answer cited it.

## Try it

1. If you have a search service with an index (the RAG lab later creates `ai103-xx-search` with `bikes-kb`), open it in the Azure portal and choose **Indexes**, then the index. Note the document count and storage size.
2. Open **Monitoring > Metrics** and chart search queries per second and search latency.
3. In Cloud Shell, activate `~/ai103`, export `SEARCH_ENDPOINT`, and run the `get_index_statistics` part of the script for `bikes-kb`. If you created an indexer, also run the `get_indexer_status` part with its name.
4. Write five questions with the document each should return, and check them in **Search explorer**.
5. Nothing new was created, so there is nothing to clean up.

## Exam tips

- "Some documents are missing from answers" points to the **indexer run history**: failed documents and warnings.
- "Index stops accepting documents" points to **storage or vector index size** against the tier's limits.
- **Throttled search queries** point to adding replicas or a higher tier.
- "Right document found but ranked low" points to **semantic ranking** or **hybrid search**.
- "Scanned PDFs return no text" points to an **OCR** skill.

## Key terms

- **Indexer**: a crawler that loads a data source into an index on a schedule.
- **Run history**: the record of each indexer run with counts, errors and warnings.
- **Vector index size**: the space vector fields use, limited by tier.
- **Labelled set**: questions paired with the documents that should be retrieved.
- **Semantic ranking**: re-ranking top search results with a language model.
