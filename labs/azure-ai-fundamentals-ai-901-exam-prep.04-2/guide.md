# Lab: See tokens, output limits and embeddings at work from Python

**Goal:** measure how text turns into tokens by reading the token usage of real calls, cut an answer short with `max_output_tokens`, then deploy an embedding model, turn sentences into vectors and rank them by cosine similarity, the idea behind vector search.

**Where and cost:** your own Azure subscription: the Microsoft Foundry portal and Python in Azure Cloud Shell (Bash) in your browser. About 25 minutes. You pay for a few thousand tokens on gpt-5.4-mini and a few hundred on the embedding model, a fraction of a cent. The embedding deployment costs nothing while idle; delete it at the end.

**Before you start:** you need the Foundry project, the `gpt-5.4-mini` deployment and the `~/chat-client` virtual environment from the lab on building a Python chat client (re-create it with that lab's step 1 if your Cloud Shell session is ephemeral).

## 1. Deploy an embedding model

1. In https://ai.azure.com, open your project and go to **Build** > **Models** (or the **Model catalog**).
2. Find **text-embedding-3-small** and select **Deploy**. Keep the deployment name `text-embedding-3-small` and the default deployment type (for example **Global Standard**), then deploy.
3. Wait until its state is **Succeeded**. If your region doesn't offer it, choose another embedding model the catalog lists (for example **text-embedding-3-large**) and use its name below.

## 2. Set up Cloud Shell

```bash
cd ~/chat-client && source .venv/bin/activate
export PROJECT_ENDPOINT="https://<your-resource>.services.ai.azure.com/api/projects/<your-project>"
export MODEL_DEPLOYMENT="gpt-5.4-mini"
export EMBEDDING_DEPLOYMENT="text-embedding-3-small"
export OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/openai/v1/"
```

Use the project endpoint from your project's home page, as in the chat client lab. `OPENAI_ENDPOINT` is your resource's Azure OpenAI endpoint (shown with the model deployment's details) followed by `/openai/v1/`. Embeddings use it because the project endpoint doesn't route embedding requests.

## 3. Count tokens and hit the output limit

```bash
cat > tokens.py <<'PY'
import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
client = project.get_openai_client()
model = os.environ["MODEL_DEPLOYMENT"]

for text in ["Hi", "Hello there, how are you today?", "Antidisestablishmentarianism", "こんにちは、元気ですか"]:
    r = client.responses.create(model=model, input=f"Reply with the word OK only. {text}")
    print(f"{r.usage.input_tokens:>4} input tokens for: {text}")

r = client.responses.create(model=model, input="Explain how a bicycle gear works in 300 words.",
                            max_output_tokens=60)
print("\nstatus:", r.status, "| output tokens:", r.usage.output_tokens)
print("reason:", r.incomplete_details.reason if r.incomplete_details else None)
print("text:", (r.output_text or "")[:300])
PY
python3 tokens.py
```

Expected: input tokens grow with the text (the fixed instruction adds a constant number), a long rare word takes several tokens, and the Japanese sentence takes more tokens per character than English. The last call ends with `status: incomplete` and reason `max_output_tokens`, with a cut-off answer or no text at all (a reasoning model can spend the whole budget thinking). Output tokens include reasoning tokens, and you pay for every token in and out.

## 4. Embeddings and similarity

```bash
cat > embed.py <<'PY'
import os, math
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

client = OpenAI(base_url=os.environ["OPENAI_ENDPOINT"],
                api_key=get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default"))

docs = ["How do I reset my password?",
        "My parcel hasn't arrived yet.",
        "Can I return a bike helmet I bought last week?",
        "The weather in Lisbon is sunny today."]
query = "I forgot my login details"

result = client.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT"], input=docs + [query])
vectors = [d.embedding for d in result.data]
print("dimensions:", len(vectors[0]), "| tokens used:", result.usage.total_tokens)

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

q = vectors[-1]
for score, doc in sorted(((cosine(q, v), d) for v, d in zip(vectors, docs)), reverse=True):
    print(f"{score:.3f}  {doc}")
PY
python3 embed.py
```

Expected: `dimensions: 1536` for text-embedding-3-small (3072 for the large model), then the password sentence should rank first even though it shares no words with "I forgot my login details", and the weather sentence last. Embeddings capture meaning, not exact words: that's why vector search finds relevant documents that keyword search would miss.

Try your own query, for example `query = "where is my delivery"`, and run it again.

## Check your work

- `tokens.py` printed token counts and a `max_output_tokens` incomplete status.
- `embed.py` ranked the password sentence first for the login query.

## Clean up

In the Foundry portal, open **Models**, select the `text-embedding-3-small` deployment and **Delete** it, unless a later lab uses it. Keep `gpt-5.4-mini`. In Cloud Shell, `rm tokens.py embed.py` and `deactivate`.

## Troubleshooting

- **`DeploymentNotFound` or `404`:** the deployment name doesn't match (check it under **Models**), or for `embed.py` the `OPENAI_ENDPOINT` doesn't end in `/openai/v1/`. Fix the `export` line.
- **`AttributeError: 'OpenAI' object has no attribute 'responses'`:** upgrade the packages with `pip install --upgrade openai "azure-ai-projects>=2.3.0"`.
- **`401` or `403`:** your account needs a role such as **Foundry User** (formerly Azure AI User) on the Foundry project or resource; run `az login` again in Cloud Shell if the token expired.
- **The incomplete call shows no text:** expected for reasoning models with a small limit; raise `max_output_tokens` to 300 and compare.
