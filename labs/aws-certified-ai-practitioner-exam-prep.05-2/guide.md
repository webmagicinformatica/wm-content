# Lab: Turn text into embeddings and find similar meanings

**Goal:** Use the Amazon Titan Text Embeddings V2 model to turn sentences into **embeddings** (lists of numbers that capture meaning). Compare the sentences with **cosine similarity**, then build a small **semantic search** over five answers that finds the right help-desk answer even when the question shares no words with it. This is the core of vector search and RAG.

**Where and cost:** Your own AWS account, in AWS CloudShell in the console, in US East (N. Virginia) `us-east-1`. The lab takes about 15 minutes. Titan Text Embeddings V2 costs US$0.00002 per 1,000 input tokens: the whole lab sends a few hundred tokens, far less than a cent, taken from your credits.

## Before you start

- Sign in as your admin user, not the root user.
- Check that the Region selector in the console's top bar shows **US East (N. Virginia)**.
- Open **CloudShell** from the console's top bar.
- Amazon's own models in Bedrock are available without a separate access request. If your account asks you to enable model access, open **Amazon Bedrock > Model catalog**, choose **Titan Text Embeddings V2** and follow the prompt.

## Step 1: Get your first embedding

```bash
cat > embed.py <<'EOF'
import json
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")


def embed(text):
    body = {"inputText": text, "dimensions": 256, "normalize": True}
    resp = bedrock.invoke_model(modelId="amazon.titan-embed-text-v2:0", body=json.dumps(body))
    return json.loads(resp["body"].read())["embedding"]


def similarity(a, b):
    return sum(x * y for x, y in zip(a, b))  # cosine similarity, because the vectors are normalized


if __name__ == "__main__":
    v = embed("How do I reset my password?")
    print(len(v), "numbers. The first five:", [round(n, 3) for n in v[:5]])
EOF
python3 embed.py
```

You see `256 numbers` and five small numbers such as `[-0.041, 0.087, ...]`. That list is the sentence's position in a 256-dimensional "meaning space". Titan V2 can also return 512 or 1,024 numbers: more dimensions keep more detail but take more storage in a vector database.

## Step 2: Compare meanings

```bash
cat > compare.py <<'EOF'
from embed import embed, similarity

sentences = [
    "How do I reset my password?",
    "I forgot my login credentials.",
    "The VPN keeps disconnecting.",
    "My laptop screen is cracked.",
    "What's the weather like in Paris?",
]
vectors = [embed(s) for s in sentences]
query = vectors[0]
for s, v in zip(sentences, vectors):
    print(f"{similarity(query, v):.2f}  {s}")
EOF
python3 compare.py
```

You see each sentence's similarity to the first one, from 1.00 (identical) down. The exact numbers vary, but the order is what matters:

- "How do I reset my password?" scores `1.00` against itself.
- "I forgot my login credentials." scores clearly higher than the rest, although it shares **no** important words with the question.
- The VPN and laptop sentences are lower: same topic area (IT help), different meaning.
- The Paris weather question is lowest.

Keyword search would miss the second sentence entirely. Embeddings match on **meaning**.

## Step 3: A tiny semantic search

```bash
cat > search.py <<'EOF'
import sys
from embed import embed, similarity

answers = [
    "Password reset: use the self-service portal and approve the request in your authenticator app.",
    "VPN: install the VPN client, sign in with your work account and choose the nearest gateway.",
    "New laptop: open a hardware request ticket and add your manager as approver.",
    "Printer: choose the printer named Floor-2 and install the driver from the software centre.",
    "Leave: submit holiday requests in the HR portal at least two weeks ahead.",
]
index = [(a, embed(a)) for a in answers]          # embed the documents once, like a vector store
q = embed(sys.argv[1])                            # embed the question
best = sorted(index, key=lambda item: similarity(q, item[1]), reverse=True)
for a, v in best[:2]:
    print(f"{similarity(q, v):.2f}  {a}")
EOF
python3 search.py "I can't log in, I don't remember the secret word"
python3 search.py "working from home, can't reach the internal network"
python3 search.py "I want some days off in August"
```

For each question, the top answer is the right one: password reset, VPN, then leave. None of the questions uses the main word of its answer ("password", "VPN", "holiday").

This is what a **vector store** and a **knowledge base** do at scale. Amazon Bedrock Knowledge Bases splits your documents into chunks, stores their embeddings in a vector store such as Amazon OpenSearch Serverless, Amazon S3 Vectors or Aurora PostgreSQL with pgvector, and at question time finds the nearest chunks and gives them to the model (RAG).

## Step 4: Try it yourself

Run `search.py` with two questions of your own: one that should match, and one about something not in the list, such as `"how do I cook rice"`. For the off-topic question, the best score is noticeably lower. A real system sets a **minimum score** so that it says "I don't know" instead of returning the closest but wrong document.

## Check your work

- `embed.py` printed 256 numbers.
- In `compare.py`, the reworded password sentence scored higher than the VPN, laptop and weather sentences.
- `search.py` returned the right answer first for all three questions.

## Clean up

```bash
rm -f embed.py compare.py search.py
rm -rf __pycache__
```

Nothing was created in your AWS account. You paid only for the embedding calls.

## Troubleshooting

- **`AccessDeniedException` mentioning model access**: open **Amazon Bedrock > Model catalog**, choose **Titan Text Embeddings V2** and enable or request access, then run the script again.
- **`ValidationException` about dimensions**: use 256, 512 or 1024.
- **`UnrecognizedClientException` or no credentials**: you're not in CloudShell, or the session expired; reopen CloudShell.
- **The scores differ from the examples**: that's expected. Compare the order, not the exact values.
