# Lab: Improve retrieval with hybrid scoring, reranking and query decomposition

**Goal:** build a tiny retriever over a dozen policy passages and improve it step by step: start with vector search, add keyword scores (hybrid search), rerank the candidates with the Amazon Bedrock Rerank API, and split a compound question into sub-queries with a model. You see each change move the right passages up.

**Where and cost:** your own AWS account, in AWS CloudShell, Regions US East (N. Virginia) `us-east-1` for embeddings and the text model, and US West (Oregon) `us-west-2` for the reranker (Amazon Rerank 1.0 is offered in a few Regions, not `us-east-1`). About 25 minutes. Embedding a few dozen short passages, about ten rerank queries (Amazon Rerank is priced per 1,000 queries) and two short model calls cost a fraction of a cent; check the current Amazon Bedrock pricing page. Nothing is created in your account.

**Before you start:**

- Do the lab "Embed sentences and search them with Amazon S3 Vectors" first, so you know Amazon Titan Text Embeddings V2.
- Have the **US cross-Region inference profile ID** of your low-cost text model from the first lab.
- In **Amazon Bedrock > Model catalog**, switch the Region to **US West (Oregon)** and open **Amazon Rerank 1.0**; check its model ID is `amazon.rerank-v1:0`. If your account can't use it, see Troubleshooting.
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`. Update boto3: `pip3 install --user --upgrade --quiet boto3`.

## 1. The passages and the retrieval helpers

Create `retrieval.py` with `nano retrieval.py`, paste and save:

```python
import json
import math
import re

import boto3

rt = boto3.client("bedrock-runtime", region_name="us-east-1")
rerank_client = boto3.client("bedrock-agent-runtime", region_name="us-west-2")
RERANK_ARN = "arn:aws:bedrock:us-west-2::foundation-model/amazon.rerank-v1:0"

DOCS = [
    "Annual leave: full-time staff get 25 days of paid annual leave per calendar year.",
    "Leave requests must be approved by your manager at least two weeks in advance.",
    "Unused annual leave: up to 5 days can be carried over to the next year; the rest is lost on 31 March.",
    "Sick leave: tell your manager before 10:00 on the first day; a doctor's note is needed after 3 days.",
    "Parental leave: 16 weeks at full pay for the primary carer, 4 weeks for the secondary carer.",
    "Expenses: submit receipts in the expenses tool within 30 days of the purchase.",
    "Travel: book flights through the travel portal; economy class for flights under 6 hours.",
    "Hotel stays are reimbursed up to 150 EUR per night in capital cities and 110 EUR elsewhere.",
    "Remote work: you may work from home up to 3 days a week with your manager's agreement.",
    "Working abroad: remote work from another country is limited to 20 working days a year.",
    "Laptops are replaced every 4 years; report a broken laptop to the IT service desk.",
    "Public holidays are set by the office country and do not count against annual leave.",
]


def embed(text):
    body = {"inputText": text, "dimensions": 256, "normalize": True}
    r = rt.invoke_model(modelId="amazon.titan-embed-text-v2:0", body=json.dumps(body))
    return json.loads(r["body"].read())["embedding"]


DOC_VECS = [embed(d) for d in DOCS]


def vector_scores(query):
    q = embed(query)
    return [sum(a * b for a, b in zip(q, v)) for v in DOC_VECS]


def keyword_scores(query):
    """A tiny keyword score: share of query words (3+ letters) found in each passage."""
    words = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) >= 3}
    return [len(words & set(re.findall(r"[a-z0-9]+", d.lower()))) / max(len(words), 1) for d in DOCS]


def top(scores, k=4):
    return sorted(range(len(DOCS)), key=lambda i: scores[i], reverse=True)[:k]


def hybrid_scores(query, alpha=0.6):
    v, k = vector_scores(query), keyword_scores(query)
    return [alpha * v[i] + (1 - alpha) * k[i] for i in range(len(DOCS))]


def rerank(query, candidates, n=3):
    r = rerank_client.rerank(
        queries=[{"type": "TEXT", "textQuery": {"text": query}}],
        sources=[{"type": "INLINE", "inlineDocumentSource": {"type": "TEXT", "textDocument": {"text": DOCS[i]}}}
                 for i in candidates],
        rerankingConfiguration={"type": "BEDROCK_RERANKING_MODEL", "bedrockRerankingConfiguration": {
            "numberOfResults": n, "modelConfiguration": {"modelArn": RERANK_ARN}}})
    return [(candidates[x["index"]], x["relevanceScore"]) for x in r["results"]]


