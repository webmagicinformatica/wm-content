# Troubleshooting prompts and retrieval: confusion, format drift, embeddings and stale data

An HR assistant built on Amazon Bedrock Knowledge Bases worked well for a month. Now users report three things: it says it cannot find the parental leave rules, it quotes last year's travel allowance, and the JSON it returns to the HR portal sometimes has a field called `days` and sometimes `leave_days`. Nothing throws an error. Every call succeeds, and the answers are still wrong. Bad answers without errors come from two places: the **prompt** or the **retrieval**. The first job is to find out which one.

## The first question: was the right chunk retrieved?

Every RAG answer has two stages. Retrieval finds chunks, then the model writes an answer from them. Split the problem at that point:

- **No, the right chunk was not retrieved.** The model never saw the facts. Fix chunking, embeddings, filters or the sync. Prompt changes cannot help.
- **Yes, it was retrieved, but the answer is still wrong.** The model saw the facts and did not use them. Fix the prompt, the order of the chunks or how many you pass.

To answer the question, call **Retrieve** on its own with the same query and look at the top chunks, their scores and their sources. That one test separates retrieval from generation.

## Retrieval problems

**Not retrieved.**

- **Chunking**: the answer is split across two chunks, or a table was flattened into meaningless text by the default parser. Try hierarchical chunking, or a parser that handles tables.
- **Embeddings**: exact codes and rare names match poorly in vector search. Use hybrid search on a supported store such as one based on Amazon OpenSearch.
- **Filters**: a metadata filter excludes the document, a `.metadata.json` file has a wrong value, or an implicit filter built the wrong condition. Retry the query without the filter to confirm.

**Retrieved but ignored.**

- **Ordering**: models weigh the start and end of a long prompt more than the middle. Rerank, and put the best chunks where the model gives them weight.
- **Too many chunks**: twenty chunks with overlapping or conflicting text bury the one that matters. Retrieve wide, rerank, pass few.
- **Prompt**: no instruction to answer from the documents, so the model falls back on what it already knows.

**Stale.** An old allowance in the answer usually means the document was updated but no sync ran, or the sync ran and some documents **failed**. Each ingestion job reports documents scanned, indexed, deleted and failed; read the failure reasons, fix the files and sync again.

## Embedding quality and vectorisation

- **Same model on both sides.** Documents and queries must be embedded by the same model. If you change the embedding model, re-embed everything. Mixing vectors from two models makes similarity scores meaningless; this is the drift you see after a model change.
- **Vectorisation issues**: the index dimension must match the model's output dimension, or ingestion fails. Empty or garbled chunks, such as headers, footers or a scanned page with no extracted text, still get vectors but never match.
- **Diagnose** with a fixed test set: for each question, the document that should come back. Track how often it appears in the top results. If that rate drops after a change, retrieval got worse.

## Prompt problems

- **Conflicting instructions**: "be brief" in the system prompt and "explain in detail" in a template. The model picks one, differently each time.
- **Missing context**: the prompt assumes facts the model was never given, such as today's date or the user's country.
- **Format drift**: the output shape changes between calls, which breaks the code that parses it. Use structured outputs with a JSON schema where the model supports it, validate every response against the schema in code, and log failures.

### Maintaining prompts

- Keep prompts in **Amazon Bedrock Prompt Management** with versions, and run the same **template tests** against the old and the new version before switching. Compare the results side by side.
- Use **Amazon CloudWatch Logs** (application logs and model invocation logs) to spot confusion: count schema failures, refusals and "I could not find" answers by prompt version.
- Use **AWS X-Ray** traces to see each step of a request, such as retrieval, prompt building and the model call, and record the prompt version on the trace.

## Worked example: a retrieval test set

This script checks retrieval only. For each test question it calls Retrieve and reports whether the expected document is in the top five.

```python
import boto3

rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
KB_ID = "<knowledge-base-id>"

tests = [
    {"q": "How many weeks of parental leave do I get?", "source": "parental-leave.txt"},
    {"q": "What is the daily travel allowance?", "source": "travel-policy.txt"},
]

hits = 0
for t in tests:
    res = rt.retrieve(knowledgeBaseId=KB_ID, retrievalQuery={"text": t["q"]},
                      retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": 5}})
    uris = [r["location"]["s3Location"]["uri"] for r in res["retrievalResults"]]
    found = any(u.endswith(t["source"]) for u in uris)
    hits += found
    print("HIT " if found else "MISS", t["q"], uris[:2])
print(f"hit rate: {hits}/{len(tests)}")
```

A `MISS` is a retrieval problem: check chunking, embeddings, filters and the last sync. A `HIT` with a wrong final answer is a generation problem: check the prompt, the ordering and the number of chunks.

## A step-by-step method

1. **Reproduce**: the same question, the same prompt version, temperature 0, and the request ID logged.
2. **Isolate retrieval from generation** with Retrieve on its own.
3. **Check the sources**: is the document in the bucket, synced without failures, with the right metadata?
4. **Change one thing**: one chunking setting, one filter or one prompt edit.
5. **Re-run the test set** and compare with the last run before you keep the change.

## Try it

1. Upload two short policy files of your own to the S3 data source of a test knowledge base (if you create one, choose a low-cost store such as Amazon S3 Vectors) and choose **Sync**.
2. Save the script above as `retrieval_test.py` in AWS CloudShell, set your knowledge base ID and your file names, and run `python3 retrieval_test.py`.
3. Edit one file so the answer changes, run the script and the test panel again without syncing, then sync and compare.
4. Clean up: delete the script. If you created the knowledge base only for this, delete it, its vector store and the bucket.

## Exam tips

- "Wrong answer, but the right document is in the data source": first check whether Retrieve returns it, to isolate retrieval from generation.
- "Retrieved but ignored" points to ordering, too many chunks or the prompt, not to chunking.
- "Answers changed after switching the embedding model" points to re-embedding all documents with the new model.
- "Old content in answers" points to a missing or failed sync; read the ingestion job's failed documents.
- "Output fields change between calls" points to structured outputs and schema validation, tested against prompt versions.

## Key terms

- **Format drift**: an output shape that changes between calls.
- **Retrieval test set**: questions paired with the documents that should be retrieved.
- **Embedding drift**: vectors from different embedding models mixed in one index.
