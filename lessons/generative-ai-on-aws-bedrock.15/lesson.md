# Querying a knowledge base: Retrieve, RetrieveAndGenerate, filters and citations

The Ridgeway Gear knowledge base is synced and answers well in the console's test panel. Now the assistant's code has to use it. You have two choices: fetch the relevant passages and build the prompt yourself, or let Bedrock do the whole round trip and hand back an answer with citations. Both call the `bedrock-agent-runtime` client, and both work on managed and customer-managed knowledge bases, with one small difference in the search settings.

## Two APIs

| | Retrieve | RetrieveAndGenerate |
|---|---|---|
| What it returns | The top chunks, with scores and source locations | A finished answer, with citations |
| Who builds the prompt | Your code | Bedrock |
| Who calls the model | Your code, usually with Converse | Bedrock, using the model you name |
| Best for | Full control: your own prompt, guardrails, tools, agents | The least code for a cited answer |

## Retrieve: you stay in control

```python
import os
import boto3

agent_rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")
KB_ID = os.environ["KB_ID"]

resp = agent_rt.retrieve(
    knowledgeBaseId=KB_ID,
    retrievalQuery={"text": "Can I return worn boots?"},
    retrievalConfiguration={"managedSearchConfiguration": {
        "numberOfResults": 5,
        "filter": {"equals": {"key": "category", "value": "returns"}},
    }},
)
for r in resp["retrievalResults"]:
    print(round(r.get("score", 0), 3), r["location"].get("s3Location", {}).get("uri"))
    print(r["content"]["text"][:200])
```

This example queries a Managed Knowledge Base, so the settings go in `managedSearchConfiguration`. For a customer-managed knowledge base, the same two fields go in `vectorSearchConfiguration` instead; everything else stays the same.

Each result has a relevance **score**, the **text** of the chunk and its **location** in S3. Your code then puts the chunks into a prompt, for example inside `<documents>` tags, and calls Converse with your own system prompt. This is the path agents use, and the path to choose when you want your own prompt, a guardrail on the generation, or tools alongside retrieval.

## RetrieveAndGenerate: the least code

```python
MODEL_ARN = "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-lite-v1:0"

resp = agent_rt.retrieve_and_generate(
    input={"text": "Can I return worn boots?"},
    retrieveAndGenerateConfiguration={
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {"knowledgeBaseId": KB_ID, "modelArn": MODEL_ARN},
    },
)
print(resp["output"]["text"])
for c in resp["citations"]:
    for ref in c["retrievedReferences"]:
        print("source:", ref["location"].get("s3Location", {}).get("uri"))
```

Bedrock retrieves the chunks, builds the prompt, calls Nova Lite and returns the answer. You can also pass an inference profile ARN as `modelArn`. Use a model whose card lists Knowledge Bases support.

## Settings that change what you get back

- **Number of results**: how many chunks come back. Too few can miss the answer; too many add noise and tokens.
- **Metadata filters**: `equals`, `in`, `greaterThan` and others, combined with `andAll` and `orAll`. For example, only documents where `category` equals `returns` and `updated_year` is greater than 2024.
- **Search type**: semantic (meaning only) or hybrid (meaning plus keywords). Hybrid helps with exact terms such as product codes. Managed knowledge bases always use hybrid search; on a customer-managed one, you choose where the vector store supports it.
- **Reranking**: a reranking model reorders the retrieved chunks by relevance to the question before they reach the model. Managed knowledge bases rerank built in.

## Citations: let users check

The `citations` list maps each part of the generated answer to the chunks it came from, with their S3 locations. Show them in your interface, for example as numbered links after each sentence. Citations let customers and staff check an answer, and they let you see quickly when the assistant relied on the wrong document.

## Sessions for follow-up questions

RetrieveAndGenerate returns a `sessionId`. Pass it back on the next call, and a follow-up such as "What about sale items?" is understood in the context of the earlier question:

```python
follow = agent_rt.retrieve_and_generate(
    sessionId=resp["sessionId"],
    input={"text": "What about items bought in the sale?"},
    retrieveAndGenerateConfiguration={
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {"knowledgeBaseId": KB_ID, "modelArn": MODEL_ARN},
    },
)
print(follow["output"]["text"])
```

## Debugging a bad answer: look at retrieval first

When an answer is wrong, call Retrieve with the same question and read what came back. Most RAG failures are **retrieval failures**, not model failures:

- **Wrong chunks**: the right document exists but scored lower. Try a filter, hybrid search, reranking or different chunking.
- **Missing document**: the answer isn't in the knowledge base, or the last change wasn't synced.
- **No filter**: a similar but wrong document, such as the tent warranty for a boot question, crowded out the right one.

Only when the right chunks are retrieved and the answer is still wrong should you change the prompt or the model.

## Try it

1. In AWS CloudShell in `us-east-1`, run `export KB_ID=<your knowledge base ID>` using the ID from the knowledge base lab.
2. Save the Retrieve example as `kb_retrieve.py`, run it, then remove the filter and compare the results.
3. Save the RetrieveAndGenerate and follow-up examples as `kb_answer.py` and run it.

These calls cost cents or less. Keep the knowledge base: later labs use it.

## Common mistakes

- Using the `bedrock-runtime` client instead of `bedrock-agent-runtime` for knowledge base queries.
- Naming a model in `modelArn` whose card doesn't list Knowledge Bases support.
- Hiding citations from users.
- Rewriting the prompt for a bad answer before checking what was retrieved.

## Key terms

- **Retrieve**: returns the best-matching chunks with scores and sources.
- **RetrieveAndGenerate**: retrieves, builds the prompt, calls a model and returns a cited answer.
- **Metadata filter**: a condition on document attributes applied during retrieval.
- **Hybrid search**: retrieval that combines meaning and keyword matching.
- **Reranking**: reordering retrieved chunks by relevance with a second model.
- **Citation**: a link from part of an answer to its source chunk.