def show(title, ids):
    print(f"\n{title}")
    for i in ids:
        print(f"  [{i:2}] {DOCS[i][:95]}")
```

## 2. Vector search alone

```bash
python3 -c "
from retrieval import *
q = 'How many days of holiday can I take into next year?'
show('vector', top(vector_scores(q)))
"
```

Read the four results. The right passage is **[2]** (carry-over). Vector search finds passages about leave in general, so [0], [1] or [11] may rank above or near it: they are about the same topic, not about the question.

## 3. Hybrid: add keyword scores

```bash
python3 -c "
from retrieval import *
q = 'How many days of holiday can I take into next year?'
show('hybrid', top(hybrid_scores(q)))
show('keyword only', top(keyword_scores(q)))
"
```

Keyword scores reward exact words such as `days` and `next year`, which [2] contains. Hybrid search blends both signals (here 60% vector, 40% keyword), so exact terms such as product codes, error numbers or policy names count, while meaning still matters. Amazon Bedrock Knowledge Bases offers hybrid search on vector stores that support it, such as Amazon OpenSearch Serverless.

## 4. Rerank the candidates

A reranker reads the query and each candidate **together** and scores how well the passage answers the question. It is slower than vector search, so you use it only on the top candidates:

```bash
python3 -c "
from retrieval import *
q = 'How many days of holiday can I take into next year?'
cands = top(hybrid_scores(q), k=6)
show('hybrid top 6', cands)
print()
for i, s in rerank(q, cands):
    print(f'  rerank {s:.3f} [{i:2}] {DOCS[i][:80]}')
"
```

The reranked list puts **[2]** first, usually with a clearly higher score than the rest. A common pattern is: retrieve 20 to 50 candidates cheaply, rerank them, and send only the top 3 to 5 to the model, which saves tokens and reduces wrong answers.

## 5. Decompose a compound question

One question can need several passages that no single search finds together:

```bash
export MODEL_ID="<inference-profile-id>"
python3 - <<'PY'
import json, os
from retrieval import *
q = "If I work from Spain for three weeks and stay in a hotel in Madrid, what limits apply?"
show("one search", top(hybrid_scores(q), k=3))

r = rt.converse(modelId=os.environ["MODEL_ID"],
    system=[{"text": "Split the user's question into 2 to 4 short, self-contained search queries. "
                     "Reply with a JSON array of strings only."}],
    messages=[{"role": "user", "content": [{"text": q}]}],
    inferenceConfig={"maxTokens": 200, "temperature": 0})
text = r["output"]["message"]["content"][0]["text"]
subqueries = json.loads(text[text.find("["): text.rfind("]") + 1])
print("\nsub-queries:", subqueries)

found = []
for sq in subqueries:
    for i, _ in rerank(sq, top(hybrid_scores(sq), k=6), n=1):
        if i not in found:
            found.append(i)
show("decomposed + reranked", found)
PY
```

The single search mixes travel, hotel and remote-work passages and may miss one. After decomposition (for example "remote work from another country limit" and "hotel reimbursement limit in capital cities"), each sub-query finds its own best passage, and together they include **[9]** (20 working days abroad) and **[7]** (150 EUR a night in capital cities). Knowledge Bases can do this for you with **query decomposition** in the retrieval configuration.

## Check your work

- Vector search alone didn't reliably put [2] first; the reranker did.
- The model split the compound question into sub-queries, and the merged results include [9] and [7].
- You can say when you'd use hybrid search, reranking and decomposition, and what each costs (more API calls and latency).

## Clean up

Nothing was created in your account. Remove the file if you like: `rm retrieval.py`.

## Troubleshooting

- **`AccessDeniedException` or `ValidationException` for the rerank model**: check the model ID in the US West (Oregon) model catalog. If Amazon Rerank isn't available to you, use **Cohere Rerank 3.5** (`cohere.rerank-v3-5:0`) if your account can use it: set `RERANK_ARN` to `arn:aws:bedrock:us-west-2::foundation-model/cohere.rerank-v3-5:0`. Third-party models can need extra access steps.
- **`Unknown parameter in input: "queries"` or no `rerank` method**: boto3 is too old; run the `pip3 install --user --upgrade boto3` command again.
- **`json.decoder.JSONDecodeError`** in step 5: the model didn't reply with a JSON array; run it again, or print `text` to see what it said.
- **Your ranking differs from the text**: embeddings and rerank scores can change between model versions; what matters is how each step moves [2], [7] and [9].
